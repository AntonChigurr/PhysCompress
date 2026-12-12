"""Development only. All numbers are illustrative, in GeV and GeV squared."""
import random

SEED = 48231
PLAN = (("empty",0), ("singleton",1), ("massless",16), ("repeated",32),
        ("variable",8), ("mixed",64), ("shared",16), ("near",32),
        ("clustered",16), ("wide",8), ("high",4), ("outside",2),
        ("outside",16), ("near",128))


def generate():
    rng = random.Random(SEED)
    events = []
    for category, n in PLAN:
        rows = []
        for i in range(n):
            q = 2.**rng.uniform(-1,7)
            x,y = rng.uniform(-1,1), rng.uniform(-1,1)
            mu = [0., .011, .019, .011][i%4]
            if category == "massless":
                mu = 0.
            elif category == "repeated":
                mu = .019
            elif category == "variable":
                mu = 2.**rng.uniform(-18,4)
            elif category == "shared":
                x,y = (i%3)/4,0.
                mu = [0.,.011,3.,.019,1.][i%5]
            elif category == "near":
                x,y = .75+x*1e-6, -.5+y*1e-6
                mu = 1e-18*(1+i%3)
            elif category == "clustered":
                x,y = .3*(i%2)+x*.003, y*.003
            elif category == "wide":
                q,mu = 2.**rng.uniform(-300,300),2.**rng.uniform(-400,400)
            elif category == "high":
                mu = rng.uniform(40,200)**2
            elif category == "outside" and i == 0:
                q,x,y = 1e-80,1e80,-9.
            rows.append((q,x,y,mu))
        events.append(tuple(rows))
    return tuple(events)
