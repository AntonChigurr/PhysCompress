"""Frozen E2.3.3 sampling and input serialization."""
import json
import math
import random

SEEDS = dict(stress=58231, generalization=68231)
CATEGORIES = ("separated", "clustered", "near", "shared", "energy", "unequal", "outside", "high")


def corpus(name):
    u = random.Random(SEEDS[name]).uniform
    if name == "stress":
        for k, category in enumerate(CATEGORIES):
            for j in range(1, 8):
                n = 2**j
                for c, composition in enumerate(("massive", "mixed")):
                    phase = u(0, math.tau)
                    rows = []
                    for i in range(n):
                        q = 2.**u(-1, 7)
                        x, y = u(-1, 1), u(-1, 1)
                        vary = (k+j+c) % 2
                        mu = 2.**u(-18, 4) if vary else .019
                        if category == "separated":
                            angle = phase + math.tau*i/n
                            x, y = math.cos(angle), math.sin(angle)
                        elif category == "clustered":
                            x, y = .3*(i%2)+.003*x, .003*y
                        elif category == "near":
                            x, y = .75+1e-6*x, -.5+1e-6*y
                            mu = 1e-18*(u(1, 3) if vary else 1)
                        elif category == "shared":
                            x, y = (i//4 % 3)/4, 0.
                        elif category == "energy":
                            q = 2.**u(-300, 300)
                        elif category == "unequal":
                            mu = 2.**u(-400, 400)
                        elif category == "outside" and not i:
                            q, x, y = 1e-80, 1e80, -9.
                        elif category == "high":
                            mu = u(40, 200)**2 if vary else 10000.
                        rows.append((q, x, y, 0. if c and i%2 else mu))
                    yield category, composition, tuple(rows)
    else:
        for n in (2, 4, 8, 16):
            for composition in ("massless", "massive", "mixed"):
                for j in range(6):
                    a, b = u(-.7, .7), u(-.7, .7)
                    rows = []
                    for i in range(n):
                        q = 2.**u(-1, 7)
                        x, y = u(-1, 1), u(-1, 1)
                        if j%2:
                            x, y = a+.2*x, b+.2*y
                        mu = 2.**u(-12, 2) if j >= 3 else .019
                        if composition == "massless" or (composition == "mixed" and i%2):
                            mu = 0.
                        rows.append((q, x, y, mu))
                    yield ("local" if j%2 else "broad"), composition, tuple(rows)


def canonical(rows):
    return json.dumps([r[2] for r in rows], separators=(",", ":"), allow_nan=False).encode()
