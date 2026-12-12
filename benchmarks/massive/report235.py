"""Reconcile the frozen E2.3.5 logs without re-running a codec."""
from collections import Counter, defaultdict
from statistics import median
from frozen235 import ROOT,MAN,STREAMS,METHODS,DENOMS,inputs,sha,audit,write,json,Path
from smoke import save
from run235 import TMP,check
import csv

LABEL=dict(zip(STREAMS,("A ordinary","B mixed","C high","D near","C + D")))
TIME=("encode_s","decode_s","verify_s","generation","selection","final_check")
SECTIONS=("header","event_metadata","mass_metadata","mass_payload","raw_coordinates","energy",
          "angles","scales","tree","widths","mapping","escape","fallback","identity","padding",
          "metadata","block_header","esc_bytes","xbytes","ybytes","rle_delta")
ALL=("raw",*METHODS)


def groups(rows,*keys):
    data=defaultdict(list)
    for r in rows:
        data[tuple(r[k] for k in keys)].append(r)
    return data


def gain(s,h):
    return 100*(s-h)/s


def readlog(path):
    if path.exists():
        with path.open() as f:
            for line in f:
                if line.endswith("\n"):
                    yield json.loads(line)


def sign(data,key):
    return dict(wins=sum(r[key]>0 for r in data),ties=sum(r[key]==0 for r in data),
                losses=sum(r[key]<0 for r in data),median=median(r[key] for r in data))


def decisions(name,denom,methods):
    result=[]
    def test(label,m,criterion):
        completed=m in methods and 'px5_fast' in methods
        status="INCOMPLETE"
        if completed:
            status="PASS" if criterion(methods[m],methods['px5_fast']) else "FAIL"
        result.append(dict(corpus=name,percent=100/denom,endpoint=label,status=status))
    if name in STREAMS[:3] and denom==100:
        test("10% size","v4_scalar",lambda a,b:10*(a['size']-b['size'])>=a['size'])
        test("2x runtime","v4_geometric",lambda a,b:a['encode_s']>=2*b['encode_s'])
    if name=="ordinary" and denom in (10000,1000):
        test("no increase","v4_scalar",lambda a,b:b['size']<=a['size'])
    return result


