"""Canonical binary64 validation and independent rational physical checks."""
from dataclasses import dataclass, asdict
from fractions import Fraction as F
from itertools import combinations
import math
import struct

from .verify import Guarantees


def canonical(rows):
    if not isinstance(rows, (list, tuple)):
        raise ValueError("expected event array")
    result = []
    for row in rows:
        if (not isinstance(row, (list, tuple)) or len(row) != 4 or
                any(type(x) not in (int, float) for x in row)):
            raise ValueError("expected four binary64 values per particle")
        try:
            p = tuple(map(float, row))
        except OverflowError as exc:
            raise ValueError("binary64 overflow") from exc
        if (not all(map(math.isfinite, p)) or p[0] <= 0 or math.copysign(1, p[3]) < 0
                or any(a != b for a, b in zip(row, p))):
            raise ValueError("require finite binary64, q>0 and nonnegative mu including +0 only")
        result.append(p)
    return tuple(result)


def cross(a, b):
    q, x, y, m = map(F, a)
    r, u, v, n = map(F, b)
    return q*r*((x-u)**2+(y-v)**2) + m*r/q + n*q/r


def cartesian(p):
    q, x, y, m = map(F, p)
    return q*(1+x*x+y*y)/2+m/(2*q), q*x, q*y, q*(1-x*x-y*y)/2-m/(2*q)


def direct(event):
    e, x, y, z = (sum(c, F()) for c in zip(*map(cartesian, event))) if event else (F(),)*4
    return e*e-x*x-y*y-z*z


def expansion(event):
    return sum((F(p[3]) for p in event), F()) + sum(cross(a, b) for a, b in combinations(event, 2))


def subsets(before, after, epsilon):
    if len(before) != len(after) or len(before) > 12:
        raise ValueError("subset audit requires equal counts and n<=12")
    for k in range(len(before)+1):
        for indices in combinations(range(len(before)), k):
            a, b = (tuple(event[i] for i in indices) for event in (before, after))
            m, n = direct(a), direct(b)
            if m != expansion(a) or n != expansion(b):
                raise ArithmeticError("Cartesian and pair expansion disagree")
            if not abs(n-m) <= epsilon*(m-sum(F(p[3]) for p in a)) <= epsilon*m:
                return False
    return True


@dataclass
class Verdict:
    events: int = 0
    particles: int = 0
    pairs: int = 0
    coordinate_violations: int = 0
    mass_violations: int = 0
    pair_violations: int = 0
    zero_violations: int = 0
    escape_violations: int = 0
    max_relative: F = F()
    max_absolute: F = F()
    max_q_factor: F = F(1)
    max_x: F = F()
    max_y: F = F()

    @property
    def accepted(self):
        return not any(v for k, v in vars(self).items() if k.endswith("_violations"))

    def report(self, g):
        return dict(asdict(self), accepted=self.accepted, profile=asdict(g),
                    all_subsets_certified=self.accepted,
                    theorem="MassiveTree.subset_bound (diagonal cancellation and cross sum)")


def verify(original, decoded, g=Guarantees(), escapes=None, offenders=None):
    """Identities are event and particle ordinals. Escapes are (ordinal,axis) pairs."""
    if len(original) != len(decoded):
        raise ValueError("event count mismatch")
    out = Verdict(events=len(original))
    if escapes is None:
        escapes = [()] * len(original)
    for source, target, exact in zip(original, decoded, escapes, strict=True):
        a, b = canonical(source), canonical(target)
        if len(a) != len(b):
            raise ValueError("particle count or event boundary mismatch")
        out.particles += len(a)
        if exact is None:
            out.escape_violations += sum(struct.pack("<ddd", *u[:3]) != struct.pack("<ddd", *v[:3])
                                         for u, v in zip(a, b))
            exact = ()
        for i, axis in exact:
            out.escape_violations += struct.pack("<d", a[i][axis]) != struct.pack("<d", b[i][axis])
        p, t = ([tuple(map(F, row)) for row in event] for event in (a, b))
        for i, (u, v) in enumerate(zip(p, t)):
            out.mass_violations += u[3] != v[3]
            ratio = max(u[0]/v[0], v[0]/u[0])
            dx, dy = abs(u[1]-v[1]), abs(u[2]-v[2])
            out.max_q_factor = max(out.max_q_factor, ratio)
            out.max_x, out.max_y = max(out.max_x, dx), max(out.max_y, dy)
            for axis, fails in enumerate((ratio > g.energy_factor, dx > g.x_cap, dy > g.y_cap)):
                if fails:
                    out.coordinate_violations += 1
                    if offenders is not None:
                        offenders.add((i, axis))
            for j in range(i):
                ref = cross(u, p[j])
                err = abs(cross(v, t[j])-ref)
                out.pairs += 1
                out.max_absolute = max(out.max_absolute, err)
                if ref:
                    out.max_relative = max(out.max_relative, err/ref)
                elif err:
                    out.zero_violations += 1
                if err > g.epsilon*ref:
                    out.pair_violations += 1
                    if offenders is not None:
                        offenders.update((k, axis) for k in (i, j) for axis in range(3))
    return out
