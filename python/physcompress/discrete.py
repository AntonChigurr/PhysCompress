"""E1.0-A bounded relaxation and local discrete rounding."""
from dataclasses import dataclass
from fractions import Fraction
from itertools import product
import math
import time

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp, minimize
from scipy.sparse import coo_matrix

from .codec import MAX_BITS
from .optimize import PairProblem, widths_for_logs

LOG2 = math.log(2)
_MARGIN = 2e-12


@dataclass
class Bounded:
    z: np.ndarray | None
    widths: list[int] | None
    status: str
    seconds: float
    model_bits: float | None = None
    model_lower_estimate: float | None = None
    residual: float | None = None
    repaired: bool = False


@dataclass
class Joint:
    widths: list[int] | None
    status: str
    seconds: float
    incumbent: float | None = None
    lower_bound: float | None = None
    gap: float | None = None
    states: int = 0
    conflicts: int = 0


def exp_enclosure(x, degree=14):
    """Rational Taylor lower bound and geometric-tail upper bound for 0 <= x <= 1."""
    if not 0 <= x <= 1:
        raise ValueError("unsupported Taylor interval")
    term = total = Fraction(1)
    for n in range(1, degree + 1):
        term *= x / n
        total += term
    return total, total + (term * x / (degree + 1)) / (1 - x / (degree + 2))


def exp_le_rational(x, rhs):
    if rhs < 1 + x:
        return False
    if x == 0:
        return rhs >= 1
    if x > 1:
        return None
    low, high = exp_enclosure(x)
    if high <= rhs:
        return True
    if low > rhs:
        return False
    return None


def ideal_radii(widths, domains):
    return tuple(Fraction(scale) / 2**int(width) for scale, width in zip(domains.scales, widths, strict=True))


def within_caps(widths, guarantee, domains):
    r, a, b = ideal_radii(widths, domains)
    return (a <= guarantee.x_cap and b <= guarantee.y_cap and
            exp_le_rational(r, guarantee.energy_factor) is True)


def rational_compatible(p, q, left, right, guarantee, domains):
    r, a, b = ideal_radii(left, domains)
    s, c, d = ideal_radii(right, domains)
    x = abs(Fraction(p[1]) - Fraction(q[1]))
    y = abs(Fraction(p[2]) - Fraction(q[2]))
    upper = (x+a+c)**2 + (y+b+d)**2
    return exp_le_rational(r+s, (1+guarantee.epsilon) * (x*x+y*y) / upper)


def bounded_allocate(event, guarantee, domains):
    start = time.perf_counter()

    def finish(z, widths, status, **kw):
        return Bounded(z, widths, status, time.perf_counter() - start, **kw)

    try:
        prob = PairProblem(event, guarantee)
    except ValueError as exc:
        return finish(None, None, str(exc))
    scales = np.log(np.tile(domains.scales, len(event)))
    lo = scales - MAX_BITS * LOG2
    hi = prob.cap
    if not len(event):
        return finish(hi, [], "empty", model_bits=0.)
    floor_residual = prob.values(lo)
    if np.any(lo > hi) or np.any(floor_residual > _MARGIN):
        return finish(None, None, "width-limit infeasibility",
                      residual=float(floor_residual.max()) if len(floor_residual) else None)
    rows = prob.exact_keep(event, guarantee)
    z = hi.copy()
    status = "cap-optimal"
    multipliers = np.zeros(len(prob.rows))
    if np.any(prob.values(z) > 0):
        initial = lo.copy()
        if np.any(floor_residual > 0):
            return finish(None, None, "width-limit boundary unresolved",
                          residual=float(floor_residual.max()))
        # Warm start on the bound-to-cap line, keeping a strict feasible point when possible.
        a, b = 0., 1.
        for _ in range(32):
            mid = (a + b) / 2
            trial = lo + mid * (hi-lo)
            if np.all(prob.values(trial) <= 0):
                initial, a = trial, mid
            else:
                b = mid
        result = minimize(lambda x: -float(x.sum()), initial, jac=lambda x: -np.ones_like(x),
                          bounds=Bounds(lo, hi),
                          constraints={"type": "ineq", "fun": lambda x: -prob.values(x, rows),
                                       "jac": lambda x: -prob.jacobian(x, rows)},
                          method="SLSQP", options={"ftol": 2e-10, "maxiter": 120})
        status = f"SLSQP {result.status}: {result.message}"
        if not result.success or not np.all(np.isfinite(result.x)):
            return finish(None, None, status)
        z = np.clip(result.x, lo, hi)
        supplied = getattr(result, "multipliers", None)
        if supplied is None or len(supplied) != len(rows) or not np.all(np.isfinite(supplied)):
            multipliers = None
        else:
            multipliers[rows] = np.maximum(0, supplied)
    raw = z.copy()
    residual = prob.values(z)
    if np.any(residual > 0):
        # Move only toward the feasible lower bound, never below the width cap.
        for step in (1e-10, 1e-9, 1e-8, 1e-7, 1e-6, 1e-5):
            z = np.maximum(lo, raw-step)
            residual = prob.values(z)
            if np.all(residual <= 0):
                break
        else:
            return finish(None, None, status + "; full residual rejected", residual=float(residual.max()))
    widths = np.minimum(widths_for_logs(z, np.exp(scales)), MAX_BITS).tolist()
    if any(not within_caps(widths[k:k+3], guarantee, domains) for k in range(0, len(widths), 3)):
        return finish(None, None, "width-limit cap unresolved")
    bits = float(((scales-z)/LOG2).sum())
    lower = None
    if multipliers is not None:
        gradient = 1 - multipliers @ prob.jacobian(z)
        box_lo = np.maximum(lo, z.sum() - (hi.sum()-hi))
        upper_objective = z.sum() - multipliers @ residual + np.maximum(
            gradient*(box_lo-z), gradient*(hi-z)).sum()
        estimate = float((scales.sum()-upper_objective)/LOG2)
        if math.isfinite(estimate) and estimate <= bits + 1e-7:
            lower = min(estimate, bits)
    return finish(z, widths, status, model_bits=bits, model_lower_estimate=lower,
                  residual=float(residual.max()) if len(residual) else None,
                  repaired=bool(np.any(z != raw)))


