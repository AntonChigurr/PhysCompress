"""Deterministic angular trees, exact dyadic residuals, and the E2 convex model."""
from dataclasses import dataclass
from fractions import Fraction
from itertools import combinations
import math
import time

import numpy as np
from scipy.optimize import Bounds, minimize

from .codec import MAX_BITS


def directions(event, shared):
    vertices, groups, lookup = [], [], {}
    for _, x, y in event:
        key = (x, y)
        if not shared or key not in lookup:
            lookup[key] = len(vertices)
            vertices.append(key)
        groups.append(lookup[key])
    return tuple(vertices), tuple(groups)


def mst(vertices):
    """Prim rooted at slot zero, keyed by exact squared Euclidean distances."""
    n = len(vertices)
    if n < 2:
        return (-1,) * n
    points = [tuple(map(Fraction, v)) for v in vertices]
    visited, parents, keys = {0}, [-1] + [0]*(n-1), [None]*n

    def distance(i, j):
        return sum((a-b)**2 for a, b in zip(points[i], points[j], strict=True))

    for j in range(1, n):
        keys[j] = distance(0, j)
    while len(visited) < n:
        i = min((j for j in range(1, n) if j not in visited), key=lambda j: (keys[j], parents[j], j))
        visited.add(i)
        for j in range(1, n):
            if j not in visited:
                candidate = distance(i, j)
                if (candidate, i) < (keys[j], parents[j]):
                    keys[j], parents[j] = candidate, i
    return tuple(parents)


def root_paths(parents):
    paths = []
    for i in range(len(parents)):
        path, visited = [], set()
        while i:
            if i in visited or not 0 <= i < len(parents):
                raise ValueError("invalid tree parent or cycle")
            visited.add(i)
            path.append(i)
            i = parents[i]
        paths.append(frozenset(path))
    if parents and parents[0] != -1:
        raise ValueError("invalid root")
    return tuple(paths)


def pow2_scale(value):
    """Smallest available power of two covering the exact signed value."""
    value = abs(value)
    if not value:
        return -20
    e = value.numerator.bit_length() - value.denominator.bit_length()
    e += value > Fraction(2)**e
    return e if -127 <= e <= 127 else None


def angular_residuals(vertices, parents=None):
    points = [tuple(map(Fraction, v)) for v in vertices]
    return tuple(p if i == 0 or parents is None else tuple(
        a-b for a, b in zip(p, points[parents[i]], strict=True)) for i, p in enumerate(points))


@dataclass
class Solution:
    widths: tuple | None
    status: str
    cpu_seconds: float
    model_bits: float | None = None
    residual: float | None = None
    full_rows: int = 0
    screened_rows: int = 0


