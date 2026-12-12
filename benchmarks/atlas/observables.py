"""Descriptive measurements from the selected ROOT rows and decoded files."""
from collections import defaultdict
from itertools import combinations
from statistics import median
import math
import numpy as np
from pilot import *
from physcompress.atlas.conversion import source,cart,cross
from physcompress.atlas.container import decode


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


def shape(e):
    rows=[tuple(map(float,r)) for a in e.groups for r in a]
    p=[momentum(r) for r in rows]
    angles=[dr(a,b) for a,b in combinations(rows,2)]
    d=min(angles,default=None)
    info=dict(entry=e.entry,n=len(rows),min_dr=d,median_dr=median(angles) if angles else None,
              separation='singleton' if d is None else 'close' if d<.01 else 'ordinary')
    if None not in p:
        energies=[float(cart(v)[0]) for v in p]
        masses=[row[3] for row in rows if row[3]>0]
        slopes=[]
        ratios=[]
        for (q,x,y,m),(r,u,v,n) in combinations(p,2):
            dist2=(x-u)**2+(y-v)**2
            slopes.append(math.sqrt(float(dist2)))
            abc=q*r*dist2,m*r/q,n*q/r
            total=sum(abc)
            if total>0:
                ratios.append([float(z/total) for z in abc])
        if ratios:
            info.update(zip(('alpha','beta','gamma'),np.mean(ratios,axis=0)))
        info.update(min_slope=min(slopes,default=None),median_slope=median(slopes) if slopes else None,
                    energy_range=max(energies)/min(energies) if energies else None,
                    mass_range=max(masses)/min(masses) if masses else None)
    return info


def geometry(events,logs):
    profiles=[]
    grouped=defaultdict(list)
    for name in ('combined',*NAMES):
        scope=projection(events,name)
        for e in scope:
            rec=shape(e)
            for den in TOLS if name=='combined' else (100,):
                a,b=(logs[name,den,m,e.entry] for m in ('px_scalar','px_fast'))
                row=dict(**rec,scope=name,denom=den,scalar=a['bytes'],fast=b['bytes'],mode=b['mode'],
                         eligible=int(b['status']!='source_fallback'),saved=a['bytes']-b['bytes'])
                profiles.append(row)
                for key,label in [('multiplicity',row['n']),('separation',row['separation']),('all','all')]:
                    grouped[name,den,key,label].append(row)
    save(R/'geometry.csv',profiles)
    strata=[]
    for (name,den,key,label),rr in grouped.items():
        strata.append(dict(scope=name,denom=den,group=key,label=label,events=len(rr),
                     eligible=sum(r['eligible'] for r in rr),wins=sum(r['saved']>0 for r in rr),
                     ties=sum(r['saved']==0 for r in rr),losses=sum(r['saved']<0 for r in rr),
                     scalar=sum(r['scalar'] for r in rr),fast=sum(r['fast'] for r in rr),
                     saved=sum(r['saved'] for r in rr),modes=json.dumps(Counter(r['mode'] for r in rr))))
    save(R/'strata.csv',strata)


def analyze():
    events,token,_=load()
    logs={}
    with (R/'audit.jsonl').open() as f:
        for line in f:
            row=json.loads(line)
            logs[row['scope'],row['denom'],row['method'],row['entry']]=row
    geometry(events,logs)
    original=[observables([tuple(map(float,r)) for a in e.groups for r in a],e.counts) for e in events]
    errors=[]
    selections=[]
    hist=[]
    for den in TOLS:
        for method in METHODS[3:] if den==100 else METHODS[4:]:
            key=f'combined_{den}_{method}'
            data=TMP/(key+'.safe')
            if not data.exists():
                data=TMP/(key+'.bin')
            label,digest,output,_=decode(data.read_bytes())
            check(digest==token and method==label,key)
            series=defaultdict(list)
            changes=defaultdict(Counter)
            for e,(before,flags),(_,q,_,_) in zip(events,original,output,strict=True):
                converted=q is not None
                after,test=observables([export(p) for p in q],e.counts) if converted else (before,flags)
                for k,a in flags.items():
                    b=test[k]
                    field=('undefined' if a is None or b is None else
                           'both' if a and b else 'neither' if not a and not b else 'into' if b else 'out')
                    changes[k][field]+=1
                for obs in before:
                    for x,y in zip(before[obs],after[obs],strict=True):
                        series[obs].append((x,y,converted))
            for name,values in changes.items():
                selections.append(dict(denom=den,method=method,selection=name,
                    **{k:values[k] for k in ('both','neither','into','out','undefined')}))
            for obs in ('pt','eta','phi','energy','mass','vector_pt','pair','deltaR','collection',
                        'diphoton','dilepton','fourlepton','dijet'):
                base=dict(denom=den,method=method,observable=obs)
                if not series[obs]:
                    errors.append(dict(**base,count=0))
                    continue
                x,y,converted=np.array(series[obs]).T
                diff=np.array([delta(b,a) for a,b in zip(x,y)]) if obs=='phi' else y-x
                err=np.abs(diff)
                width=.1 if obs in ('eta','phi','deltaR','mass') else 5.
                a,b=[np.floor(v/width).astype(int) for v in (x,y)]
                ca,cb=Counter(a),Counter(b)
                tv=sum(abs(ca[k]-cb[k]) for k in ca.keys()|cb.keys())/(2*len(x))
                errors.append(dict(**base,count=len(x),converted=int(sum(converted)),mae=err.mean(),
                        maximum=max(err),bias=diff.mean(),p95=np.percentile(err,95),p99=np.percentile(err,99),
                        median_relative=np.median(err[x!=0]/abs(x[x!=0])) if np.any(x!=0) else '',
                        migrations=sum(a!=b),tv=tv))
                if obs in ('pair','diphoton','dijet','dilepton','fourlepton','collection'):
                    for k in sorted(ca.keys()|cb.keys()):
                        hist.append(dict(**base,lower=k*width,original=ca[k],restored=cb[k]))
    save(R/'errors.csv',errors)
    save(R/'selections.csv',selections)
    save(R/'hist.csv',hist)


if __name__=='__main__':
    analyze()
