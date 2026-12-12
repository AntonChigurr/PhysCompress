"""Ingest only the frozen bounded prefixes, verify source identity."""
from fetch import CACHE,OUT,M,write
from physcompress.atlas.ingest import research,education,check
from physcompress.atlas.conversion import project
from pathlib import Path
from time import perf_counter as clock
import hashlib
import json
import csv
from collections import Counter
import struct
import sys

R=OUT/"research_pilot"
A=OUT/"education_smoke"
for path in (A,R,OUT/"figures"):
    path.mkdir(parents=True,exist_ok=True)


def sha(b):
    return hashlib.sha256(b).hexdigest()


def save(path,rows):
    if not rows:
        return
    with path.open('w',newline='',encoding='utf8') as f:
        w=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for row in rows for k in row)),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def source(n):
    manifest=json.loads((M/f'{n}.json').read_bytes())
    p=CACHE/manifest['local']
    with p.open('rb') as f:
        check(hashlib.file_digest(f,'sha256').hexdigest()==manifest['sha256'],"source hash")
    return p,manifest["sha256"]


def digest(e):
    return sha(struct.pack("<IIIQ4I",e.entry,e.run,e.lumi,e.number,*e.counts)+e.auxiliary+e.native)


def load():
    for path,value in json.loads((M/"production.json").read_bytes()).items():
        check(sha(Path(path).read_bytes().replace(b'\r\n',b'\n'))==value,path)
    p,token=source(80001)
    t=clock()
    events=research(p)
    elapsed=clock()-t
    recorded=R/'selection.csv'
    if recorded.exists():
        with recorded.open() as f:
            check([row['sha256'] for row in csv.DictReader(f)]==[digest(e) for e in events],"selection")
    return events,token,elapsed


if __name__=='__main__':
    rows=[]
    for n,group in [(15006,'photon'),(15003,'lep'),(15005,'lep')]:
        path,_=source(n)
        start=clock()
        sample=education(path,group)
        elapsed=clock()-start
        for r in sample:
            r['sha256']=sha(r.pop('bytes'))
        save(A/f"{n}.csv",sample)
        rows.append(dict(record=n,group=group,events=len(sample),objects=sum(r['objects'] for r in sample),
                         seconds=elapsed))
    print(rows,flush=True)
    save(A/"summary.csv",rows)
    path,_=source(80001)
    start=clock()
    smoke=research(path,100)
    smoke_time=clock()-start
    events,token,elapsed=load()
    check([digest(e) for e in smoke]==[digest(e) for e in events[:100]],"smoke prefix")
    t=clock()
    issues=[]
    entries=[]
    for e in events:
        points,problems=project(e)
        entries.append(dict(entry=e.entry,run=e.run,lumi=e.lumi,event=e.number,
                            electrons=e.counts[0],muons=e.counts[1],photons=e.counts[2],jets=e.counts[3],
                            native=len(e.native),met=len(e.auxiliary),eligible=int(points is not None),
                            sha256=digest(e)))
        issues.extend(dict(entry=e.entry,collection=j,ordinal=i,reason=why) for j,i,why in problems)
    result=dict(smoke_s=smoke_time,read_s=elapsed,conversion_audit_s=clock()-t,events=len(events),
                counts=[sum(x) for x in zip(*(e.counts for e in events))],
                eligible=sum(r['eligible'] for r in entries),eligible_objects=sum(
                    sum(e.counts) for e,r in zip(events,entries) if r['eligible']),
                causes=dict(Counter(r['reason'] for r in issues)),native=sum(r['native'] for r in entries),
                fallback=sum(r['native'] for r in entries if not r['eligible']),met=sum(r['met'] for r in entries))
    save(R/'selection.csv',entries)
    save(R/'issues.csv',issues)
    write(R/'ingestion.json',result)
    print(result)
