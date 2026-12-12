"""Independent exhaustive reference over integer widths 12 through 16."""
from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations, product
import csv
import json
from pathlib import Path
import sys

from run import csv_write
from generate import generate
from physcompress.codec import Domains
from physcompress.discrete import bounded_allocate, joint_round
from physcompress.optimize import greedy_allocate
from physcompress.verify import Guarantees

EVENTS = [("axis", (1., 0.)), ("diagonal", (.75, .5)), ("closer", (.3, .12))]


@lru_cache(maxsize=None)
def independent_exp_interval(x):
    # Sum 21 terms explicitly. For x <= 1 the uncomputed terms decrease by at
    # least a factor 1/22. Bound the entire tail by twice the first omitted term.
    if not 0 <= x <= 1:
        raise ValueError("reference series requires 0 <= x <= 1")
    term = total = F(1)
    for n in range(1, 21):
        term = term*x/n
        total += term
    return total, total + 2*term*x/21


def exact_at_most(x, rhs):
    lo, hi = independent_exp_interval(x)
    if hi <= rhs:
        return True
    if lo > rhs:
        return False
    raise ArithmeticError("reference comparison not separated by interval")


def feasible(event, widths, guarantee, domains):
    r, a, b, s, c, d = [F(domains.scales[k % 3]) / 2**w for k, w in enumerate(widths)]
    if max(a, c) > guarantee.x_cap or max(b, d) > guarantee.y_cap or not exact_at_most(
            max(r, s), guarantee.energy_factor):
        return False
    x, y = (abs(F(event[0][k])-F(event[1][k])) for k in (1, 2))
    return exact_at_most(r+s, (1+guarantee.epsilon)*(x*x+y*y)/((x+a+c)**2+(y+b+d)**2))


def enumerate_reference(event, guarantee, domains, low=12, high=16):
    best = None
    count = 0
    for widths in product(range(low, high+1), repeat=6):
        if feasible(event, widths, guarantee, domains):
            count += 1
            best = sum(widths) if best is None else min(best, sum(widths))
    return best, count


def certify_width_fallbacks(destination):
    config = json.loads(Path("configs/e1.json").read_text(encoding="utf-8"))
    examples = generate(config, "development")
    with Path("results/e1/events.csv").open(encoding="utf-8", newline="") as file:
        failures = [r for r in csv.DictReader(file) if r["method"] == "phys" and
                    r["fallback"] == "True" and "width limit" in r["reason"]]
    out = []
    for row in failures:
        event = examples[int(row["event"])].event
        g = Guarantees(F(row["tolerance"]))
        witness = next(((i,j) for i,j in combinations(range(len(event)), 2)
                        if not feasible((event[i], event[j]), (32,)*6, g, Domains())), None)
        if witness is None:
            raise RuntimeError("legacy width fallback has no independently certified pair obstruction")
        out.append(dict(tolerance=row["tolerance"], event=row["event"], i=witness[0], j=witness[1],
                        width=32, exact_box_infeasible=True))
    csv_write(destination.with_name("width_limit_certificates.csv"), out)


def main():
    destination = Path(sys.argv[1] if len(sys.argv) > 1 else "results/e1a/reference.csv")
    destination.parent.mkdir(parents=True, exist_ok=True)
    g, domains = Guarantees(F(1, 100)), Domains()
    rows = []
    for name, xy in EVENTS:
        event = ((1., 0., 0.), (2., *xy))
        best, count = enumerate_reference(event, g, domains)
        bounded = bounded_allocate(event, g, domains)
        joint = joint_round(event, bounded, g, domains)
        greedy = greedy_allocate(event, g, domains)
        for candidate in (bounded.widths, greedy.widths, joint.widths):
            if candidate is not None and not feasible(event, candidate, g, domains):
                raise RuntimeError("candidate violates reference robust test")
        rows.append(dict(case=name, width_min=12, width_max=16, evaluated=5**6, feasible_allocations=count,
            estimated_relaxation_bits=bounded.model_bits,
            numerical_relaxation_lower_bound=bounded.model_lower_estimate, ceiling_bits=sum(bounded.widths),
            greedy_bits=sum(greedy.widths), joint_bits=joint.incumbent, exact_reference_bits=best,
            joint_states=joint.states, joint_conflicts=joint.conflicts, joint_status=joint.status,
            ceiling_widths=json.dumps(bounded.widths), joint_widths=json.dumps(joint.widths)))
    csv_write(destination, rows)
    certify_width_fallbacks(destination)
    print(json.dumps(rows, indent=2))


if __name__ == "__main__":
    main()
