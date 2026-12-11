"""Encoding policy. All lossy candidates are tested with the independent verifier."""
from dataclasses import asdict
import time

from .codec import (
    ADAPTIVE, FIXED, SINGLE, COUNT, EVENT, F32, F64, FLOAT32, MAX_BITS, PACKED, RAW,
    decode_float, decoded_payload, encode_records, float_payload, packed_payload,
    raw_encode, transformed, zstd_wrap,
)
from .optimize import convex_allocate, greedy_allocate
from .verify import canonical_event, verify_event

METHODS = ("raw", "raw+zstd", "float32", "float32+zstd", "uniform", "uniform+zstd",
           "axis", "axis+zstd", "greedy", "greedy+zstd", "phys", "phys+zstd", "phys-noscreen")


def is_supported(event, values, domains):
    if len({(x, y) for _, x, y in event}) != len(event):
        return False, "duplicate direction"
    if any(not domains.centers[i % 3] - domains.scales[i % 3] <= v <=
           domains.centers[i % 3] + domains.scales[i % 3] for i, v in enumerate(values)):
        return False, "out of domain"
    return True, ""


def encode_one(event, guarantee, domains, method, fixed):
    values = transformed(event)
    supported, reason = is_supported(event, values, domains)
    details = {"fallback": False, "reason": "", "retry": 0, "optimizer_seconds": 0.0,
               "width_bits": None, "model_bits": None, "maximum_residual": None,
               "numerical_gap_bits": None, "pairs": 0, "screened": 0, "iterations": 0,
               "objective": None, "status": "fixed"}
    def fallback(why):
        payload = float_payload(event, F64)
        if not verify_event(event, decode_float(payload, F64), guarantee).accepted:
            raise RuntimeError("binary64 fallback failed exact verification")
        details.update(fallback=True, reason=why)
        return (RAW, len(event), [], payload), details

    if not supported:
        return fallback(reason)
    if method == "float32":
        try:
            payload = float_payload(event, F32)
            if verify_event(event, decode_float(payload, F32), guarantee).accepted:
                return (FLOAT32, len(event), [], payload), details
        except (OverflowError, ValueError):
            pass
        return fallback("float32 rejected; upgraded to lossless binary64")
    if method in ("phys", "phys-noscreen", "greedy"):
        allocation = (greedy_allocate(event, guarantee, domains) if method == "greedy" else
                      convex_allocate(event, guarantee, domains, screen=method == "phys"))
        fields = asdict(allocation)
        widths = fields.pop("widths")
        details.update(fields)
        details["optimizer_seconds"] = fields["seconds"]
        if widths is None:
            return fallback(allocation.status)
        increments = (0, 1, 2, 4, 8, MAX_BITS)
    else:
        widths = list(fixed) * len(event)
        increments = (0,)  # Retain the common fixed profile; binary64 is the next precision.
        details["model_bits"] = float(sum(widths))
    tried = set()
    for extra in increments:
        candidate = [min(MAX_BITS, w + extra) for w in widths]
        key = tuple(candidate)
        if key in tried:
            continue
        tried.add(key)
        payload = packed_payload(values, candidate, domains)
        decoded = decoded_payload(payload, candidate, domains)
        if verify_event(event, decoded, guarantee).accepted:
            details.update(retry=len(tried)-1, width_bits=sum(candidate))
            return (PACKED, len(event), candidate, payload), details
    details["retry"] = len(tried)-1
    return fallback("packed reconstruction rejected; upgraded to lossless binary64")


def encode_dataset(events, guarantee, domains, method="phys", fixed=(16, 16, 16)):
    if method not in METHODS:
        raise ValueError("unknown compression method")
    events = tuple(map(canonical_event, events))
    base = method.removesuffix("+zstd")
    if base == "raw":
        timings = []
        data, size = raw_encode(events, timings)
        details = [{"event_bytes_inner": COUNT.size + F64.size * len(event), "event_encode_s": elapsed}
                   for event, elapsed in zip(events, timings, strict=True)]
    else:
        mode = SINGLE if base == "uniform" else FIXED if base == "axis" else ADAPTIVE
        rows = []
        for event in events:
            start = time.perf_counter()
            record, detail = encode_one(event, guarantee, domains, base, fixed)
            detail["event_encode_s"] = time.perf_counter() - start
            rows.append((record, detail))
        records, details = zip(*rows) if rows else ((), ())
        data, size = encode_records(records, domains, mode, fixed if mode != ADAPTIVE else (0, 0, 0))
        for (tag, count, _, payload), detail in zip(records, details, strict=True):
            metadata = (18 * count + 7) // 8 if tag == PACKED and mode == ADAPTIVE else 0
            detail.update(event_bytes_inner=EVENT.size + metadata + len(payload), event_width_bytes=metadata,
                          event_payload_bytes=len(payload) if tag != RAW else 0,
                          event_fallback_bytes=len(payload) if tag == RAW else 0)
    on_disk = zstd_wrap(data) if method.endswith("+zstd") else data
    return on_disk, size, tuple(details)
