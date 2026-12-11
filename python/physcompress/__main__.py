"""Command-line interface for the E1.0 codecs."""
import argparse
from dataclasses import asdict
from fractions import Fraction
import json
from pathlib import Path

from .codec import Domains, decode_file
from .encode import METHODS, encode_dataset
from .verify import Guarantees, canonical_event, verify_dataset


def read_events(path):
    content = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(content, list):
        raise ValueError("input must be an array of events")
    return tuple(map(canonical_event, content))


def guarantee_from_args(args):
    return Guarantees(*(Fraction(value) for value in
                        (args.epsilon, args.energy_factor, args.x_cap, args.y_cap)))


def options(parser):
    parser.add_argument("--epsilon", default="1/100")
    parser.add_argument("--energy-factor", default="101/100")
    parser.add_argument("--x-cap", default="1/1000")
    parser.add_argument("--y-cap", default="1/1000")


def main():
    parser = argparse.ArgumentParser(prog="python -m physcompress")
    commands = parser.add_subparsers(dest="command", required=True)
    encode = commands.add_parser("compress")
    encode.add_argument("original", type=Path)
    encode.add_argument("compressed", type=Path)
    encode.add_argument("--method", choices=METHODS, default="phys")
    encode.add_argument("--widths", nargs=3, type=int, default=(16, 16, 16))
    encode.add_argument("--config", type=Path)
    options(encode)
    decode = commands.add_parser("decompress")
    decode.add_argument("compressed", type=Path)
    decode.add_argument("decoded", type=Path)
    verifier = commands.add_parser("verify")
    verifier.add_argument("original", type=Path)
    verifier.add_argument("compressed", type=Path)
    options(verifier)
    args = parser.parse_args()
    try:
        if args.command == "compress":
            original = read_events(args.original)
            guarantee = guarantee_from_args(args)
            domains = Domains()
            if args.config:
                params = json.loads(args.config.read_text(encoding="utf-8"))["domains"]
                domains = Domains(tuple(params["centers"]), tuple(params["scales"]))
            blob, accounting, diagnostics = encode_dataset(
                original, guarantee, domains, args.method, tuple(args.widths))
            reports = verify_dataset(original, decode_file(blob), guarantee)
            if not all(report.accepted for report in reports):
                raise ValueError("final file failed exact verification")
            args.compressed.write_bytes(blob)
            print(json.dumps({"actual_bytes": args.compressed.stat().st_size,
                              "inner_bytes": accounting.total, "inner_sections": asdict(accounting),
                              "fallbacks": sum(d.get("fallback", False) for d in diagnostics)},
                             sort_keys=True))
        elif args.command == "decompress":
            events = decode_file(args.compressed.read_bytes())
            args.decoded.write_text(json.dumps(events, allow_nan=False) + "\n", encoding="utf-8")
        else:
            reports = verify_dataset(read_events(args.original), decode_file(args.compressed.read_bytes()),
                                     guarantee_from_args(args))
            print(json.dumps([asdict(report) for report in reports], default=str, sort_keys=True))
            return 0 if all(report.accepted for report in reports) else 1
    except (ValueError, OSError, RuntimeError) as exc:
        parser.exit(2, f"physcompress: {exc}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
