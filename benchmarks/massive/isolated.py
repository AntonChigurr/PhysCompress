"""First stage of E2.3.3. Run before shared.py."""
from smoke import peak, save, sha, clock, Guarantees, Path, json, sys
from independent import corpus, canonical, SEEDS
from physcompress.massive_hybrid import encode
import time

ROOT = Path("results/e2_3_3")
WORK = Path("tmp/e233")
POLICIES = ("scalar-hybrid", "hybrid")


def check(ok, detail):
    if not ok:
        raise ArithmeticError(detail)


def inputs(name):
    for file, digest in json.loads((ROOT/"manifests/freeze.json").read_text())["sources"].items():
        check(sha(Path(file).read_bytes().replace(b"\r\n", b"\n")) == digest, file)
    rows = list(corpus(name))
    events = tuple(r[2] for r in rows)
    manifest = dict(seed=SEEDS[name], sha256=sha(canonical(rows)), events=len(rows),
                    particles=sum(map(len,events)), pairs=sum(len(e)*(len(e)-1)//2 for e in events))
    return rows, events, manifest


def isolated(name):
    start = time.time()
    dest = ROOT/name
    dest.mkdir(exist_ok=True)
    work = WORK/name
    work.mkdir(exist_ok=True, parents=True)
    (work/"start").write_text(str(start))
    rows, events, manifest = inputs(name)
    print(manifest, flush=True)
    (ROOT/f"manifests/{name}.json").write_text(json.dumps(manifest, indent=2)+"\n")
    (work/"input.json").write_bytes(canonical(rows))
    log = []
    for method in POLICIES:
        for rep in range(4):
            t = clock()
            blob, _ = encode(events, Guarantees(), method, wrap=True, steps=32)
            seconds = clock()-t
            record = dict(method=method, rep=rep, seconds=seconds, size=len(blob),
                          sha256=sha(blob), peak=peak(), elapsed=time.time()-start)
            print(record, flush=True)
            log.append(record)
            save(dest/"isolated.csv", log)
            check(record["elapsed"] < 7200, "timeout")


if __name__ == "__main__":
    isolated(sys.argv[1])
