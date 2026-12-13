"""Diagnostics on the bound signed source and actual binary64 exports."""
from collections import defaultdict,Counter
from itertools import combinations
import math
from .mixed_audit import vector,cross,original
from .mxb import flat
from .observables import dr,delta

def values(rows,counts):
    series=defaultdict(list)
    undefined=Counter()
    p=[vector(r) for r in rows]
    for row,x in zip(rows,p):
        for key,v in zip(('pt','eta','phi','mass','energy'),(row[0]/1000,row[1],row[2],row[3]/1000,float(x[0]))):
            series[key].append(v)
    def mass(key,ids):
        sq=sum(p[i][4] for i in ids)+sum(cross(p[i],p[j]) for i,j in combinations(ids,2))
        series[key+'_M2'].append(float(sq))
        if sq>=0:
            series[key].append(math.sqrt(float(sq)))
        else:
            series[key].append(None)
            undefined[key]+=1
    for i,j in combinations(range(len(p)),2):
        series['deltaR'].append(dr(rows[i],rows[j]))
        mass('pair',[i,j])
    if p:
        mass('collection',range(len(p)))
    a,b,c,d=counts
    for key,start,n,k in [('diphoton',a+b,c,2),('dilepton',0,a+b,2),('fourlepton',0,a+b,4),('dijet',a+b+c,d,2)]:
        if n>=k:
            mass(key,range(start,start+k))
    passing=dict(pt25=any(v>=25 for v in series['pt']),eta25=any(abs(v)>=2.5 for v in series['eta']),
                 close04=any(v<.4 for v in series['deltaR']))
    passing['mass90']=True if any(v is not None and v>=90 for v in series['pair']) else (
        None if None in series['pair'] else False)
    return series,passing,undefined

class Diagnostics:
    def __init__(self):
        self.series=defaultdict(list)
        self.errors=defaultdict(list)
        self.migration=defaultdict(Counter)
        self.undefined=Counter()
    def visit(self,e,f,kind):
        if kind=='undefined':
            self.undefined['events']+=1
            return
        before,p,u=values([original(k,r) for k,r in flat(e)],e.counts)
        after,q,v=values([(*r,105.6583715) if len(r)==3 else r for r in f.rows],e.counts)
        self.undefined.update(u)
        for k,items in before.items():
            for x,y in zip(items,after[k],strict=True):
                if x is not None and y is not None:
                    err=abs(delta(x,y) if k=='phi' else x-y)
                    self.errors[k].append(err)
                    self.series[k].append((x,y))
                elif x!=y:
                    self.undefined[k+'_changed']+=1
        for k,x in p.items():
            y=q[k]
            self.migration[k]['undefined' if None in (x,y) else 'both' if x and y else
                              'out' if x else 'into' if y else 'neither']+=1
