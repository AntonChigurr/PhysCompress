"""Independent exact checks on canonical and actually decoded binary64 events."""
from dataclasses import dataclass
from fractions import Fraction
import math
import time

Particle = tuple[float, float, float]
Event = tuple[Particle, ...]


def canonical_event(rows) -> Event:
    if not isinstance(rows, (list, tuple)):
        raise ValueError("event must be an array")
    result = []
    for row in rows:
        if not isinstance(row, (list, tuple)) or len(row) != 3:
            raise ValueError("particle must contain q, x, y")
        if any(type(value) not in (float, int) for value in row):
            raise ValueError("particle coordinates must be numbers")
        try:
            q, x, y = map(float, row)
        except OverflowError as exc:
            raise ValueError("binary64 coordinate overflow") from exc
        if not all(map(math.isfinite, (q, x, y))) or q <= 0:
            raise ValueError("coordinates must be finite and q strictly positive")
        result.append((q, x, y))
    return tuple(result)


@dataclass(frozen=True)
class Guarantees:
    epsilon: Fraction = Fraction(1, 100)
    energy_factor: Fraction = Fraction(101, 100)
    x_cap: Fraction = Fraction(1, 1000)
    y_cap: Fraction = Fraction(1, 1000)

    def __post_init__(self):
        if not all(isinstance(value, Fraction) for value in
                   (self.epsilon, self.energy_factor, self.x_cap, self.y_cap)):
            raise TypeError("guarantees require exact Fractions")
        if not (0 <= self.epsilon < 1 and self.energy_factor >= 1 and
                self.x_cap >= 0 and self.y_cap >= 0):
            raise ValueError("invalid guarantee")


@dataclass(frozen=True)
class Verdict:
    pairs: int
    pair_violations: int
    coordinate_violations: int
    maximum_relative_error: Fraction
    zero_pair_violations: int

    @property
    def accepted(self):
        return not (self.pair_violations or self.coordinate_violations)


def pair_mass(p, q):
    return p[0] * q[0] * ((p[1] - q[1]) ** 2 + (p[2] - q[2]) ** 2)


def verify_event(original, decoded, guarantee: Guarantees) -> Verdict:
    original = canonical_event(original)
    decoded = canonical_event(decoded)
    if len(original) != len(decoded):
        raise ValueError("particle count or positional identity mismatch")
    size = len(original)
    pair_count = size * (size - 1) // 2
    before = [tuple(map(Fraction.from_float, p)) for p in original]
    identical = original == decoded
    after = before if identical else [tuple(map(Fraction.from_float, p)) for p in decoded]
    energy = guarantee.energy_factor
    coordinates = sum(
        not (q <= q_new * energy and q_new <= q * energy and
             abs(x_new - x) <= guarantee.x_cap and abs(y_new - y) <= guarantee.y_cap)
        for (q, x, y), (q_new, x_new, y_new) in zip(before, after, strict=True)
    )
    pairs = zeros = 0
    maximum = Fraction(0)
    for i, p in enumerate(before):
        for j in range(i):
            reference = pair_mass(p, before[j])
            restored_mass = reference if identical else pair_mass(after[i], after[j])
            error = abs(restored_mass - reference)
            if reference:
                maximum = max(maximum, error / reference)
            elif error:
                zeros += 1
            pairs += error > guarantee.epsilon * reference
    return Verdict(pair_count, pairs, coordinates, maximum, zeros)


def verify_dataset(original, decoded, guarantee, event_seconds=None):
    if len(original) != len(decoded):
        raise ValueError("event count or positional identity mismatch")
    out = []
    for a, b in zip(original, decoded, strict=True):
        start = time.perf_counter() if event_seconds is not None else 0
        out.append(verify_event(a, b, guarantee))
        if event_seconds is not None:
            event_seconds.append(time.perf_counter() - start)
    return out
