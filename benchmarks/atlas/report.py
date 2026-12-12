"""Build figures and cross-check measurements against the emitted streams."""
from collections import defaultdict, Counter
import csv
import json
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from load import OUT,R,CACHE,save,sha

F=OUT/"figures"
plt.rcParams.update({"svg.hashsalt":"atlas","axes.spines.top":False,"axes.spines.right":False,
                     "axes.axisbelow":True,"font.size":10})
def read(name):
    with (R/(name+'.csv')).open() as f:
        return list(csv.DictReader(f))

def principal(rows):
    return [r for r in rows if r.get('scope','combined')=='combined' and r['denom']=='100']

def chart(name,title,ylabel,rows):
    global fig,ax,stem
    stem=name
    save(F/(name+'.csv'),rows)
    fig,ax=plt.subplots(figsize=(9,4.6),layout='constrained')
    ax.set_title(title,loc='left',pad=13,fontweight='bold')
    ax.set_ylabel(ylabel)
    ax.grid(axis='y',alpha=.2)

def finish(xlabel=''):
    ax.set_xlabel(xlabel)
    if ax.get_legend_handles_labels()[0]:
        ax.legend(frameon=False,fontsize=9)
    fig.savefig(F/(stem+'.png'),dpi=160)
    path=F/(stem+'.svg')
    fig.savefig(path,metadata={'Date':None})
    path.write_bytes(('\n'.join(s.rstrip() for s in path.read_text(encoding='utf8').splitlines())+'\n').encode())
    plt.close(fig)

def bars(rows,x,ys):
    width=.82/len(ys)
    for i,k in enumerate(ys):
        ax.bar(np.arange(len(rows))+width*(i-(len(ys)-1)/2),[float(r[k]) for r in rows],width,label=k)
    ax.set_xticks(range(len(rows)),[r[x] for r in rows],rotation=25,ha='right')

summary=read('summary')
refs={(r['scope'],r['method']):int(r['wrapped']) for r in summary if r['denom']=='100'}
statuses=defaultdict(Counter)
metrics=defaultdict(dict)
with (R/'audit.jsonl').open() as f:
    for line in f:
        rec=json.loads(line)
        key=rec['scope'],str(rec['denom']),rec['method']
        statuses[key][rec['status']]+=1
        for k,v in rec.items():
            if k.startswith(('conversion_','compression_','export_','total_')):
                metrics[key][k]=max(metrics[key].get(k,0),v)
comp=[]
audit=[]
for r in summary:
    s,d,m=r['scope'],r['denom'],r['method']
    file=CACHE/'outputs'/f'{s}_{d}_{m}.bin'
    assert sha(file.read_bytes())==r['sha256']==r['safe_sha256']
    size=int(r['safe_size'])
    fields='format identity auxiliary blocks fallback mass coordinates codec_metadata native_coords delta'
    assert size==sum(int(r['safe_'+k]) for k in fields.split())
    canonical=int(r['canonical_bytes'])+next(int(v['safe_fallback']) for v in summary if v['scope']==s and v['method']=='canonical')
    comp.append(dict(scope=s,denom=d,method=m,wrapped=size,native=float(r['native_ratio']),
                     canonical_plus_fallback=canonical/size,**{'saving_vs_'+k:100*(1-size/refs[s,k])
                     for k in ('native','columns','shuffle','canonical')}))
    counts=statuses[s,d,m]
    if counts:
        assert counts.total()==1000
        audit.append(dict(scope=s,denom=d,method=m,**{k:counts[k] for k in ('pass','fail','unresolved','source_fallback')},
                          **metrics[s,d,m]))
save(R/'comparisons.csv',comp)
save(R/'external.csv',audit)
p=principal(comp)
chart('01_ratios','Combined payload at 1%','Input bytes / complete bytes',p)
bars(p,'method',['native','canonical_plus_fallback'])
finish()
rows=[r for r in comp if r['scope']=='combined' and r['method'].startswith(('v4','px'))]
chart('02_tolerance','Combined streams across tolerances','Complete bytes',rows)
for m in sorted(set(r['method'] for r in rows)):
    a=sorted((100/int(r['denom']),r['wrapped']) for r in rows if r['method']==m)
    ax.plot(*zip(*a),marker='o',label=m)
