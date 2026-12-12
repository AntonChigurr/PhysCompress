"""Availability experiment, separate from standalone encoding."""
from dev234 import *
from physcompress import experimental as x


if __name__=='__main__':
    rows=[]
    for name in (*SEEDS,'excluded'):
        events=dataset(name)
        for tol in TOLS if name=='ordinary' else TOLS[:1]:
            g=Guarantees(Fraction(tol))
            p=float(g.epsilon*100)
            a,b=[(TMP/f'{name}_{p}_{m}.bin').read_bytes() for m in ('scalar-hybrid','refined')]
            t=clock()
            blob=x.guarded(events,g,a,b)
            elapsed=clock()-t
            x.checked(blob,events,g)
            rows.append(dict(corpus=name,percent=p,scalar=len(a),refined=len(b),chosen=len(blob),
                             seconds=elapsed,sha256=sha(blob)))
    save(OUT/'guard.csv',rows)
