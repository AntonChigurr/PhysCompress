"""Codec policies for the E1.0-A factorial ablation."""
from dataclasses import asdict
import argparse
import json
from pathlib import Path
from itertools import combinations
import math
import time

from .__main__ import guarantee_from_args, options, read_events
from .codec import ADAPTIVE, F64, MAX_BITS, decode_float, decoded_payload, encode_records, float_payload, packed_payload, pack, transformed, zstd_wrap
from .codec_a import AXIS, GLOBAL, INDIVIDUAL, NAMES, RAW, Record, adaptive_record, decode_file, encode_v2
from .discrete import bounded_allocate, joint_round
from .encode import is_supported
from .optimize import greedy_allocate
from .verify import canonical_event, verify_dataset, verify_event

METHODS = ("independent-v1", "joint-v1", "greedy-v2", "independent-v2", "joint-v2", "event-v2")


def shared_profiles(global_widths):
    # Fixed development-only search grid. Energy/axis perturbations of the frozen global profile.
    e, a, b = global_widths
    profiles = {(w,)*3 for w in range(10, MAX_BITS+1)}
    profiles.update((min(MAX_BITS, max(0, e+de)), min(MAX_BITS, max(0, a+da)),
                     min(MAX_BITS, max(0, b+db))) for de, da, db in (
        (0,-5,-5), (0,-3,-3), (0,-2,-2), (0,-1,-1), (-2,0,0), (-1,0,0),
        (1,0,0), (2,0,0), (0,1,1), (0,2,2), (0,4,4), (0,6,6),
        (0,-2,0), (0,0,-2), (0,-4,0), (0,0,-4),
    ))
    return profiles | {global_widths}


def reason(text):
    if "duplicate" in text:
        return "duplicate directions"
    if "domain" in text:
        return "out-of-domain coordinates"
    if "width" in text or "angular separation" in text:
        return "width-limit infeasibility"
    return "continuous solver failure"


class EventTrial:
    def __init__(self, event, guarantee, domains, global_widths):
        self.event, self.guarantee, self.domains = event, guarantee, domains
        self.global_widths = global_widths
        start = time.perf_counter()
        self.values = transformed(event)
        self.supported, self.support_reason = is_supported(event, self.values, domains)
        self.closest = tuple(sorted(combinations(range(len(event)), 2), key=lambda k:
            math.hypot(event[k[0]][1]-event[k[1]][1], event[k[0]][2]-event[k[1]][2]))[:8]) if self.supported else ()
        self.setup_seconds = time.perf_counter() - start
        self._raw = self._shared = self._bounded = self._greedy = self._joint = None

    def checked_payload(self, widths):
        payload = packed_payload(self.values, widths, self.domains)
        decoded = decoded_payload(payload, widths, self.domains)
        # A failed exact check on a pair rules out this candidate. Acceptance
        # still requires the complete independent check.
        for i, j in self.closest:
            if not verify_event((self.event[i], self.event[j]), (decoded[i], decoded[j]), self.guarantee).accepted:
                return None
        return payload if verify_event(self.event, decoded, self.guarantee).accepted else None

    def fallback(self):
        if self._raw is None:
            start = time.perf_counter()
            payload = float_payload(self.event, F64)
            if not verify_event(self.event, decode_float(payload, F64), self.guarantee).accepted:
                raise RuntimeError("lossless fallback rejected")
            self._raw = Record(RAW, len(self.event), b"", payload), time.perf_counter() - start
        return self._raw

    def shared(self):
        if self._shared is None:
            start = time.perf_counter()
            n = len(self.event)
            def rank(profile):
                return ((0 if profile == self.global_widths else 3) + (n*sum(profile)+7)//8,
                        profile != self.global_widths, profile)
            chosen = None
            for p in sorted(shared_profiles(self.global_widths), key=rank):
                widths = p*n
                blob = self.checked_payload(widths)
                if blob is not None:
                    tag = GLOBAL if p == self.global_widths else AXIS
                    chosen = Record(tag, n, b"" if tag == GLOBAL else pack(p, [6]*3), blob), sum(widths)
                    break
            self._shared = chosen, time.perf_counter()-start
        return self._shared

    def allocations(self, method):
        if method == "greedy-v2":
            if self._greedy is None:
                self._greedy = greedy_allocate(self.event, self.guarantee, self.domains)
            return [self._greedy.widths], {"continuous_status": self._greedy.status,
                    "optimizer_s": self._greedy.seconds, "model_bits": self._greedy.model_bits}
        if self._bounded is None:
            self._bounded = bounded_allocate(self.event, self.guarantee, self.domains)
        b = self._bounded
        info = dict(continuous_status=b.status, optimizer_s=b.seconds, bounded_model_bits=b.model_bits,
                    bounded_model_lower_estimate=b.model_lower_estimate,
                    bounded_residual=b.residual, bounded_repaired=b.repaired,
                    ceiling_bits=sum(b.widths) if b.widths is not None else None)
        if method.startswith("independent"):
            return [b.widths], info
        if self._joint is None:
            self._joint = joint_round(self.event, b, self.guarantee, self.domains)
        j = asdict(self._joint)
        joint_widths = j.pop("widths")
        info.update({f"milp_{k}": v for k, v in j.items()})
        info["optimizer_s"] += self._joint.seconds
        return [joint_widths, b.widths], info

    def choose(self, method):
        n = len(self.event)
        if not self.supported:
            raw, cost = self.fallback()
            return raw, dict(mode="raw", fallback=True, fallback_reason=reason(self.support_reason),
                             payload_bits=None, event_encode_s=self.setup_seconds+cost, optimizer_s=0.)
        shared, shared_time = self.shared() if method.endswith("-v2") else (None, 0.)
        candidates, info = self.allocations(method) if method != "event-v2" else ([], {"optimizer_s": 0.})
        trial_start = time.perf_counter()
        best = (*shared, None) if shared else None
        checked = set()
        for source, requested in enumerate(candidates):
            if requested is None:
                continue
            for extra in (0, 1, 2, 4, 8, MAX_BITS):
                widths = tuple(min(MAX_BITS, w+extra) for w in requested)
                if widths in checked:
                    continue
                checked.add(widths)
                payload_bytes = (sum(widths)+7)//8
                if best and payload_bytes+5 >= best[0].bytes:
                    continue
                payload = self.checked_payload(widths)
                if payload is None:
                    continue
                record = (Record(INDIVIDUAL, n, pack(widths, [6]*len(widths)), payload)
                          if method.endswith("-v1") else adaptive_record(widths, payload, n))
                if best is None or record.bytes < best[0].bytes:
                    best = record, sum(widths), source
                if method.endswith("-v2") and n:
                    profile = tuple(max(widths[k::3]) for k in range(3))
                    axis_widths = profile*n
                    tag = GLOBAL if profile == self.global_widths else AXIS
                    metadata = b"" if tag == GLOBAL else pack(profile, [6]*3)
                    if (sum(axis_widths)+7)//8 + len(metadata)+5 < best[0].bytes:
                        axis = self.checked_payload(axis_widths)
                        if axis is not None:
                            best = Record(tag, n, metadata, axis), sum(axis_widths), source
                break
        elapsed = self.setup_seconds + shared_time + info["optimizer_s"] + time.perf_counter()-trial_start
        if best is None:
            raw, raw_time = self.fallback()
            if checked or method == "event-v2":
                why = "actual decoded reconstruction rejected"
            elif info.get("ceiling_bits") is None and "continuous_status" in info:
                why = reason(info["continuous_status"])
            else:
                why = "integer solver failure"
            return raw, dict(info, mode="raw", fallback=True, fallback_reason=why,
                             payload_bits=None, event_encode_s=elapsed+raw_time)
        record, bits, source = best
        return record, dict(info, mode=NAMES[record.tag], fallback=False, fallback_reason="",
                            payload_bits=bits, candidate=source, event_encode_s=elapsed)


