"""Check retained E2.2 streams, including individual escaped binary64 fields."""
from collections import defaultdict
from fractions import Fraction
from pathlib import Path
import csv
import json
import struct
import sys

from e22_freeze import sha
from physcompress import codec, codec_e2 as v3, codec_a as v2
from physcompress.e21 import HYBRIDS, ORDER
from run import csv_write

ROOT = Path("results/e2_2")


def escapes(record, source, decoded):
    reader = codec.Reader(record)
    kind, n = reader.fields(codec.EVENT)
    assert n == len(source)
    flags, = reader.take(1)
    m, groups = n, range(n)
    if flags & 2:
        m, = reader.fields(v3.COUNT)
        sizes = [(m-1).bit_length()]*n
        groups = codec.unpack(reader.take(v3._bytes(sizes)), sizes)
    if kind == v3.TREE:
        reader.take(((m-1).bit_length()*(m-1)+7)//8)
    count = 0
    for axis, size in enumerate((n, m, m)):
        widths = v3._widths_decode(reader, size)
        active = [w for w in widths if w != v3.ESC]
        if axis and flags & 1:
            reader.take(1 if flags & (2 << axis) else len(active))
        reader.take(v3._bytes(active))
        fields = {i: bytes(reader.take(8)) for i,w in enumerate(widths) if w == v3.ESC}
        count += len(fields)
        for i, k in enumerate(groups if axis else range(n)):
            if k in fields:
                assert struct.pack("<d",source[i][axis]) == fields[k] == struct.pack("<d",decoded[i][axis])
    assert reader.pos == len(record)
    return count


def check(name):
    dest = ROOT/name
    work = Path("tmp/e2_2")/name
    manifest = json.loads((ROOT/"manifests"/(name+".json")).read_text())
    raw = (work/"canonical.pc").read_bytes()
    assert sha(raw) == manifest["sha256"]
    original = codec.decode_file(raw)
    rows = defaultdict(list)
    with (dest/"events.csv").open() as f:
        for row in csv.DictReader(f):
            rows[row["tolerance"],row["method"]].append(row)
    counts = []
    hashes = {}
    with (dest/"summary.csv").open() as f:
        for s in csv.DictReader(f):
            tol, method = s["tolerance"], s["method"]
            hashes[tol,method] = s["sha256"]
            policy = method.removesuffix("+zstd")
            directory = work/tol.replace("/","_")
            data = (directory/(method+".pc")).read_bytes()
            bare = (directory/(policy+".pc")).read_bytes()
            assert sha(data) == s["sha256"] and len(data) == int(s["actual_bytes"])
            assert data == (bare if policy == method else codec.zstd_wrap(bare))
            assert int(s["pairs"]) == sum(len(e)*(len(e)-1)//2 for e in original)
            assert Fraction(s["exact_error"]) <= Fraction(tol)
            assert int(s["repetitions"]) == 3
            assert s["replicate_sha256"].split(";") == [s["sha256"]]*4
            assert all(int(s[k])==0 for k in ("coordinate_violations","pair_violations","zero_pair_violations"))
            decoded = v3.decode_file(data)
            pos = codec.HEADER.size
            escaped = raw_count = raw_bytes = 0
            for i,(source,event,r) in enumerate(zip(original,decoded,rows[tol,policy],strict=True)):
                assert i == int(r["event"]) and len(source) == len(event) == int(r["n"])
                n = int(r["record_bytes"])
                rec = bare[pos:pos+n]
                pos += n
                if rec[0] == 0:
                    assert v3.raw_record(source).data == rec == v3.raw_record(event).data
                    raw_count += 1
                    raw_bytes += n
                elif policy != "event-v2":
                    escaped += escapes(rec,source,event)
                if policy == "event-v2":
                    r["mode"] = v2.NAMES[rec[0]]
                suffix = "-literal" if policy.endswith("-literal") else ""
                modes = HYBRIDS.get(policy.removesuffix(suffix))
                if modes:
                    best = min((rows[tol,m+suffix][i] for m in modes),
                               key=lambda x:(int(x["record_bytes"]),ORDER.index(x["method"].removesuffix(suffix))))
                    assert (r["mode"],n) == (best["mode"],int(best["record_bytes"]))
            assert pos+codec.CRC.size == len(bare)
            assert raw_count == int(s["fallbacks"]) and escaped*8 == int(s["escape"])
            counts.append(dict(tolerance=tol,method=method,escaped_fields=escaped,
                               raw_records=raw_count,raw_record_bytes=raw_bytes,
                               distinct_hashes=len(set(s["replicate_sha256"].split(";")))))
    assert len(counts)==len(hashes)==190
    with (dest/"standalone.csv").open() as f:
        direct = list(csv.DictReader(f))
        assert len(direct)==(10 if name=="heldout" else 2)
        for r in direct:
            assert r["hashes"].split(";")==[hashes[r["tolerance"],r["method"]]]*4
    if name=="large":
        with (dest/"verified.jsonl").open() as f:
            verified = [json.loads(line) for line in f]
        assert len({(t,rep,m) for t,rep,m,*_ in verified})==760
        assert all(hashes[t,m]==digest for t,rep,m,size,digest,*_ in verified)
    csv_write(dest/"checks.csv",counts)
    csv_write(dest/"events.csv",[r for group in rows.values() for r in group])
    print(name,len(counts),"complete streams checked")


if __name__ == "__main__":
    for corpus in sys.argv[1:]:
        check(corpus)