def summarize(name):
    dest=ROOT/name
    _,events,data=inputs(name)
    manifest=json.loads((dest/"dataset.json").read_bytes())
    check(sha(data)==manifest["sha256"] and data==(dest/"input.json").read_bytes(),name)
    logs=list(readlog(dest/"audit.jsonl"))
    details=list(readlog(dest/"events.jsonl"))
    by=groups(logs,"denom","method","wrapped")
    records=groups(details,"denom","method")
    summary,comparisons,pairs,selections,strata,outcomes=[],[],[],[],[],[]
    for denom in DENOMS:
        meta=dict(corpus=name,percent=100/denom)
        complete={}
        for method in ALL:
            reps=list(range(1 if method=='raw' else 4))
            if any([r['rep'] for r in by[denom,method,w]]!=reps for w in (0,1)):
                continue
            rows=records[denom,method]
            check([r['event'] for r in rows]==list(range(len(events))),method)
            for wrapped in (0,1):
                trials=by[denom,method,wrapped]
                r=trials[0].copy()
                for trial in trials:
                    check(trial['sha256']==r['sha256'] and trial['inner']==r['inner'],method)
                    check(all(trial[k]==manifest[k] for k in ('events','particles','pairs')),method)
                    check(not any(v for k,v in trial.items() if k.endswith('_violations')),trial)
                    check(sum(trial.get(k,0) for k in SECTIONS)==trial['inner'],trial)
                check(r['header']+r.get('block_header',0)+sum(e['record'] for e in rows)==r['inner'],method)
                binary=TMP/name/f"{denom}_{method}_{wrapped}.bin"
                if binary.exists():
                    check(binary.stat().st_size==r['size'] and sha(binary.read_bytes())==r['sha256'],binary)
                for key in ('rep','elapsed','subset_checks','supplemental_s'):
                    del r[key]
                for key in TIME:
                    if key in r:
                        r[key]=median(t[key] for t in (trials[1:] or trials))
                for key in ('peak','audit_peak'):
                    r[key]=max(t[key] for t in trials)
                raw=20+4*r['events']+32*r['particles']
                r.update(**meta,ratio=raw/r['size'],bits_particle=8*r['size']/r['particles'],
                         decode_Bps=r['size']/r['decode_s'],frame_delta=r['size']-r['inner'])
                if wrapped:
                    r.update(events_s=r['events']/r['encode_s'],particles_s=r['particles']/r['encode_s'],
                             input_Bps=raw/r['encode_s'],output_Bps=r['size']/r['encode_s'])
                    complete[method]=r
                else:
                    for key in ('encode_s','generation','selection','final_check'):
                        r.pop(key,None)
                summary.append(r)
            for mode,count in Counter(d['mode'] for d in rows).items():
                selections.append(dict(**meta,method=method,mode=mode,events=count,frequency=count/len(rows)))
        outcomes.extend(decisions(name,denom,complete))
        if len(complete)!=len(ALL):
            continue
        sub=[]
        for row in zip(*(records[denom,m] for m in ALL),strict=True):
            info={k:row[0][k] for k in ('event','source','category','composition','mass','radius','rep',
                                       'n','minimum','alpha','zero_pairs','separation','fraction')}
            rec=dict(**meta,**info,**{m:d['record'] for m,d in zip(ALL,row)})
            rec.update(total_delta=rec['v4_scalar']-rec['px5_fast'],geo_delta=rec['px5_scalar']-rec['px5_fast'],
                       mode=row[-1]['mode'],metadata=row[-1]['metadata'],scalar_metadata=row[-2]['metadata'],
                       angular=row[-1]['xbytes']+row[-1]['ybytes'],
                       scalar_angular=row[-2]['xbytes']+row[-2]['ybytes'])
            sub.append(rec)
        pairs.extend(sub)
        sizes={m:r['size'] for m,r in complete.items()}
        fast=complete['px5_fast']
        comparisons.append(dict(**meta,**sizes,total_pct=gain(sizes['v4_scalar'],fast['size']),
            geometry_pct=gain(sizes['px5_scalar'],fast['size']),
            same=fast['sha256']==complete['px5_scalar']['sha256'],
            speedup=complete['v4_geometric']['encode_s']/fast['encode_s'],ratio=fast['ratio'],
            **sign(sub,'geo_delta'),**{'total_'+k:v for k,v in sign(sub,'total_delta').items()}))
        for keys in (('n',),('composition',),('separation',),('fraction',),('category',),('radius','mass')):
            for label,rr in groups(sub,*keys).items():
                cols={k:sum(r[k] for r in rr) for k in (*ALL,'metadata','scalar_metadata','angular','scalar_angular')}
                strata.append(dict(**meta,group='/'.join(keys),label='/'.join(map(str,label)),events=len(rr),
                    alpha=sum(r['alpha'] for r in rr)/len(rr),**cols,**sign(rr,'geo_delta'),
                    total_pct=gain(cols['v4_scalar'],cols['px5_fast']),
                    geometry_pct=gain(cols['px5_scalar'],cols['px5_fast'])))
    for key,values in [('summary',summary),('comparisons',comparisons),('events',pairs),
                       ('selection',selections),('strata',strata)]:
        if values:
            save(dest/(key+'.csv'),values)
    stat=json.loads((dest/'status.json').read_bytes())
    totals=dict(corpus=name,**manifest,**stat,configurations=len(summary),readbacks=len(logs),
                once=sum(r['pairs'] for r in summary),operations=sum(r['pairs'] for r in logs),
                subsets=sum(r['subset_checks'] for r in logs),peak=max(r['audit_peak'] for r in logs))
    return summary,comparisons,strata,selections,outcomes,totals


