"""Bounded search over actual, independently verified PHYC v4 event bytes."""
from dataclasses import dataclass
import time

import numpy as np

from . import codec_v4 as v4
from .codec import zstd_wrap, MAX_BITS
from .codec_e2 import ESC, raw_record
from .e2 import Context
from .e21 import SCALAR, TREE, HYBRIDS
from .massive_geometry import Allocation
from .verify_massive import canonical, verify, Guarantees


@dataclass(frozen=True)
class Candidate:
    data: bytes
    mode: str
    reason: str = ""


def methods(policy):
    if policy in HYBRIDS:
        return HYBRIDS[policy]
    if policy in SCALAR+TREE:
        return (policy,)
    raise ValueError("unsupported policy")


def choose(pool, policy):
    # min is stable. Raw is last for equal lengths.
    return min((pool[m] for m in (*methods(policy), "raw")), key=lambda a: len(a.data))


def candidates(event, g, requested=SCALAR+TREE[:2], steps=64):
    if not 1 <= steps <= 4096:
        raise ValueError("iteration budget must be in 1..4096")
    event = canonical(event)
    triples = tuple(p[:3] for p in event)
    masses = tuple(p[3] for p in event)
    raw = v4.frame(raw_record(triples).data, masses)
    result = {"raw": Candidate(raw, "raw", "lossless")}
    diagnostics = {}
    cache = {}

    def check(data):
        if data not in cache:
            try:
                decoded, _, mask, _, _ = v4.decode_frame(data)
            except (ValueError, OverflowError):
                return False, set()
            bad = set()
            verdict = verify([event], [decoded], g, [mask], bad)
            cache[data] = verdict.accepted, bad
        return cache[data]

    if not check(raw)[0]:
        raise ArithmeticError("lossless record rejected")
    for method in requested:
        start = time.perf_counter()
        reason = "no smaller verified record"
        best = None
        info = dict(status="uniform", iterations=0, solver_s=0., rejected=0, trials=0)
        tree = method in TREE
        if not event or len(event) > (256 if tree else v4.MAX_PACKED):
            reason = "empty" if not event else "search size budget"
        else:
            ctx = Context(triples, g, method != "scalar-global",
                          tree or method == "scalar-shared", tree, compact=True)
            plans = list(ctx.uniform_plans())
            # Bounded joint refinement also covers tiny energy and slope caps.
            plans += [ctx.fields(((w,)*ctx.n, (w,)*ctx.m, (w,)*ctx.m)) for w in (24,32)]
            if method in TREE[1:]:
                t = time.perf_counter()
                try:
                    with np.errstate(over="raise", invalid="raise", divide="raise", under="raise"):
                        solution, status, cost = Allocation(ctx,event).solve(method == TREE[2],steps)
                    info.update(status=status, iterations=int(cost))
                    if solution is not None:
                        for inc in (0,1):
                            plans.append(ctx.fields([np.minimum(a+inc,MAX_BITS) for a in solution]))
                except (ValueError, ArithmeticError) as exc:
                    info["status"] = str(exc)
                info["solver_s"] = time.perf_counter()-t
            repair = None
            for widths in dict.fromkeys(plans):
                data = v4.frame(ctx.encode(widths).data, masses)
                if len(data) > (len(best.data) if best else len(raw)):
                    continue
                info["trials"] += 1
                passed, bad = check(data)
                if passed:
                    if best is None or len(data) < len(best.data):
                        best = Candidate(data, method)
                else:
                    info["rejected"] += 1
                    if bad:
                        repair = widths, bad
            # Absolute angular escapes reset a branch. Decode and recheck its
            # descendants on every pass, without applying the path theorem.
            for _ in range(3):
                if not repair:
                    break
                widths, bad = repair
                widths = [list(w) for w in widths]
                for i, axis in bad:
                    widths[axis][ctx.groups[i] if axis else i] = ESC
                data = v4.frame(ctx.encode(widths).data, masses)
                if len(data) > (len(best.data) if best else len(raw)):
                    break
                info["trials"] += 1
                passed, bad = check(data)
                if passed:
                    if best is None or len(data) < len(best.data):
                        best = Candidate(data, method)
                    break
                info["rejected"] += 1
                repair = widths, bad
            if info["rejected"]:
                reason = "shorter candidates rejected by exact checks"
        result[method] = best or Candidate(raw, "raw", reason)
        info.update(seconds=time.perf_counter()-start, fallback=result[method].reason)
        diagnostics[method] = info
    return result, diagnostics


def encode(events, g=Guarantees(), policy="hybrid", wrap=False, steps=64):
    if not 1 <= steps <= 4096:
        raise ValueError("iteration budget must be in 1..4096")
    original = tuple(map(canonical, events))
    count = sum(map(len,original))
    v4.require(len(original) <= v4.MAX_EVENTS and count <= v4.MAX_PARTICLES, "dataset limit")
    records, log = [], []
    requested = methods(policy)
    for event in original:
        pool, info = candidates(event, g, requested, steps)
        winner = choose(pool, policy)
        records.append(winner.data)
        log.append(dict(mode=winner.mode, fallback=winner.reason, search=info))
    inner = v4.assemble(records, count)
    blob = zstd_wrap(inner) if wrap else inner
    decoded, masks, _, _ = v4.decode(blob)
    if not verify(original, decoded, g, masks).accepted:
        raise ArithmeticError("complete file failed exact verification")
    return blob, log
