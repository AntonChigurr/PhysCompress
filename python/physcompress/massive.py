"""Command line entry point for the GeV canonical PHYC v4 profile."""
import argparse
from fractions import Fraction
import json
from pathlib import Path
import sys
import time

from . import codec_v4 as v4
from .massive_hybrid import encode, HYBRIDS, SCALAR, TREE
from .verify_massive import Guarantees, canonical, verify


def read(path):
    obj = json.loads(path.read_text(encoding="utf-8"),
                     parse_int=lambda s: -0.0 if s == "-0" else int(s))
    if (not isinstance(obj, dict) or set(obj) != {"unit","events"} or obj["unit"] != "GeV"
            or not isinstance(obj["events"],list)):
        raise ValueError("expected GeV canonical object with unit and events only")
    return tuple(map(canonical, obj["events"]))


def binary(path):
    if path.stat().st_size > v4.c.MAX_FILE:
        raise ValueError("file size limit")
    return path.read_bytes()


def rational(text):
    try:
        return Fraction(text)
    except (ValueError, ZeroDivisionError) as exc:
        raise argparse.ArgumentTypeError("invalid rational value") from exc


def report(data):
    print(json.dumps(data, default=str, allow_nan=False, sort_keys=True))


def profile(args):
    g = Guarantees(args.epsilon, args.factor, args.x_cap, args.y_cap)
    default = Guarantees()
    if g.energy_factor > default.energy_factor or g.x_cap > default.x_cap or g.y_cap > default.y_cap:
        raise ValueError("caps may only be tightened in this profile")
    return g


def inspect(blob):
    events, _, rows, version = v4.decode(blob)
    result = dict(version=version, events=len(events), particles=sum(map(len,events)),
                  actual_bytes=len(blob), inner_bytes=len(v4.unwrap(blob)))
    if version == 4:
        result.update(records=rows, sections=v4.accounting(rows))
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(prog="python -m physcompress.massive")
    sub = parser.add_subparsers(dest="command", required=True)
    for cmd in ("compress","decompress","inspect","account","verify","smoke"):
        p = sub.add_parser(cmd)
        p.add_argument("input", type=Path)
        if cmd in ("compress","decompress","verify"):
            p.add_argument("file", type=Path)
        if cmd in ("compress","verify","smoke"):
            p.add_argument("--epsilon",type=rational,default=Fraction(1,100))
            p.add_argument("--factor",type=rational,default=Fraction(101,100))
            p.add_argument("--x-cap",type=rational,default=Fraction(1,1000))
            p.add_argument("--y-cap",type=rational,default=Fraction(1,1000))
        if cmd in ("compress","smoke"):
            p.add_argument("--policy",choices=(*HYBRIDS,*SCALAR,*TREE),default="hybrid")
            p.add_argument("--steps",type=int,default=64)
            p.add_argument("--zstd",action="store_true")
    args = parser.parse_args(argv)
    try:
        if args.command in ("compress","verify","smoke"):
            original = read(args.input)
            g = profile(args)
            info = {}
            if args.command == "verify":
                blob = binary(args.file)
            else:
                start = time.perf_counter()
                blob, decisions = encode(original,g,args.policy,args.zstd,args.steps)
                info.update(encode_with_checks_s=time.perf_counter()-start, decisions=decisions)
                if args.command == "compress":
                    args.file.write_bytes(blob)
                    blob = binary(args.file)
            start = time.perf_counter()
            events,masks,_,version = v4.decode(blob)
            info.update(decode_s=time.perf_counter()-start,version=version,actual_bytes=len(blob))
            start = time.perf_counter()
            result = verify(original,events,g,masks)
            report(dict(result.report(g), verify_s=time.perf_counter()-start, **info))
            return int(not result.accepted)
        blob = binary(args.input)
        if args.command == "decompress":
            events = v4.decode_file(blob)
            args.file.write_text(json.dumps(dict(unit="GeV",events=events),allow_nan=False)+"\n",
                                 encoding="utf-8")
        else:
            data = inspect(blob)
            if args.command == "account":
                data.pop("records",None)
            report(data)
        return 0
    except (ValueError, OSError, ArithmeticError) as exc:
        report(dict(accepted=False, error=str(exc)))
        return 2


if __name__ == "__main__":
    sys.exit(main())