def tables(summary,comparisons,totals):
    lines=['# E2.3.5 | Complete measurements','',
           'Times in seconds. Encodes include the internal check. Decode and independent verification refer to wrapped files. Raw is a single descriptive call. Ratios use SM64 bare bytes. See summary.csv per stream for bare readback times, rates, peaks, section accounting and digests.','']
    for name in STREAMS:
        lines.extend(['## '+LABEL[name],'',
            '| ε % | Method | Bare | Wrapped | Ratio | Encode | Decode | Verify | Particles/s | Peak MiB |',
            '|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|'])
        for r in sorted([r for r in summary if r['wrapped'] and r['corpus']==name],key=lambda r:r['percent']):
            lines.append('| {percent:g} | {method} | {inner} | {size} | {ratio:.3f} | {encode_s:.4f} | {decode_s:.4f} | {verify_s:.4f} | {particles_s:.1f} | '.format(**r)+f"{r['peak']/2**20:.2f} |")
        lines.append('')
    (ROOT/'TABLES.md').write_text('\n'.join(lines),encoding='utf8')
def diagnostics(summary):
    regressions=[]
    estimates=[]
    for (name,p,w),rows in groups(summary,"corpus","percent","wrapped").items():
        methods={r['method']:r for r in rows}
        for m,base in [('v4_geometric','v4_scalar'),('px5_scalar','v4_scalar'),('px5_fast','v4_scalar'),
                       ('px5_fast','px5_scalar'),('px5_fast','v4_geometric')]:
            if m in methods and base in methods:
                delta=methods[m]['size']-methods[base]['size']
                if delta>0:
                    regressions.append(dict(corpus=name,percent=p,wrapped=w,method=m,reference=base,
                                            extra_bytes=delta))
        if w and p==1 and name in STREAMS[:3]:
            for m in METHODS:
                if m not in methods:
                    continue
                r=methods[m]
                for n in (1000,10000,100000):
                    scale=n/r["events"]
                    estimates.append(dict(corpus=name,method=m,events=n,mean_n=r['particles']/r['events'],
                        encode_s=r['encode_s']*scale,decode_s=r['decode_s']*scale,
                        verify_s=r['verify_s']*scale,output_bytes=r['size']*scale))
    save(ROOT/'regressions.csv',regressions)
    save(ROOT/'estimates.csv',estimates)


