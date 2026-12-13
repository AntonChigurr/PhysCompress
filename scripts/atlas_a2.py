import csv, gzip, hashlib, json, shutil, time
from pathlib import Path
import io
import urllib.request
import zlib

OUT = Path("results/e2_4_2_a2")
FRAME = Path("results/e2_4_2_a/manifests/frame.csv.gz")
SEED = "PhysCompress/E2.4.2-A/137c72cad9394bc01012849066c3929c99a2f548"
G = 2**30


def digest(data):
    return hashlib.sha256(data).hexdigest()


def rank(*keys):
    return digest(json.dumps([SEED, *keys], separators=(",", ":")).encode())


def screen(rows):
    groups = {}
    for r in rows:
        y, run = r["year"], r["run"]
        if r["status"] == "unresolved" and int(run) != 296939:
            groups.setdefault((y, run), []).append(r)
    order = {}
    for y, run in groups:
        order.setdefault(y, []).append((rank("run", y, run), run))
    for i in range(24):
        for y in sorted(order):
            if i < len(order[y]):
                run = sorted(order[y])[i][1]
                yield min(groups[y, run], key=lambda r: (rank("file", y, run, r["file"]), r["file"]))


def plan():
    with gzip.open(FRAME, "rt") as f:
        return list(screen(csv.DictReader(f)))


def save(path, obj):
    (OUT / path).write_bytes((json.dumps(obj, sort_keys=True, indent=2)+"\n").encode())




def guard(total, elapsed, free, cache):
    if total > 4*G or elapsed >= 14400 or free < 12*G or cache > 12*G:
        raise RuntimeError("resource limit")


class Remote(io.RawIOBase):
    def __init__(self, row, report, budget):
        self.size = int(row["size"])
        self.pos = 0
        self.report = report
        self.budget = budget
        self.url = report["url"]

    def tell(self):
        return self.pos

    def seek(self, offset, whence=0):
        self.pos = (0, self.pos, self.size)[whence] + offset
        return self.pos

    def read(self, n=-1):
        start = self.pos
        n = min(n if n >= 0 else self.size, self.size-start)
        if n <= 0:
            return b""
        if n > 32*2**20:
            raise ValueError("range too large")
        end = start+n-1
        req = urllib.request.Request(self.url, headers={"Range":f"bytes={start}-{end}"})
        with self.open_url(req, n) as response:
            if response.status != 206 or response.headers.get("Content-Range") != f"bytes {start}-{end}/{self.size}":
                raise ValueError("range unsupported")
            data = self.receive(response, n)
            if len(data) != n:
                raise EOFError("short range")
            self.pos += n
            return data

    def check(self, n):
        guard(self.budget["bytes"]+n, time.monotonic()-self.budget["start"],
              shutil.disk_usage(".").free, self.budget["cache"])

    def open_url(self, req, n):
        self.check(n)
        self.report["requests"] += 1
        return urllib.request.urlopen(req, timeout=30)

    def receive(self, response, n):
        data = response.read(n)
        self.budget["bytes"] += len(data)
        self.report["payload"] += len(data)
        return data

    def stage(self, path):
        guard(self.budget["bytes"]+self.size, time.monotonic()-self.budget["start"],
              shutil.disk_usage(".").free-self.size, self.budget["cache"]+self.size)
        adler, sha = 1, hashlib.sha256()
        with self.open_url(self.url, self.size) as response, path.open("xb") as f:
            if response.status != 200 or int(response.headers.get("Content-Length", self.size)) != self.size:
                raise ValueError("size")
            while f.tell() < self.size:
                self.check(0)
                data = self.receive(response, min(2**20,self.size-f.tell()))
                if not data:
                    raise EOFError("short stage")
                f.write(data)
                sha.update(data)
                adler = zlib.adler32(data, adler)
                self.budget["cache"] += len(data)
        self.report.update(sha256=sha.hexdigest(), adler=f"adler32:{adler:08x}")
        if self.report["adler"] != self.report["checksum"]:
            raise ValueError("integrity")


