"""Frozen selected-branch comparisons. The external audit runs after encoding."""
from load import *
from physcompress.atlas.container import encode,reconcile,METHODS,v4
from physcompress.atlas.conversion import export,external
from physcompress.atlas.ingest import NAMES
from physcompress.verify_massive import Guarantees,cartesian
from fractions import Fraction as F
from dataclasses import replace
from statistics import median
import numpy as np
import time

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"e1"))
from run import rss_peak

TMP=CACHE/"outputs"
TMP.mkdir(exist_ok=True)
TOLS=(100,10000,1000,200,20)


def projection(events,name):
    if name=="combined":
        return events
    return [replace(e,groups=tuple(group if NAMES[j]==name else group[:0]
                                   for j,group in enumerate(e.groups))) for e in events]


def subsets(p):
    sums=[(F(),)*5]
    for a in p:
        v=(*cartesian(a),F(a[3]))
        sums.extend([tuple(x+y for x,y in zip(row,v)) for row in sums])
    return [(t*t-x*x-y*y-z*z,m) for t,x,y,z,m in sums]


def audit(events,points,out,g,scope,method,denom,seen):
    times=Counter()
    stats=[]
    problems=set()
    for e,p,(_,q,mask,record) in zip(events,points,out,strict=True):
        sec=record['sections']
        row=dict(scope=scope,method=method,denom=denom,entry=e.entry,mode=record['kind'],
                 bytes=sum(sec.values())-sec.get('block_header',0) if q is not None else len(e.native),
                 literals=len(mask or ()),status="source_fallback")
        if q is not None:
            t=clock()
            if len(p)<=8 and (e.entry,q) not in seen:
                for (a,m),(b,n) in zip(subsets(p),subsets(q),strict=True):
                    check(m==n and abs(a-b)<=g.epsilon*(a-m)<=g.epsilon*a,"subset")
                times['subsets']+=2**len(p)
                seen.add((e.entry,q))
            times['subset_s']+=clock()-t
            source_rows=[a for group in e.groups for a in group]
            t=clock()
            try:
                exported=[export(a) for a in q]
                times['export_s']+=clock()-t
                t=clock()
                status,metrics=external(source_rows,p,q,exported,g)
                row.update(metrics)
            except (ValueError,ArithmeticError) as ex:
                status="unresolved"
                row["cause"]=str(ex)
            times["external_s"]+=clock()-t
            row["status"]=status
            if status!="pass":
                problems.add(e.entry)
        times[row['status']]+=1
        stats.append(row)
    return problems,stats,times


def experiment():
    started=time.time()
    all_events,token,ingest_s=load()
    summary=[]
    trials=[]
    logs=(R/'audit.jsonl').open('w',encoding='utf8',newline='\n')
    for scope in ('combined',*NAMES):
        events=projection(all_events,scope)
        t=clock()
        points=[project(e)[0] for e in events]
        conversion=clock()-t
        size=sum(len(e.native) for e in events)
        n=sum(sum(e.counts) for e in events)
        for denom in TOLS if scope=='combined' else (100,):
            g=Guarantees(F(1,denom))
            seen=set()
            for method in METHODS if denom==100 else METHODS[4:]:
                if time.time()-started>14300:
                    raise TimeoutError("INCOMPLETE")
                key=f'{scope}_{denom}_{method}'
                hist=[]
                safe_hash=None
                for rep in range(4 if scope=='combined' and denom==100 else 1):
                    blob,costs,timing=encode(events,points,method,g,token)
                    digest=sha(blob)
                    path=TMP/(key+'.bin')
                    if not rep:
                        path.write_bytes(blob)
                    check(path.read_bytes()==blob,"file stability")
                    if method=="native" and not rep:
                        bare=v4.unwrap(blob)
                        (TMP/(key+'.bare')).write_bytes(bare)
                        reconcile(bare,events,token,method,points,costs.copy(),g)
                    out,stats=reconcile(blob,events,token,method,points,costs,g)
                    stats.update(timing)
                    safe=blob
                    safe_stats=stats.copy()
                    if method in METHODS[3:]:
                        bad,details,extra=audit(events,points,out,g,scope,method,denom,seen)
                        stats.update(extra)
                        if not rep:
                            for row in details:
                                logs.write(json.dumps(row)+'\n')
                            logs.flush()
                        if bad:
                            t=clock()
                            supported=[None if e.entry in bad else p for e,p in zip(events,points)]
                            safe,acc,tt=encode(events,supported,method,g,token)
                            restored,safe_stats=reconcile(safe,events,token,method,supported,acc,g)
                            check(all(b[1] is None if e.entry in bad else a[1]==b[1]
                                      for e,a,b in zip(events,out,restored,strict=True)),"safe output changed")
                            stats['reroute_s']=clock()-t
                            if not rep:
                                (TMP/(key+'.safe')).write_bytes(safe)
                    check(safe_hash in (None,sha(safe)),"unstable safe stream")
                    safe_hash=sha(safe)
                    stats.update(scope=scope,denom=denom,method=method,rep=rep,native=size,count=n,
                                 input_events=len(events),ingest_s=ingest_s,conversion_s=conversion,
                                 peak=rss_peak(),sha256=digest,safe_sha256=safe_hash,
                                 safe_size=len(safe),canonical_bytes=sum(32*len(p) for p in points if p is not None),
                                 canonical_ratio=sum(32*len(p) for p in points if p is not None)/len(blob),
                                 native_ratio=size/len(blob))
                    for k in ('inner','format','identity','auxiliary','blocks','fallback','mass','coordinates',
                              'codec_metadata','native_coords','delta'):
                        stats['safe_'+k]=safe_stats.get(k,0)
                    trials.append(stats)
                    hist.append(stats)
                row=hist[0].copy()
                del row['rep']
                for k in row:
                    if k.endswith('_s') and k!='subset_s':
                        row[k]=median(r[k] for r in hist[-3:])
                row.update(events_s=len(events)/row['encode_s'],objects_s=n/row['encode_s'],
                           input_Bps=size/row['encode_s'],output_Bps=row['wrapped']/row['encode_s'],
                           peak=max(r['peak'] for r in hist))
                summary.append(row)
                print(key,row['inner'],row['wrapped'],row['safe_size'],row.get('pass'),round(row['encode_s'],3),
                      round(time.time()-started,2),flush=True)
                save(R/'trials.csv',trials)
                save(R/'summary.csv',summary)
    logs.close()
    write(R/'elapsed.json',dict(wall_s=time.time()-started,peak=rss_peak()))


if __name__=='__main__':
    experiment()
