"""Preregistered metadata ordering and paired analysis. No I/O."""
from collections import defaultdict
from fractions import Fraction
from random import Random
from physcompress.atlas.windows42 import canonical,sha,validate,METHODS,check

SEED='PhysCompress/E2.4.2-A/137c72cad9394bc01012849066c3929c99a2f548'
def rank(*keys):
    return sha(canonical([SEED,*keys]))

def schedule(files,quotas):
    # Inputs must already have undergone review and dependence closure.
    clusters=defaultdict(list)
    owners={}
    for f in files:
        if f['status']!='approved':
            continue
        s,c=f['stratum'],f['cluster']
        check(f['runs'] and f['entries']>0 and f['stream']=='Main','Metadata')
        for key in [('file',f['sha']),('cluster',c),*(('run',x) for x in f['runs'])]:
            check(owners.setdefault(key,(s,c))==(s,c),'Split dependence')
        clusters[s,c].append(f)
    out=[]
    for s,n in sorted(quotas.items()):
        taken=0
        for _,c in sorted((rank('cluster',s,c),c) for y,c in clusters if y==s):
            windows=[]
            for f in sorted(clusters[s,c],key=lambda x:rank('file',x['sha'])):
                starts=range(0,f['entries']-999,1000)
                for a in sorted(starts,key=lambda a:rank('start',f['sha'],a)):
                    w={k:f[k] for k in ('sha','file','record','policy','stratum','cluster')}
                    windows.append(dict(w,start=a,count=1000))
                    if len(windows)==25:
                        break
                if len(windows)==25:
                    break
            if len(windows)==25:
                out.extend(windows)
                taken+=1
                if taken==n:
                    break
        check(taken==n,'Insufficient independent clusters')
    validate(out)
    return out

def analyse(rows,plan):
    validate(plan)
    check([r['window'] for r in rows]==plan,'Missing, repeated or reordered window')
    strata=defaultdict(dict)
    owner={}
    for r in rows:
        w=r['window']
        c,s=w['cluster'],w['stratum']
        for key,value in [(('cluster',c),s),(('file',w['sha']),(s,c))]:
            check(owner.setdefault(key,value)==value,'Split dependence')
        b=r['sizes']
        check(not r.get('failure') and set(b)==set(METHODS) and
              all(type(x)==int and x>0 for x in b.values()),'Incomplete configuration')
        check(all(type(r[k])==int and 0<=r[k]<=w['count'] for k in ('old','new')),'Fallback counts')
        total=strata[s].setdefault(c,[0]*8)
        for i,x in enumerate([*(b[k] for k in METHODS),r['old'],r['new']]):
            total[i]+=x
    groups=[[g[c] for c in sorted(g)] for _,g in sorted(strata.items())]
    def metrics(items):
        t=list(map(sum,zip(*items)))
        return 1-Fraction(t[1],min(t[2:6])),1-Fraction(t[7],t[6]) if t[6] else None
    allrows=sum(groups,[])
    observed=metrics(allrows)
    result=dict(clusters=len(allrows),totals=list(map(sum,zip(*allrows))),
                observed=[float(x) if x is not None else None for x in observed],passed=False)
    if any(len(g)<2 for g in groups):
        return dict(result,status='insufficient clusters')
    rng=Random(rank('bootstrap'))
    sims=[metrics([rng.choice(g) for g in groups for _ in g]) for _ in range(10000)]
    lo=[None if None in col else sorted(col)[249] for col in zip(*sims)]
    return dict(result,lower=[float(x) if x is not None else None for x in lo],
                status='indeterminate' if None in lo else 'estimated',
                passed=None not in lo and lo[0]>Fraction(1,50) and lo[1]>Fraction(1,2))