def serialize(method, records, domains, global_widths):
    if method.endswith("-v2"):
        return encode_v2(records, domains, global_widths)
    # v1's raw tag matches v2; adaptive v1 packed tag is 1.
    from .codec import unpack
    return encode_records([(0 if r.tag == RAW else 1, r.count,
                            [] if r.tag == RAW else unpack(r.metadata, [6]*(3*r.count)), r.payload)
                           for r in records], domains, ADAPTIVE)


def main():
    from .codec import Domains
    parser = argparse.ArgumentParser(prog="python -m physcompress.audit_a")
    subs = parser.add_subparsers(dest="command", required=True)
    comp = subs.add_parser("compress")
    comp.add_argument("original", type=Path)
    comp.add_argument("output", type=Path)
    comp.add_argument("--method", choices=METHODS, default="joint-v2")
    comp.add_argument("--widths", nargs=3, type=int, default=(16, 16, 16))
    comp.add_argument("--zstd", action="store_true")
    options(comp)
    dec = subs.add_parser("decompress")
    dec.add_argument("input", type=Path)
    dec.add_argument("output", type=Path)
    ver = subs.add_parser("verify")
    ver.add_argument("original", type=Path)
    ver.add_argument("input", type=Path)
    options(ver)
    args = parser.parse_args()
    try:
        if args.command == "compress":
            events = read_events(args.original)
            guarantee, domains = guarantee_from_args(args), Domains()
            profile = tuple(args.widths)
            if any(not 0 <= w <= MAX_BITS for w in profile):
                raise ValueError("invalid global width")
            records = [EventTrial(ev, guarantee, domains, profile).choose(args.method)[0] for ev in events]
            blob, _ = serialize(args.method, records, domains, profile)
            if args.zstd:
                blob = zstd_wrap(blob)
            if not all(v.accepted for v in verify_dataset(events, decode_file(blob), guarantee)):
                raise ValueError("final file failed exact verification")
            args.output.write_bytes(blob)
        elif args.command == "decompress":
            args.output.write_text(json.dumps(decode_file(args.input.read_bytes())) + "\n", encoding="utf-8")
        else:
            return 0 if all(v.accepted for v in verify_dataset(
                read_events(args.original), decode_file(args.input.read_bytes()), guarantee_from_args(args))) else 1
    except (ValueError, OSError, RuntimeError) as exc:
        parser.exit(2, f"physcompress-a: {exc}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
