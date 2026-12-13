"""Separate hot-loop measurement of derived muon preparation, with no file I/O."""
from run import *
from physcompress.atlas.mixed_audit import vector,original
from physcompress.atlas.conversion import convert
from physcompress.atlas.ingest import research
events=research(path)
mu=[original(1,r) for e in events for r in e.groups[1]]
assert len(mu)==80
cost=[]
for rep in range(4):
    t=clock()
    for row in mu:
        vector(row)
        convert(row)
    cost.append(dict(rep=rep,count=len(mu),seconds=clock()-t))
save('logs/muon_time.csv',cost)