def figures(summary,comp,strata,selection):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    import numpy as np
    plt.rcParams.update({'svg.hashsalt':'235','font.size':10,'axes.spines.top':False,'axes.spines.right':False,
                         'axes.axisbelow':True,'text.color':'#18334c','axes.labelcolor':'#18334c'})
    out=ROOT/"figures"
    out.mkdir(exist_ok=True)
    colors=['#275c89','#e17c28','#138477','#ad4566','#706ca3']
    wrapped=[r for r in summary if r['wrapped'] and r['method']!='raw']
    primary=[r for r in wrapped if r['percent']==1]
    ticks=[.01,.1,.5,1,5]

    def finish(fig,stem,title,data):
        fig.suptitle(title,fontsize=15,fontweight='bold')
        save(out/(stem+'.csv'),data)
        fig.savefig(out/(stem+'.png'),dpi=160)
        svg=out/(stem+'.svg')
        fig.savefig(svg,metadata={'Date':None})
        svg.write_text('\n'.join(s.rstrip() for s in svg.read_text(encoding='utf8').splitlines())+'\n',encoding='utf8')
        plt.close(fig)

    def line(ax,data,key,label):
        data=sorted(data,key=lambda r:r['percent'])
        ax.plot([ticks.index(r['percent']) for r in data],[r[key] for r in data],marker='o',label=label)
        ax.set_xticks(range(5),[str(k) for k in ticks])
        ax.set_xlabel('Tolerance (%)')
        ax.grid(axis='y',alpha=.2)

    def panels():
        fig,a=plt.subplots(2,3,figsize=(13,7),layout='constrained')
        axes=a.flatten()
        axes[-1].axis('off')
        for ax,n in zip(axes,STREAMS):
            ax.set_title(LABEL[n],loc='left')
        return fig,axes

    fig,axes=panels()
    for ax,name in zip(axes,STREAMS):
        for i,m in enumerate(METHODS):
            group=[r for r in wrapped if r['method']==m and r['corpus']==name]
            line(ax,group,'size',m)
        ax.set_ylabel('Bytes')
    axes[-1].legend(*axes[0].get_legend_handles_labels(),loc='center',frameon=False)
    finish(fig,'01_size','Complete Zstandard files',wrapped)
    for stem,key,title in [('02_savings','total_pct','PX5 fast versus v4 scalar'),
                           ('03_geometry','geometry_pct','PX5 fast versus matched PX5 scalar')]:
        fig,ax=plt.subplots(figsize=(9,5),layout='constrained')
        for name in STREAMS:
            line(ax,[r for r in comp if r['corpus']==name],key,LABEL[name])
        ax.axhline(0,color='black',lw=.7)
        if key=='total_pct':
            ax.axhline(10,color='grey',ls='--',label='10% reference')
        ax.set_ylabel('Wrapped savings (%)')
        ax.legend(ncol=3,loc='upper center',bbox_to_anchor=(.5,-.14))
        finish(fig,stem,title,comp)

    def bars(data,key,unit,labels):
        fig,ax=plt.subplots(figsize=(10,5),layout='constrained')
        for i,m in enumerate(METHODS):
            y=[next((r[key] for r in data if r['method']==m and r['corpus']==name),0) for name in labels]
            ax.bar(np.arange(len(labels))+(i-1.5)*.2,y,.19,label=m,color=colors[i])
        ax.set_xticks(range(len(labels)),[LABEL[n] for n in labels])
        ax.legend(ncol=4,loc='upper center',bbox_to_anchor=(.5,-.09))
        ax.grid(axis='y',alpha=.2)
        ax.set_ylabel(unit)
        return fig

    finish(bars(primary,'particles_s','Particles per second',STREAMS),'04_speed','Standalone encoding at 1%',primary)
    for stem,key,title in [('05_n','n','Particle multiplicity'),('06_composition','composition','Mass composition'),
                           ('08_fraction','fraction','Angular contribution to the cross invariant')]:
        data=[r for r in strata if r['group']==key and r['percent']==1 and r['corpus']!='augmented']
        fig,axes=plt.subplots(1,2,figsize=(12,5.5),layout='constrained')
        labels=[LABEL[r['corpus']].split()[0]+' / '+r['label'] for r in data]
        for ax,field,caption in zip(axes,('total_pct','geometry_pct'),('vs v4 scalar','vs PX5 scalar')):
            ax.barh(labels,[r[field] for r in data],color=[colors[STREAMS.index(r['corpus'])] for r in data])
            ax.axvline(0,color='#193447',lw=.7)
            ax.set_xlabel('Bare record savings (%) '+caption)
            ax.invert_yaxis()
        finish(fig,stem,title+' at 1%',data)
    near=[r for r in comp if r['corpus'] in STREAMS[2:]]
    fig,axes=plt.subplots(1,2,figsize=(11,4.5),layout='constrained')
    for ax,k,unit in zip(axes,('px5_fast','geometry_pct'),('PX5 fast wrapped bytes','Incremental savings (%)')):
        for name in STREAMS[2:]:
            line(ax,[r for r in near if r['corpus']==name],k,LABEL[name])
        ax.set_ylabel(unit)
        ax.legend(frameon=False)
    finish(fig,'07_near','Separate complete encodes with and without near events',near)
    fig,axes=panels()
    for ax,name in zip(axes,STREAMS):
        rr=[r for r in primary if r['corpus']==name]
        for i,r in enumerate(rr):
            ax.scatter(r['encode_s'],r['size'],color=colors[i],marker=('o','s','+','x')[i],s=90,label=r['method'])
        frontier=sorted((r['encode_s'],r['size']) for r in rr if not any(
            q['size']<=r['size'] and q['encode_s']<r['encode_s'] for q in rr))
        if frontier:
            ax.plot(*zip(*frontier),ls=':',color='grey')
        ax.set(xlabel='Encode seconds',ylabel='Wrapped bytes')
    axes[-1].legend(*axes[0].get_legend_handles_labels(),loc='center',frameon=False)
    finish(fig,'09_frontier','Measured size and runtime at 1%',primary)
    errors=[dict(**r,relative_to_limit=r['max_relative']*100/r['percent']) for r in wrapped]
    fig,axes=panels()
    for name,ax in zip(STREAMS,axes):
        for m in METHODS:
            line(ax,[r for r in errors if r['corpus']==name and r['method']==m],'relative_to_limit',m)
        ax.axhline(1,color='black',ls='--')
        ax.set_ylabel('Max error / limit')
    axes[-1].legend(*axes[0].get_legend_handles_labels(),loc='center',frameon=False)
    finish(fig,'10_errors','Maximum relative cross errors after exact verification',errors)
    sel=[r for r in selection if r['method']=='px5_fast']
    fig,axes=panels()
    modes=sorted(set(r['mode'] for r in sel))
    for name,ax in zip(STREAMS,axes):
        base=np.zeros(5)
        for i,m in enumerate(modes):
            vals=[sum(r['frequency'] for r in sel if r['mode']==m and r['corpus']==name and r['percent']==p) for p in ticks]
            ax.bar(range(5),vals,bottom=base,color=colors[i%5],label=m)
            base+=vals
        ax.set_xticks(range(5),[str(t) for t in ticks])
        ax.set(xlabel='Tolerance (%)',ylabel='Event fraction')
    axes[-1].legend(*axes[0].get_legend_handles_labels(),loc='center',frameon=False)
    finish(fig,'11_modes','PX5 fast representations',sel)
    fig,axes=panels()
    for name,ax in zip(STREAMS,axes):
        rr=[r for r in primary if r['corpus']==name]
        base=np.zeros(len(rr))
        for i,(label,keys) in enumerate([('Energy',['energy']),('Angles',['angles','xbytes','ybytes']),
                 ('Mass payload',['mass_payload']),('Escapes / raw',['escape','fallback','esc_bytes']),('Metadata',[])]):
            y=[sum(r.get(k,0) for k in keys) if keys else r['inner']-v for r,v in zip(rr,base)]
            ax.bar(range(len(rr)),y,bottom=base,color=colors[i],label=label)
            base+=y
        ax.set_xticks(range(len(rr)),[r['method'] for r in rr],rotation=25,ha='right')
        ax.set_ylabel('Bytes')
    axes[-1].legend(*axes[0].get_legend_handles_labels(),loc='center',frameon=False)
    finish(fig,'12_accounting','Complete inner files at 1%',primary)


if __name__=="__main__":
    frozen=audit()
    check(all(frozen==json.loads((MAN/f"{stage}.json").read_bytes()) for stage in ('before','after')),"source audit")
    streams=[summarize(n) for n in STREAMS]
    summary,comp,strata,selection,decisions_log=[sum((s[i] for s in streams),[]) for i in range(5)]
    totals=[s[-1] for s in streams]
    save(ROOT/'endpoints.csv',decisions_log)
    save(ROOT/'totals.csv',totals)
    save(ROOT/'comparisons.csv',comp)
    diagnostics(summary)
    tables(summary,comp,totals)
    figures(summary,comp,strata,selection)
