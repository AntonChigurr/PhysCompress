"""Shared selected-object observables from the frozen pilot."""
import math
from collections import defaultdict
from itertools import combinations
from .conversion import source,cart,cross

def delta(a,b):
    return math.remainder(a-b,math.tau)


def dr(a,b):
    return math.hypot(a[1]-b[1],delta(a[2],b[2]))


def momentum(row):
    try:
        return source(row)
    except (ValueError,ArithmeticError):
        return None


def observables(rows,counts):
    p=[momentum(r) for r in rows]
    values=defaultdict(list)
    for row,v in zip(rows,p):
        values["pt"].append(row[0]/1000)
        values["eta"].append(row[1])
        values["phi"].append(row[2])
        if v is not None:
            values["energy"].append(float(cart(v)[0]))
            values["mass"].append(row[3]/1000)
    if rows:
        values['vector_pt'].append(math.hypot(*(math.fsum(r[0]*fn(r[2]) for r in rows)/1000
                                               for fn in (math.cos,math.sin))))
    def mass(ids):
        return math.sqrt(float(sum(p[i][3] for i in ids)+sum(cross(p[i],p[j]) for i,j in combinations(ids,2))))
    for i,j in combinations(range(len(rows)),2):
        values['deltaR'].append(dr(rows[i],rows[j]))
        if p[i] is not None and p[j] is not None:
            values["pair"].append(mass([i,j]))
    if rows and None not in p:
        values['collection'].append(mass(range(len(p))))
    el,mu,ph,jets=counts
    for key,start,n,k in [('diphoton',el+mu,ph,2),('dilepton',0,el+mu,2),
                          ('fourlepton',0,el+mu,4),('dijet',el+mu+ph,jets,2)]:
        if n>=k:
            ids=range(start,start+k)
            if all(p[i] is not None for i in ids):
                values[key].append(mass(ids))
    passed=dict(pt25=any(v>=25 for v in values['pt']),eta25=any(abs(v)>=2.5 for v in values['eta']),
                close04=any(v<.4 for v in values['deltaR']))
    passed['mass90']=True if any(v>=90 for v in values['pair']) else (
        False if len(values['pair'])==len(rows)*(len(rows)-1)//2 else None)
    return values,passed
