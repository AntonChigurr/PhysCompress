"""Floating-point optimizer and diagnostics for the accepted convex model."""
from dataclasses import dataclass
from fractions import Fraction
import math
import time

import numpy as np
from scipy.optimize import minimize

from .codec import MAX_BITS


@dataclass
class Allocation:
    widths: list[int] | None
    status: str
    seconds: float
    objective: float | None = None
    model_bits: float | None = None
    maximum_residual: float | None = None
    numerical_gap_bits: float | None = None
    pairs: int = 0
    screened: int = 0
    iterations: int = 0


class PairProblem:
    def __init__(self, event, guarantees):
        self.n = len(event)
        data = np.asarray(event, dtype=np.float64).reshape(self.n, 3)
        self.i, self.j = np.triu_indices(self.n, 1)
        self.dx = np.abs(data[self.i, 1] - data[self.j, 1])
        self.dy = np.abs(data[self.i, 2] - data[self.j, 2])
        self.distance = np.hypot(self.dx, self.dy)
        if np.any(self.distance < 1e-14):
            raise ValueError("duplicate or numerically unsupported angular separation")
        self.offset = np.log(self.distance)
        self.allowance = math.log1p(float(guarantees.epsilon))
        try:
            caps = [math.log1p(float(guarantees.energy_factor - 1)),
                    float(guarantees.x_cap), float(guarantees.y_cap)]
        except OverflowError as exc:
            raise ValueError("unrepresentable cap in logarithmic model") from exc
        if any(not math.isfinite(h) or h <= 0 for h in caps):
            raise ValueError("zero or unrepresentable cap in logarithmic model")
        self.cap = np.tile(np.log(caps), self.n)
        self.rows = np.arange(len(self.i))
        self.cols = np.column_stack([3 * self.i + k for k in range(3)] +
                                    [3 * self.j + k for k in range(3)])

    def value_parts(self, z, rows):
        r = np.exp(z).reshape(self.n, 3)
        left, right = r[self.i[rows]], r[self.j[rows]]
        x = self.dx[rows] + left[:, 1] + right[:, 1]
        y = self.dy[rows] + left[:, 2] + right[:, 2]
        norm = np.hypot(x, y)
        f = left[:, 0] + right[:, 0] + 2 * (np.log(norm) - self.offset[rows]) - self.allowance
        return f, left, right, x, y, norm

    def values(self, z, rows=None):
        return self.value_parts(z, self.rows if rows is None else rows)[0]

    def jacobian(self, z, rows=None):
        rows = self.rows if rows is None else rows
        _, left, right, x, y, norm = self.value_parts(z, rows)
        gx, gy = (2 * (x / norm)) / norm, (2 * (y / norm)) / norm
        values = np.column_stack((left[:, 0], gx * left[:, 1], gy * left[:, 2],
                                  right[:, 0], gx * right[:, 1], gy * right[:, 2]))
        jac = np.zeros((len(rows), 3 * self.n))
        jac[np.arange(len(rows))[:, None], self.cols[rows]] = values
        return jac

    def exact_keep(self, event, guarantees):
        # exp(r_i+r_j) is energy_factor**2 at the common cap. No floating
        # threshold decides which exact cap inequalities are redundant.
        t = guarantees.energy_factor ** 2
        a, b = 2 * guarantees.x_cap, 2 * guarantees.y_cap
        angular = [(Fraction.from_float(x), Fraction.from_float(y)) for _, x, y in event]
        kept = []
        for k, (i, j) in enumerate(zip(self.i, self.j, strict=True)):
            x, y = abs(angular[i][0] - angular[j][0]), abs(angular[i][1] - angular[j][1])
            if t * ((x + a) ** 2 + (y + b) ** 2) > (1 + guarantees.epsilon) * (x*x + y*y):
                kept.append(k)
        return np.asarray(kept, dtype=np.intp)

    def numerical_gap(self, z, mult):
        value = self.values(z)
        lagrangian = float(z.sum() - mult @ value)
        g = 1 - mult @ self.jacobian(z)
        lower = z.sum() - (self.cap.sum() - self.cap)
        upper = lagrangian + np.maximum(g * (lower - z), g * (self.cap - z)).sum()
        gap = float((upper - z.sum()) / math.log(2))
        return max(0.0, gap) if math.isfinite(gap) and gap >= -1e-7 else None


def widths_for_logs(z, scales):
    requested = np.ceil((np.log(scales) - z) / math.log(2))
    return np.clip(np.where(np.isfinite(requested), requested, MAX_BITS + 1),
                   0, MAX_BITS + 1).astype(int)