IDENTITY = {"EventInfoAuxDyn.runNumber": "uint32_t",
            "EventInfoAuxDyn.eventNumber": "uint64_t",
            "EventInfoAuxDyn.lumiBlock": "uint32_t"}


def read_identity(tree, name, audit):
    if name not in IDENTITY or tree.name != "CollectionTree":
        raise PermissionError(name)
    branch = tree[name]
    if (branch.name != name or branch.typename != IDENTITY[name]
            or branch.count_branch is not None or branch.branches):
        raise PermissionError(name)
    audit("CollectionTree/"+name)
    return branch.array(library="np")


def check_ids(expected, rows, seen, blocks):
    local, coverage = set(), set()
    within = across = wrong = excluded = 0
    for run, event, lumi in rows:
        key = int(run), int(event)
        wrong += int(run) != expected
        excluded += int(run) == 296939
        within += key in local
        across += key in seen
        local.add(key)
        coverage.add((int(run), int(lumi)))
    shared = len(coverage & blocks)
    blocks.update(coverage)
    seen.update(local)
    return dict(within=within, across=across, wrong_run=wrong, development_run=excluded,
                shared_blocks=shared, blocks=sorted(coverage))


def overlap(ranges):
    ends = {}
    for file, start, stop in sorted(ranges):
        if start < ends.get(file, 0) or stop <= start:
            return True
        ends[file] = stop
    return False


def classification(file, direct, groups):
    if file in direct:
        return "A"
    if file in groups:
        return "B"
    return "C"


def ledger(rows, attempts):
    result = []
    for r in rows:
        status = attempts.get(r["file"], "pending")
        result.append(dict(file=r["file"], cluster=r["year"]+"/"+r["run"],
                           status=status, policy=classification(r["file"], DIRECT, {})))
    return result


DIRECT = {"d661cf42-bd11-416c-b6a4-c4633037a9e4": "development prefix only"}


def inspect_local(row, access, seen, blocks):
    import uproot
    file = row["file"]
    path = Path("tmp")/(file+".root")
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(2**20), b""):
            h.update(chunk)
    if (h.hexdigest() != access["sha256"] or access["adler"] != row["checksum"]
            or path.stat().st_size != int(row["size"])):
        raise ValueError("integrity")
    report = dict(file=file, reads=[], uproot=uproot.__version__)
    def audit(name):
        report["reads"].append(name)
        save("metadata/"+file+".json", report)

    with uproot.open(path) as root:
        tree = root["CollectionTree"]
        meta = root["MetaData"]
        report.update(objects=root.classnames(), guid=str(root.file.uuid),
                      writer=root.file.root_version, entries=tree.num_entries,
                      schema=tree.typenames(), metadata=meta.typenames())
        for name in meta.keys():
            if name in {"FileMetaDataAux./FileMetaDataAux.productionRelease",
                        "FileMetaDataAux./FileMetaDataAux.dataType",
                        "CutBookkeepersAux./CutBookkeepersAux.inputStream",
                        "FileMetaDataAux./FileMetaDataAux.lumiBlocks",
                        "FileMetaDataAux./FileMetaDataAux.runNumbers",
                        "FileMetaDataAuxDyn.conditionsTag", "FileMetaDataAuxDyn.geometryVersion",
                        "FileMetaDataAuxDyn.amiTag", "FileMetaDataAuxDyn.AMITag"}:
                audit("MetaData/"+name)
                report[name] = meta[name].array().to_list()
        report["header_metadata_local_bytes"] = root.file.source.num_requested_bytes
        arrays = [read_identity(tree, name, audit) for name in IDENTITY]
        if any(len(a) != tree.num_entries for a in arrays):
            raise ValueError("entries")
        report["identity_local_bytes"] = root.file.source.num_requested_bytes-report["header_metadata_local_bytes"]
        report["ranges"] = [[0, tree.num_entries]]
        report["window_overlap"] = overlap([(access["sha256"], i, i+1000)
                                            for i in range(0,tree.num_entries-999,1000)])
        report.update(check_ids(int(row["run"]), zip(*arrays), seen, blocks))
        report["identity_sha256"] = digest(b"".join(a.tobytes() for a in arrays))
        reference = json.loads(Path("results/e3_2_b/manifests/producer.json").read_bytes())
        report["schema_mismatch"] = [k for k,v in reference["schema"].items()
                                     if report["schema"].get(k) != v]
        report["block_agreement"] = sorted({b for _,b in report["blocks"]}) == sorted(
            report["FileMetaDataAux./FileMetaDataAux.lumiBlocks"][0])
        save("metadata/"+file+".json", report)
    return report


