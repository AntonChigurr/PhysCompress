"""Supplemental solver replay for held-out, independent of timed file selection."""
from fractions import Fraction
import json
from pathlib import Path
import time

import e22_run as bench
from physcompress.codec import decode_file


def main():
    work = Path("tmp/e2_2/heldout")
    original = decode_file((work/"canonical.pc").read_bytes())
    config = json.loads(Path("configs/e1.json").read_text())
    bench.peaks = {}
    bench.deadline = time.perf_counter()+1800
    with bench.ProcessPoolExecutor(4) as bench.pool, Path("results/e2_2/heldout/solver.jsonl").open("w") as log:
        for tol in config["tolerances"]:
            g = bench.Guarantees(Fraction(tol), **{k: Fraction(v) for k,v in config["guarantees"].items()})
            for rep in range(4):
                for compact in (True,False):
                    for method in bench.TREE[1:]:
                        jobs = bench.parallel(original,g,method,compact)
                        blob,_ = bench.encode_file(row for row,info in jobs)
                        decoded = bench.decode_file(blob)
                        checks = bench.parallel(original,g,"check",decoded)
                        assert all(c.accepted for c in checks)
                        for i,(row,info) in enumerate(jobs):
                            print(json.dumps([tol,rep,compact,method,i,info["status"],
                                              info["optimizer_s"],row.size.total,row.kind,bench.sha(blob)]),file=log)
            print(tol,flush=True)


if __name__=="__main__":
    main()