ax.set_xscale('log')
finish('Tolerance (%)')
chart('03_native','Native lossless controls and packed methods at 1%','Complete bytes',p)
bars(p,'method',['wrapped'])
finish()
px=[r for r in rows if r['method'].startswith('px')]
chart('04_px5','Matched scalar and fast streams across tolerances','Complete bytes',px)
bars([dict(tol=100/d,**{r['method']:r['wrapped'] for r in px if int(r['denom'])==d})
      for d in (10000,1000,200,100,20)],'tol',['px_scalar','px_fast'])
finish('Tolerance (%)')
proj=[r for r in comp if r['method']=='px_fast' and r['denom']=='100']
chart('05_collection','PX5 fast at 1% including identity and MET in each projection','Savings (%)',proj)
bars(proj,'scope',['saving_vs_native','saving_vs_columns','saving_vs_shuffle'])
finish()
strata=sorted([r for r in principal(read('strata')) if r['group']=='multiplicity'],key=lambda r:int(r['label']))
chart('06_multiplicity','PX5 event payload totals at 1% including fallback','Bytes before wrapping',strata)
bars(strata,'label',['scalar','fast'])
finish('Objects per event')
geo=[r for r in principal(read('geometry')) if r['min_dr']]
chart('07_geometry','PX5 scalar bytes minus fast bytes at 1%','Saved event bytes',geo)
for flag,label in [('1','eligible'),('0','fallback')]:
    a=[r for r in geo if r['eligible']==flag]
    ax.scatter(*zip(*[(float(r['min_dr']),int(r['saved'])) for r in a]),s=12,alpha=.4,label=label)
ax.set_xscale('symlog',linthresh=.001)
finish('Minimum ΔR')
for i,key in enumerate(['conversion','total'],8):
    a=[r for r in principal(audit) if r['method']=='px_fast']
    v=[dict(metric=k,value=v) for k,v in a[0].items() if k.startswith(key+'_')]
    chart(f'{i:02}_{key}',key.capitalize()+' maxima for PX5 fast at 1%','Absolute magnitude (mixed units)',v)
    bars(v,'metric',['value'])
    ax.set_yscale('symlog',linthresh=1e-18)
    finish('μ and pair_abs in GeV², q relative, slope absolute')
def fast(name):
    return [r for r in principal(read(name)) if r['method']=='px_fast']
hist=[r for r in fast('hist') if r['observable']=='pair']
chart('10_mass','Defined unordered pair masses at 1%','Pairs per 5 GeV',hist)
for k in ('original','restored'):
    a={int(float(r['lower'])):int(r[k]) for r in hist}
    x=range(0,max(a)+10,5)
    ax.step(x,[a.get(i,0) for i in x],where='post',label=k,alpha=.7)
ax.set_yscale('symlog',linthresh=1)
finish('Mass (GeV)')
mig=[dict(name=r['observable'],changes=r['migrations']) for r in fast('errors') if r['migrations']]+[
    dict(name=r['selection'],changes=int(r['into'])+int(r['out'])) for r in fast('selections')]
chart('11_migration','PX5 fast at 1% including unchanged source rows','Bin changes or event migrations',mig)
bars(mig,'name',['changes'])
finish()
time=principal(summary)
chart('12_bytes','Combined inner streams at 1% with final sizes','Bytes',time)
bottom=np.zeros(len(time))
for k in fields.split()[:-1]:
    values=np.array([int(r['safe_'+k]) for r in time])
    ax.bar(range(len(time)),values,bottom=bottom,label=k)
    bottom+=values
ax.scatter(range(len(time)),[int(r['wrapped']) for r in time],color='black',label='wrapped')
ax.set_xticks(range(len(time)),[r['method'] for r in time],rotation=25)
ax.set_xlim(-.6,10.2)
finish()
chart('13_time','Streaming medians at 1% with encoding rate above each group','Seconds per 1,000 events',time)
for r in time:
    for k in ('external_s','export_s'):
        r[k]=r[k] or 0
bars(time,'method',['encode_s','decode_s','verify_s','external_s','export_s'])
ax.set_yscale('log')
ax.set_ylim(top=150)
for j,r in enumerate(time):
    ax.text(j,40,round(float(r['events_s'])),ha='center')
finish('Rates in events/s')
issues=read('issues')
v=[dict(reason=k,objects=sum(r['reason']==k for r in issues),events=len({r['entry'] for r in issues if r['reason']==k}))
   for k in sorted(set(r['reason'] for r in issues))]
chart('14_fallback','Whole-event fallback causes can overlap','Count',v)
bars(v,'reason',['events','objects'])
finish()