def decision(d):
    if any(d[k] for k in ("within", "across", "wrong_run", "development_run", "window_overlap")) or not d["block_agreement"]:
        return "identity"
    if d["schema_mismatch"]:
        return "rejected schema"
    return "policy unresolved"


def review(replay=False):
    import psutil
    start = time.monotonic()
    seen, blocks, attempts = set(), set(), {}
    rows = plan()
    access = json.loads((OUT/"logs/access.json").read_bytes())
    for r, a in zip(rows, access):
        if r["file"] != a["file"]:
            raise ValueError("order")
        if "stage_error" in a:
            status = "integrity" if a["stage_error"] == "integrity" else "inaccessible"
        else:
            report = OUT / ("metadata/"+r["file"]+".json")
            if not replay:
                d = inspect_local(r, a, seen, blocks)
            elif report.exists():
                d = json.loads(report.read_bytes())
                if d["file"] != r["file"]:
                    raise ValueError("report mismatch")
            else:
                raise FileNotFoundError(report)
            status = decision(d)
        attempts[r["file"]] = status
    save("ledgers/review.json", ledger(rows, attempts))
    save("ledgers/policy.json", {
        "A": DIRECT, "B": {},
        "C": "All unresolved A frame rows, including unsupported schemas. No certification.",
        "evidence": "E2_4_2_A2_PROVENANCE_RESOLUTION.md",
    })
    if replay:
        return
    save("logs/local.json", dict(seconds=time.monotonic()-start, free=shutil.disk_usage(".").free,
                                 peak_working_set=psutil.Process().memory_info().peak_wset))


def fetch_screen():
    """Run once in a fresh workspace. Never retry an existing ledger."""
    if (OUT/"logs/access.json").exists():
        raise FileExistsError("prior inspection")
    budget = dict(start=time.monotonic(), bytes=0, cache=0)
    reports = []
    rows = plan()
    if rows != json.loads((OUT/"manifests/screen.json").read_bytes()):
        raise ValueError("frame drift")
    for r in rows:
        d = dict(url="https://opendata.cern.ch/record/"+r["record"]+"/files/"+r["key"],
                 requests=0, payload=0, checksum=r["checksum"], file=r["file"])
        if budget["bytes"] + int(r["size"]) > 4*G:
            break
        remote = Remote(r, d, budget)
        try:
            d["root"] = remote.read(403)[:4] == b"root"
        except (OSError, ValueError, EOFError) as e:
            d["range_error"] = str(e)
            try:
                remote.stage(Path("tmp")/(r["file"]+".root"))
            except (OSError, ValueError, EOFError) as e:
                d["stage_error"] = str(e)
        d["elapsed_cumulative"] = time.monotonic()-budget["start"]
        reports.append(d)
        save("logs/access.json", reports)
        if len(reports)%2 == 0 and all("sha256" in x for x in reports[-2:]):
            break  # review both strata for shared blockers
        if "root" in d:
            raise RuntimeError("range support changed, review before proceeding")


if __name__ == "__main__":
    review()
