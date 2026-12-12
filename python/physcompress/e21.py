"""Deterministic event-local selection over verified geometric records."""
from pathlib import Path
import sys

from .codec_e2 import decode_record, encode_file, raw_record
from .e2 import Context
from .verify import verify_event

SCALAR = ("scalar-global", "scalar-local", "scalar-shared")
TREE = ("tree-uniform", "tree-greedy", "tree-convex")
ORDER = SCALAR + TREE + ("raw",)
HYBRIDS = {"scalar-hybrid": SCALAR, "hybrid": SCALAR+TREE[:2], "hybrid-convex": SCALAR+TREE}


def shortest(candidates, methods):
    """Ties use the fixed policy order, then raw."""
    return min((*methods, "raw"), key=lambda name: (len(candidates[name].data), ORDER.index(name)))


def event_candidates(event, guarantee, compact=True, methods=SCALAR+TREE):
    candidates = {"raw": raw_record(event)}
    costs = {}
    contexts = {}
    for method in methods:
        tree = method in TREE
        key = method != "scalar-global", tree or method == "scalar-shared", tree
        if key not in contexts:
            contexts[key] = Context(event, guarantee, *key, compact=compact)
        row, info = contexts[key].select(method)
        if not verify_event(event, decode_record(row.data), guarantee).accepted:
            raise RuntimeError("hybrid candidate failed exact verification")
        candidates[method] = row
        costs[method] = info
    return candidates, costs


def encode(events, guarantee, policy="hybrid", compact=True):
    methods = HYBRIDS[policy]
    rows, choices = [], []
    for event in events:
        candidates, _ = event_candidates(event, guarantee, compact, methods)
        choice = shortest(candidates, methods)
        rows.append(candidates[choice])
        choices.append(choice if candidates[choice].kind else "raw")
    data, accounting = encode_file(rows)
    return data, accounting, tuple(choices)


def main():
    import argparse
    from .__main__ import options, guarantee_from_args, read_events
    from .codec import zstd_wrap
    from .codec_e2 import decode_file
    from .verify import verify_dataset

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--policy", choices=tuple(HYBRIDS), default="hybrid")
    parser.add_argument("--literal-scales", action="store_true")
    parser.add_argument("--zstd", action="store_true")
    options(parser)
    args = parser.parse_args()
    events = read_events(args.original)
    guarantee = guarantee_from_args(args)
    data, _, _ = encode(events, guarantee, args.policy, not args.literal_scales)
    if args.zstd:
        data = zstd_wrap(data)
    if not all(check.accepted for check in verify_dataset(events, decode_file(data), guarantee)):
        return 1
    args.output.write_bytes(data)
    return 0


if __name__ == "__main__":
    sys.exit(main())
