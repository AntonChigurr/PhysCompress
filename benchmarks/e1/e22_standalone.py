"""Additional production timings without benchmark candidate reuse."""
import argparse
import json
from fractions import Fraction
from pathlib import Path
from statistics import median
import time

from e22_freeze import sha
from physcompress import codec, codec_e2, e21
from physcompress.verify import Guarantees, verify_dataset
from run import csv_write, rss_peak


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("corpus",choices=("heldout","large"),default="heldout",nargs="?")
    name = parser.parse_args().corpus
    work = Path("tmp/e2_2")/name
    dest = Path("results/e2_2")/name
    data = (work/"canonical.pc").read_bytes()
    assert sha(data) == json.loads((dest.parent/"manifests"/(name+".json")).read_text())["sha256"]
    events = codec.decode_file(data)
    config = json.loads(Path("configs/e1.json").read_text())
    rows = []
    for tol in config["tolerances"] if name=="heldout" else ["1/100"]:
        g = Guarantees(Fraction(tol), **{k:Fraction(v) for k,v in config["guarantees"].items()})
        for policy in ("scalar-hybrid","hybrid"):
            times, hashes = [], []
            path = work/"standalone.pc"
            for rep in range(4):
                start = time.perf_counter()
                inner, _, _ = e21.encode(events,g,policy)
                blob = codec.zstd_wrap(inner)
                path.write_bytes(blob)
                elapsed = time.perf_counter()-start
                checks = verify_dataset(events,codec_e2.decode_file(path.read_bytes()),g)
                assert all(c.accepted for c in checks)
                hashes.append(sha(blob))
                if rep:
                    times.append(elapsed)
            rows.append(dict(tolerance=tol,method=policy+"+zstd",encode_s=median(times),
                             peak_rss_bytes=rss_peak(),hashes=";".join(hashes),samples=";".join(map(str,times))))
            csv_write(dest/"standalone.csv",rows)
            print(tol,policy,median(times),flush=True)


if __name__ == "__main__":
    main()