class TreeProblem:
    def __init__(self, event, vertices, groups, parents, scales, guarantee):
        self.n, self.m = len(event), len(vertices)
        self.scales = np.asarray(scales)
        self.log_scales = np.log(self.scales)
        paths = root_paths(parents)
        inv = np.zeros((self.m, self.m))
        for i, path in enumerate(paths):
            inv[i, list(path | {0})] = 1
        self.path_abs = inv
        pairs = [(i,j) for i,j in combinations(range(self.n),2) if groups[i] != groups[j]]
        self.i, self.j = map(lambda k: np.array(k, dtype=int), zip(*pairs)) if pairs else (
            np.array([], dtype=int), np.array([], dtype=int))
        self.path = np.zeros((len(pairs), self.m))
        for k, (i, j) in enumerate(pairs):
            self.path[k, list(paths[groups[i]] ^ paths[groups[j]])] = 1
        self.dx = np.array([abs(event[i][1]-event[j][1]) for i,j in pairs])
        self.dy = np.array([abs(event[i][2]-event[j][2]) for i,j in pairs])
        self.dist = np.hypot(self.dx, self.dy)
        if np.any(self.dist == 0):
            raise ValueError("unrepresentable floating pair distance")
        self.eps = math.log1p(float(guarantee.epsilon))
        self.r_cap = math.log1p(float(guarantee.energy_factor-1))
        self.a_cap = float(guarantee.x_cap)
        self.b_cap = float(guarantee.y_cap)
        if min(self.r_cap, self.a_cap, self.b_cap) <= 0:
            raise ValueError("positive caps required by logarithmic optimizer")
        self.upper = np.log(np.array([self.r_cap]*self.n+[self.a_cap]*self.m+[self.b_cap]*self.m))
        self.lower = self.log_scales - MAX_BITS*math.log(2)
        self.rows = np.arange(len(pairs))
        # Numerical screening only. All rows are evaluated on the final result.
        self.kept = self.rows[self.values(self.upper, self.rows)[:len(pairs)] > -1e-10]

    def parts(self, z, rows):
        r, a, b = np.split(np.exp(z), [self.n, self.n+self.m])
        m = self.path[rows]
        x, y = self.dx[rows]+m@a, self.dy[rows]+m@b
        h = np.hypot(x, y)
        pair = r[self.i[rows]]+r[self.j[rows]]+2*(np.log(h)-np.log(self.dist[rows]))-self.eps
        return r, a, b, x, y, h, pair

    def values(self, z, rows=None):
        rows = self.rows if rows is None else rows
        _, a, b, _, _, _, pair = self.parts(z, rows)
        return np.r_[pair, np.log(self.path_abs @ a)-math.log(self.a_cap),
                     np.log(self.path_abs @ b)-math.log(self.b_cap)]

    def jacobian(self, z, rows=None):
        rows = self.rows if rows is None else rows
        r, a, b, x, y, h, _ = self.parts(z, rows)
        n, m, p = self.n, self.m, len(rows)
        out = np.zeros((p+2*m, n+2*m))
        rr = np.arange(p)
        out[rr, self.i[rows]] = r[self.i[rows]]
        out[rr, self.j[rows]] = r[self.j[rows]]
        path = self.path[rows]
        out[:p, n:n+m] = (2*(x/h)/h)[:,None] * path * a
        out[:p, n+m:] = (2*(y/h)/h)[:,None] * path * b
        out[p:p+m, n:n+m] = self.path_abs*a/(self.path_abs@a)[:,None]
        out[p+m:, n+m:] = self.path_abs*b/(self.path_abs@b)[:,None]
        return out

    def ceil(self, z):
        return np.clip(np.ceil((self.log_scales-z)/math.log(2)), 0, MAX_BITS).astype(int)

    def solve(self, method, seconds=.5):
        start = time.process_time()
        n, m, p = self.n, self.m, len(self.rows)
        def answer(widths, status, model=None, residual=None):
            return Solution(None if widths is None else tuple(map(int,widths)), status,
                            time.process_time()-start, model, residual, p, p-len(self.kept))

        if np.any(self.lower > self.upper) or self.values(self.lower).max(initial=-math.inf) > 0:
            return answer(None, "width-box infeasible")
        if method == "greedy":
            widths = self.ceil(self.upper)
            for _ in range(256):
                z = self.log_scales - widths*math.log(2)
                f = self.values(z)
                if f.max(initial=-math.inf) <= 0:
                    return answer(widths, "greedy feasible", float(widths.sum()), float(f.max(initial=0.)))
                # Add one bit on the greatest local sensitivity of the worst row.
                slope = self.jacobian(z)[int(f.argmax())]
                k = int(np.argmax(np.where(widths < MAX_BITS, slope, -1)))
                if slope[k] <= 0 or widths[k] == MAX_BITS or time.process_time()-start > seconds:
                    break
                widths[k] += 1
            return answer(None, "greedy budget")
        low, high = 0., 1.
        for _ in range(30):
            mid = (low+high)/2
            z = self.lower+mid*(self.upper-self.lower)
            if self.values(z).max(initial=-math.inf) < 0:
                low = mid
            else:
                high = mid
        initial = self.lower+low*(self.upper-self.lower)

        class Budget(Exception):
            pass

        def callback(_):
            if time.process_time()-start > seconds:
                raise Budget

        try:
            result = minimize(lambda v: -float(v.sum()), initial, jac=lambda v: -np.ones_like(v),
                              method="SLSQP", bounds=Bounds(self.lower,self.upper),
                              constraints={"type":"ineq","fun":lambda v:-self.values(v,self.kept),
                                           "jac":lambda v:-self.jacobian(v,self.kept)},
                              callback=callback, options={"maxiter":100,"ftol":2e-10})
        except Budget:
            return answer(None, "convex CPU budget")
        if not result.success or not np.all(np.isfinite(result.x)):
            return answer(None, f"convex SLSQP {result.status}")
        z = np.maximum(self.lower, np.minimum(self.upper, result.x)-1e-7)
        residual = self.values(z).max(initial=-math.inf)
        if residual > 0:
            return answer(None, "convex full residual rejected", residual=float(residual))
        return answer(self.ceil(z), f"convex SLSQP {result.status}",
                      float(((self.log_scales-z)/math.log(2)).sum()), float(residual))