def convex_allocate(event, guarantees, domains, screen=True):
    start = time.perf_counter()
    def finish(widths, status, **fields):
        return Allocation(widths, status, time.perf_counter() - start, **fields)

    try:
        problem = PairProblem(event, guarantees)
    except ValueError as exc:
        return finish(None, str(exc))
    scales = np.tile(domains.scales, len(event))
    if not len(event):
        return finish([], "empty", objective=0., model_bits=0., numerical_gap_bits=0.)
    rows = problem.exact_keep(event, guarantees) if screen else problem.rows
    info = dict(pairs=len(problem.rows), screened=len(problem.rows) - len(rows))
    smallest = np.log(scales) - MAX_BITS * math.log(2)
    at_limit = problem.values(smallest)
    if np.any(smallest > problem.cap) or np.any(at_limit > 1e-10):
        return finish(None, "no robust box at the width limit",
                      maximum_residual=float(at_limit.max()) if len(at_limit) else None, **info)
    z = problem.cap.copy()
    mult = np.zeros(len(problem.rows))
    residual = problem.values(z)
    iterations = 0
    status = "cap-optimal"
    if np.any(residual > 0):
        initial = z - math.log(2)
        for _ in range(80):
            if np.all(problem.values(initial) < 0):
                break
            initial -= math.log(2)
        else:
            return finish(None, "no numerically strict starting point", **info)
        result = minimize(
            lambda x: -float(x.sum()), initial, jac=lambda x: -np.ones_like(x),
            bounds=[(None, float(cap)) for cap in z],
            constraints={"type": "ineq", "fun": lambda x: -problem.values(x, rows),
                         "jac": lambda x: -problem.jacobian(x, rows)},
            method="SLSQP", options={"ftol": 2e-10, "maxiter": 120},
        )
        iterations = int(result.nit)
        status = f"SLSQP {result.status}: {result.message}"
        if not result.success or not np.all(np.isfinite(result.x)):
            raw = problem.values(result.x) if np.all(np.isfinite(result.x)) else np.array([])
            return finish(None, status, maximum_residual=float(raw.max()) if len(raw) else None,
                          iterations=iterations, **info)
        z = np.minimum(result.x, problem.cap) - 1e-8
        estimated = getattr(result, "multipliers", None)
        mult = None
        if estimated is not None and len(estimated) == len(rows) and np.all(np.isfinite(estimated)):
            mult = np.zeros(len(problem.rows))
            mult[rows] = np.maximum(0, estimated)
    # Unscreened full residual check, including at the returned cap-only point.
    residual = problem.values(z)
    maximum = float(residual.max()) if len(residual) else None
    if not np.all(np.isfinite(residual)) or np.any(residual > 0):
        return finish(None, f"{status}; full residual rejected", maximum_residual=maximum,
                      iterations=iterations, **info)
    allocation = widths_for_logs(z, scales)
    model = float(((np.log(scales) - z) / math.log(2)).sum())
    fields = dict(objective=float(z.sum()), model_bits=model, maximum_residual=maximum,
                  numerical_gap_bits=problem.numerical_gap(z, mult) if mult is not None else None,
                  iterations=iterations, **info)
    if np.any(allocation > MAX_BITS):
        return finish(None, f"{status}; width limit", **fields)
    return finish(allocation.tolist(), status, **fields)


def greedy_allocate(event, guarantees, domains):
    start = time.perf_counter()
    def finish(widths, status, **fields):
        return Allocation(widths, status, time.perf_counter() - start, **fields)

    if not len(event):
        return finish([], "empty", model_bits=0.)
    try:
        problem = PairProblem(event, guarantees)
    except ValueError as exc:
        return finish(None, str(exc))
    scales = np.tile(np.log(domains.scales), len(event))
    widths = widths_for_logs(problem.cap, np.exp(scales))
    if np.any(problem.values(scales - MAX_BITS * math.log(2)) > 1e-10):
        return finish(None, "no robust box at the width limit", pairs=len(problem.rows))
    if np.any(widths > MAX_BITS):
        return finish(None, "width limit", pairs=len(problem.rows))
    for turn in range(3 * len(event) * MAX_BITS + 1):
        z = scales - widths * math.log(2)
        f = problem.values(z)
        if not len(f) or f.max() <= 0:
            return finish(widths.tolist(), "greedy feasible", pairs=len(f), iterations=turn,
                          objective=float(z.sum()), model_bits=float(widths.sum()),
                          maximum_residual=float(f.max()) if len(f) else None)
        row = int(f.argmax())
        cols = problem.cols[row]
        candidates = []
        for k in cols:
            if widths[k] < MAX_BITS:
                trial = z.copy()
                trial[k] -= math.log(2)
                candidates.append((problem.values(trial, np.array([row]))[0], int(k)))
        if not candidates:
            return finish(None, "greedy width limit", pairs=len(f), iterations=turn)
        widths[min(candidates)[1]] += 1
    return finish(None, "greedy step limit")
