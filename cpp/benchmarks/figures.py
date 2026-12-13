"""Rebuild measured comparisons. No synthetic timing values."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from pathlib import Path
from statistics import median
import csv
root=Path('results/e3_1')
d=root/'figures'
plt.rcParams['svg.hashsalt']='e31'

def load(name):
    with (root/'benchmarks'/name).open() as f:
        return [r for r in csv.DictReader(f) if int(r['rep'])>0]

def save(path,records):
    with path.open('w',newline='') as f:
        w=csv.DictWriter(f,list(records[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(records)

trials=load('trials.csv')
jobs=load('jobs.csv')
summary=[]
def values(rows,key,metric,backend):
    return [float(r[metric]) for r in rows if r['corpus']==key and r['backend']==backend]
labels=list(dict.fromkeys(r['corpus'] for r in trials))
for k in labels:
    a=next(r for r in trials if r['corpus']==k)
    record={f:a[f] for f in ('corpus','events','particles','pair_count','input_bytes','wrapped')}
    for m in ('verify','complete_encode','decode','peak_MiB','generate','events_s','particles_s','ingest','audit'):
        for lang in ('Python','C++'):
            data=values(trials,k,m,lang)
            assert len(data)==3
            record[lang+'_'+m]=median(data)
            record[lang+'_min_'+m]=min(data)
            record[lang+'_max_'+m]=max(data)
        record[m+'_ratio']=record['Python_'+m]/record['C++_'+m]
    summary.append(record)
save(root/'benchmarks/summary.csv',summary)

def plot(name,title,unit,rows,log=False):
    save(d/(name+'.csv'),rows)
    fig,ax=plt.subplots(figsize=(10,4.6),layout='constrained')
    keys=list(rows[0])[1:]
    x=np.arange(len(rows))
    width=.8/len(keys)
    for i,key in enumerate(keys):
        ax.bar(x+(i-(len(keys)-1)/2)*width,[r[key] for r in rows],width,label=key,
               color=['#36587c','#008579','#d48837','#903e75','#657138'][i])
    ax.legend(frameon=False,ncols=len(keys))
    ax.set_xticks(x,[r['label'].replace('_',' ') for r in rows],rotation=16,ha='right')
    ax.set_title(title,loc='left',fontweight='bold')
    ax.set_ylabel(unit)
    ax.set_axisbelow(True)
    ax.grid(axis='y',alpha=.2)
    ax.spines[['top','right']].set_visible(False)
    if log:
        ax.set_yscale('log')
    ax.margins(y=.25)
    fig.savefig(d/(name+'.png'),dpi=160)
    p=d/(name+'.svg')
    fig.savefig(p,metadata={'Date':None})
    p.write_bytes(('\n'.join(line.rstrip() for line in p.read_text().splitlines())+'\n').encode())
    plt.close(fig)

for index,m,title,unit in [(1,'verify','Exact canonical verification','s'),(2,'complete_encode','PX5 complete encoding','s'),
    (3,'decode','Decode and validate wire structure','s'),(4,'particles_s','PX5 encoding rate','particles/s'),
    (5,'events_s','PX5 event throughput','events/s'),(7,'peak_MiB','Process high-water memory','MiB'),
    (8,'generate','Candidate generation including record construction','s'),(10,'wrapped','Complete PX5 file sizes','bytes')]:
    plot(f'{index:02}_{m}',title,unit,[dict(label=k,**{a:median(values(trials,k,m,a)) for a in ('Python','C++')}) for k in labels],index in (1,2,3,8))
plot('06_multiplicity','Exact verification per event by mean multiplicity','ms (log scale)',
     [dict(label=f"{float(r['particles'])/int(r['events']):.2f} {r['corpus']}",
           **{a:1000*r[a+'_verify']/int(r['events']) for a in ('Python','C++')})
      for r in sorted(summary,key=lambda r:int(r['particles'])/int(r['events']))],True)
for i,title,fields in [(9,'C++ exact verification components',['prepare','pairs']),
                         (12,'C++ PX5 runtime components',['generate','serialize','wrap','decode','verify'])]:
    plot(f'{i:02}_components',title,'s (log scale)',[dict(label=k,**{m:median(values(trials,k,m,'C++')) for m in fields}) for k in labels],True)
rows=[]
for n in ('atlas','demo'):
    for method in ('shuffle','px_fast'):
        rows.append(dict(label=n+' '+method,**{a:median([float(r['seconds']) for r in jobs if r['method']==method and r['corpus']==n and r['backend'].startswith(a)]) for a in ('Python','Hybrid')}))
plot('11_studio','Complete Studio worker jobs including Python audit','s',rows)