def particle_states(logs, guarantee, domains):
    target = np.clip((np.log(domains.scales) - logs) / LOG2, 0, MAX_BITS)
    choices = [sorted({math.floor(w), math.ceil(w)}) for w in target]
    return [state for state in product(*choices) if within_caps(state, guarantee, domains)]


def incompatible_rows(event, states, guarantee, domains):
    """Numerical pair decisions away from the threshold, rational enclosures near it."""
    prepared = [np.asarray(domains.scales) * np.exp2(-np.asarray(s, dtype=float)) for s in states]
    threshold = 1 + float(guarantee.epsilon)
    conflicts = []
    for i, p in enumerate(event):
        ri = prepared[i][:, None, :]
        for j in range(i):
            q = event[j]
            r = ri + prepared[j][None, :, :]
            x, y = abs(p[1]-q[1]), abs(p[2]-q[2])
            norm = math.hypot(x, y)
            check = np.exp(r[:, :, 0]) * np.square(np.hypot(x+r[:, :, 1], y+r[:, :, 2])/norm)
            for a, b in np.argwhere(check > threshold - _MARGIN):
                if (check[a, b] > threshold + _MARGIN or
                        rational_compatible(p, q, states[i][a], states[j][b], guarantee, domains) is not True):
                    conflicts.append((i, int(a), j, int(b)))
    return conflicts


def joint_round(event, bounded, guarantee, domains, time_limit=5.):
    start = time.perf_counter()

    def finish(widths, status, **kw):
        return Joint(widths, status, time.perf_counter()-start, **kw)

    if bounded.z is None:
        return finish(None, "not run")
    if not event:
        return finish([], "empty", incumbent=0., lower_bound=0., gap=0.)
    states = [particle_states(z, guarantee, domains) for z in bounded.z.reshape(-1, 3)]
    if any(not s for s in states):
        return finish(None, "no cap-compatible state", states=sum(map(len, states)))
    conflicts = incompatible_rows(event, states, guarantee, domains)
    offsets = np.cumsum([0] + list(map(len, states)))
    total = int(offsets[-1])
    rows = [i for i, ss in enumerate(states) for _ in ss]
    cols = list(range(total))
    for row, (i, a, j, b) in enumerate(conflicts, len(event)):
        rows.extend((row, row))
        cols.extend((offsets[i]+a, offsets[j]+b))
    coeff = coo_matrix((np.ones(len(rows)), (rows, cols)),
                       shape=(len(event)+len(conflicts), total)).tocsc()
    restrictions = LinearConstraint(coeff, np.r_[np.ones(len(event)), np.full(len(conflicts), -np.inf)], 1)
    costs = np.asarray([sum(state) for group in states for state in group], dtype=float)
    result = milp(costs, integrality=np.ones(total), bounds=Bounds(0, 1),
                  constraints=restrictions, options={"time_limit": min(time_limit, 5.), "mip_rel_gap": 0.})
    chosen = None
    if result.x is not None and np.all(np.isfinite(result.x)):
        selected = result.x > .5
        if (np.allclose(result.x, selected, atol=1e-5, rtol=0) and
                np.all((coeff @ selected) <= 1) and
                all(selected[a:b].sum() == 1 for a, b in zip(offsets[:-1], offsets[1:], strict=True))):
            chosen = [w for ss, a, b in zip(states, offsets[:-1], offsets[1:], strict=True)
                      for state in [ss[int(np.argmax(selected[a:b]))]] for w in state]
    bound = getattr(result, "mip_dual_bound", None)
    gap = getattr(result, "mip_gap", None)
    return finish(chosen, f"HiGHS {result.status}: {result.message}",
                  incumbent=float(sum(chosen)) if chosen is not None else None,
                  lower_bound=float(bound) if bound is not None and math.isfinite(bound) else None,
                  gap=float(gap) if gap is not None and math.isfinite(gap) else None,
                  states=total, conflicts=len(conflicts))
