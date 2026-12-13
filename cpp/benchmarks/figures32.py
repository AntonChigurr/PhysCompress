"""Summarize measured rows. No synthetic interpolation."""
import json,csv,statistics as st
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
base=Path('results/e3_2_a')
def save(path,rows):
    with (base/path).open('w',newline='') as f:
        w=csv.DictWriter(f,list(dict.fromkeys(k for r in rows for k in r)),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
def figure(name,title,unit,items):
    rows=[dict(category=k,value=v,unit=unit) for k,v in items.items()]
    save('figures/'+name+'.csv',rows)
    fig,ax=plt.subplots(figsize=(9,max(3.1,.44*len(rows)+1.45)))
    bars=ax.barh(list(items),list(items.values()),height=.62,color=['#365778']*(len(rows)-1)+['#00857b'])
    ax.invert_yaxis()
    ax.set_title(title,loc='left',pad=14,weight='bold')
    ax.set_xlabel(unit)
    ax.set_axisbelow(True)
    ax.grid(axis='x',alpha=.22)
    ax.spines[['top','right','left']].set_visible(False)
    ax.bar_label(bars,fmt='%.4g',padding=5)
    ax.set_xlim(0,max(items.values())*1.24)
    fig.tight_layout()
    for ext in ('png','svg'):
        f=base/'figures'/f'{name}.{ext}'
        fig.savefig(f,dpi=150)
        if ext=='svg':
            f.write_text('\n'.join(s.rstrip() for s in f.read_text(encoding='utf8').splitlines())+'\n',encoding='utf8',newline='\n')
    plt.close(fig)
rows=[]
for f in sorted((base/'profiling').glob('*-*.json')):
    r=json.loads(f.read_bytes())
    reports=r.pop('native_reports') or []
    for key in ('errors','unsupported'):
        r.pop(key)
    for key in ('ingest','generate','prepare','pairs','serialize','wrap','decode','verify'):
        r['nested_'+key]=sum(v['seconds'][key] for v in reports)
    for key in ('pack_s','launch_s','exchange_s','native_wall'):
        r[key]=sum(v.get(key,0) for v in reports)
    r['IPC_residual']=r['exchange_s']-r['native_wall']
    r['EPS']=r['n']/r['seconds']
    r['OPS']=r['objects']/r['seconds']
    rows.append(r)
save('benchmarks/jobs.csv',rows)
configs=['python','hybrid','persistent','binary','source','arithmetic','combined1','combined2','combined4','combined8','overlap']
def summary(rows,keys,metrics):
    result=[]
    for group in sorted(set(tuple(r[k] for k in keys) for r in rows)):
        trials=[r for r in rows if tuple(r[k] for k in keys)==group and int(r['rep'])]
        assert len(trials)==3,group
        assert len({r.get('artifact_sha256',r.get('sha256')) for r in trials})==1
        item=dict(zip(keys,group))
        for k in metrics:
            vals=[float(r.get(k,0)) for r in trials]
            item.update({k:st.median(vals),k+'_min':min(vals),k+'_max':max(vals),k+'_sd':st.stdev(vals)})
        result.append(item)
    return result
metrics=sorted({k for r in rows for k in r if k not in ['n','config','rep','artifact_sha256']})
alljobs=summary(rows,['config','n'],metrics)
save('ablation/jobs.csv',alljobs)
j={r['config']:r for r in alljobs if r['n']==1000}
for n in [1000,64]:
    for r in alljobs:
        if r['n']==n:print(n,*[r[k] for k in ('config','seconds','MiB','cpu','pack_s','IPC_residual','nested_verify')])
for k in ('python','hybrid','persistent','binary','combined1'):
    print(k,{x:round(j[k][x],5) for x in metrics if x not in ('EPS','OPS','bytes','physical','objects','lossless','pairs')})
def series(metric,keys=configs):
    return {k:j[k][metric] for k in keys}
figure('01_original','Studio • original implementations','seconds',series('seconds',configs[:2]))
figure('02_optimized','Verified jobs • 1,000 events','seconds',series('seconds',['python','hybrid','combined1']))
figure('03_path','Original hybrid • largest exclusive stages','seconds',series('seconds',[])|{k:j['hybrid'][k] for k in ['records','CLI','imports','Fraction','branches','Arb','launch']})
figure('04_persistence','One-shot and persistent JSON','seconds',series('seconds',configs[1:3]))
figure('05_transport','Canonical transport • pack + exchange less native execution','seconds',{k:j[k]['pack_s']+j[k]['IPC_residual'] for k in configs[2:4]})
figure('06_ingest','ROOT opening, branches and record construction','seconds',{k:sum(j[k][x] for x in ('ROOT_open','branches','records','schema')) for k in configs[3:5]})
figure('10_scaling','Native threads • full job','events / second',series('EPS',configs[6:10]))
figure('11_memory','Sampled Studio worker tree peak','MiB',series('MiB'))
figure('12_throughput','Full audited throughput','objects / second',series('OPS'))
figure('13_ablation','Optimization ablation • 1,000 events','seconds',series('seconds'))
figure('14_parity','Hash-matched and verified PCS1 outputs','bytes',series('bytes'))
if (base/'benchmarks/trials.csv').exists():
    trials=list(csv.DictReader(open(base/'benchmarks/trials.csv')))
    kernels=summary(trials,['corpus','backend'],['verify','complete_encode','decode','audit','peak_MiB','particles_s','events_s'])
    save('ablation/kernels.csv',kernels)
    high={r['backend']:r['verify'] for r in kernels if r['corpus'].startswith('high')}
    print(high)
    figure('07_exact','High multiplicity • exact verification','seconds',{'oracle':high['oracle'],**high})
    figure('08_interval','Interval filter disabled • final high-multiplicity verification','pair count',{'Interval acceptance':0,'Exact path':int(next(r['pair_count'] for r in trials if r['corpus'].startswith('high')))})
shuffle=list(csv.DictReader(open(base/'benchmarks/shuffle.csv')))
figure('09_shuffle','Isolated byte shuffle • 1,000 passes with comparison','seconds',{k:st.median(float(r['seconds']) for r in shuffle if r['mode']==k and int(r['rep'])) for k in ['scalar','SSE2']})
