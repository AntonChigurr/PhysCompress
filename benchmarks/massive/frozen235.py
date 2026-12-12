"""Frozen E2.3.5 draws. No sampling on import."""
import random
from pathlib import Path
import hashlib
import json

ROOT=Path("results/e2_3_5")
MAN=ROOT/"manifests"
PLAN={"ordinary":(88251,320,2400),"mixed":(88252,288,2160),
      "high_multiplicity":(88253,24,1792),"near_sensitivity":(88254,16,512)}
STREAMS=(*PLAN,"augmented")
METHODS=("v4_scalar","v4_geometric","px5_scalar","px5_fast")
DENOMS=(100,10000,1000,200,20)
OPTIONS=dict(strategy="discrete",pred=0,shared=False,layout=2,size=64,portfolio=False)
PXHASH="b135157609bb0de71040c572a592e1c917690c8f35aece3cbe971f5e77696be9"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def digest(path):
    return sha(Path(path).read_bytes().replace(b"\r\n",b"\n"))


def write(path,data):
    path.write_bytes((json.dumps(data,sort_keys=True,indent=2)+"\n").encode())


def audit():
    frozen=json.loads((MAN/"sources.json").read_bytes())
    actual={path:digest(path) for path in frozen}
    if actual!=frozen or actual["python/physcompress/experimental.py"]!=PXHASH:
        raise RuntimeError("source mismatch")
    return actual


def draws(name):
    if name=="augmented":
        yield from draws("high_multiplicity")
        yield from draws("near_sensitivity")
        return
    u=random.Random(PLAN[name][0]).uniform
    if name=="near_sensitivity":
        for radius in (1e-6,1e-5):
            for mass in (0.,1e-18,.019,10000.):
                for rep in range(2):
                    x,y=u(-.75,.75),u(-.75,.75)
                    e=tuple((2.**u(-2,8),x+u(-radius,radius),y+u(-radius,radius),mass)
                            for _ in range(32))
                    yield dict(source=name,category="near",composition="massless" if not mass else "massive",
                               radius=radius,mass=mass,rep=rep),e
        return
    high=name=="high_multiplicity"
    classes={"ordinary":["massive"],"mixed":["massless","massive","mixed"],
             "high_multiplicity":["mixed"]}[name]
    for n in ((32,64,128) if high else (2,4,8,16)):
        for cls in classes:
            for rep in range({"ordinary":80,"mixed":24,"high_multiplicity":8}[name]):
                centers=[(u(-.75,.75),u(-.75,.75)) for _ in range(2 if high else 1)] if rep%2 else []
                event=[]
                for i in range(n):
                    q=2.**u(-2,8)
                    if centers:
                        a,b=centers[i%len(centers)]
                        x,y=a+u(-.18,.18),b+u(-.18,.18)
                    else:
                        x,y=u(-1.2,1.2),u(-1.2,1.2)
                    if cls=="massless" or (cls=="mixed" and i%(3 if high else 2)==0):
                        mu=0.
                    else:
                        mu=2.**u(-15,3) if rep//2%2 else .019
                    event.append((q,x,y,mu))
                yield dict(source=name,category="local" if centers else "broad",composition=cls,
                           radius="",mass="varying" if rep//2%2 else "constant",rep=rep),tuple(event)


def inputs(name):
    labels,events=zip(*draws(name))
    count=(len(events),sum(map(len,events)))
    if count!=((40,2304) if name=="augmented" else PLAN[name][1:]):
        raise ArithmeticError(count)
    data=json.dumps(events,separators=(",",":"),allow_nan=False).encode()
    return labels,events,data
