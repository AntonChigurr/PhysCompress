"""Recheck the retained files against the measured tables, outside the timer."""
import argparse
from collections import Counter
import csv
import json
from pathlib import Path
from fractions import Fraction
from concurrent.futures import ProcessPoolExecutor
from smoke import TOLS, METHODS, sha, save, generate, controls, v4, verify, Guarantees, zstd_wrap


def check(job):
    row, work, detail = job
    tol, method = row["tolerance"], row["method"]
    policy = method.removesuffix("+zstd")
    root = work/tol.replace("/", "_")
    blob = (root/(method+".bin")).read_bytes()
    bare = (root/(policy+".bin")).read_bytes()
    assert blob == (bare if method == policy else zstd_wrap(bare))
    assert len(blob) == int(row["actual_bytes"]) and sha(blob) == row["sha256"]
    assert len(bare) == int(row["inner_bytes"]) == sum(int(row[k]) for k in v4.SECTIONS)
    decoder = controls.decode if policy in ("raw","float32") else v4.decode
    out, masks, records, version = decoder(blob)
    source = generate()
    g = Guarantees(Fraction(tol))
    verdict = verify(source, out, g, masks)
    assert verdict.accepted and all(str(value) == row[key] for key,value in vars(verdict).items())
    for i,(event, info, rec) in enumerate(zip(source,detail,records,strict=True)):
        assert int(info["event"]) == i and int(info["n"]) == len(event)
        assert sum(rec["sections"].values()) == int(info["record_bytes"])
        assert all(int(info[k]) == rec["sections"].get(k,0) for k in v4.SECTIONS[1:])
        if version == 4:
            assert int(info["mass_tag"]) == v4.mass_block(tuple(p[3] for p in event))[0]
            assert ("raw","scalar","tree")[rec["kind"]] == info["mode"].split("-")[0]
    return dict(tolerance=tol, method=method, events=len(out), particles=verdict.particles,
                pairs=verdict.pairs, mass_words=verdict.particles,
                fallback_nonempty=sum(bool(x["reason"]) and int(x["n"])>0 for x in detail),
                raw_empty=sum(x["mode"]=="raw" and int(x["n"])==0 for x in detail),
                sha256=sha(blob), accepted=True)


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument("--out",type=Path,default=Path("results/e2_3_2"))
    cli.add_argument("--work",type=Path,default=Path("tmp/e232"))
    args = cli.parse_args()
    if not __debug__:
        raise RuntimeError("audit requires assertions")
    manifest = json.loads((args.out/"manifests/smoke.json").read_text())
    assert sha(controls.encode(generate(),Guarantees(),False)[0]) == manifest["raw_sha256"]
    with (args.out/"summary.csv").open() as f:
        rows = list(csv.DictReader(f))
    with (args.out/"events.csv").open() as f:
        events = list(csv.DictReader(f))
    assert Counter((r["tolerance"],r["method"]) for r in rows) == Counter(
        (t,m+s) for t in TOLS for m in METHODS for s in ("","+zstd"))
    jobs = [(r,args.work,[e for e in events if e["method"]==r["method"].removesuffix("+zstd")
                          and e["tolerance"]==r["tolerance"]]) for r in rows]
    with ProcessPoolExecutor(5) as pool:
        checked = list(pool.map(check,jobs))
    save(args.out/"manifests/checked.csv",checked)
    print(len(checked),"verified files")


if __name__ == "__main__":
    main()
