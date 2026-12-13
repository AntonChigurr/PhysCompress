from run import *
from physcompress.atlas.mixed_obs import Diagnostics
from physcompress.atlas.mxb import decode
from physcompress.atlas.mixed_audit import vector,cross,original
from itertools import combinations
import math
def source():
    return (events for events,_ in windows(path,Scope(count=1000),tick))
rows=[]
migrations=[]
for variant in ('base','combined'):
    diag=Diagnostics()
    blob=(tmp/(variant+'-1-strict.mxb')).read_bytes()
    stats=audit(blob,source(),tick,visit=diag.visit)
    for key,errs in diag.errors.items():
        rows.append(dict(variant=variant,observable=key,count=len(errs),mae=sum(errs)/len(errs),
                         maximum=max(errs),undefined=diag.undefined[key],changed_domain=diag.undefined[key+'_changed']))
    for key,counts in diag.migration.items():
        migrations.append(dict(variant=variant,selection=key,**{k:counts[k] for k in ('both','neither','into','out','undefined')}))
save('observables.csv',rows)
save('migration.csv',migrations)
print(migrations)
