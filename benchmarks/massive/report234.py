"""Summaries, reconciliation and self-contained development figures."""
from dev234 import *
from collections import defaultdict
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

F=OUT/'figures'
F.mkdir(exist_ok=True)
plt.rcParams.update({'svg.hashsalt':'PX5','axes.spines.top':False,'axes.spines.right':False,
    'axes.labelcolor':'#16324a','text.color':'#16324a','axes.axisbelow':True,'font.size':10})
blue,orange,green='#225885','#c45229','#00796b'


def read(name):
    with (OUT/f'{name}.csv').open() as f:
        return list(csv.DictReader(f))


def groups(rows,*keys):
    result=defaultdict(list)
    for r in rows:
        result[tuple(r[k] for k in keys)].append(r)
    return result


def summaries():
    rows=read('baseline')+read('screen')+read('final')+read('extra')
    summary=[]
    for (corpus,p,m),rr in groups(rows,'corpus','percent','method').items():
        if len(rr) not in (1,4) or len({r['sha256'] for r in rr})!=1:
            raise ValueError(m)
        r=rr[0].copy()
        del r['rep']
        r['calls']=len(rr)
        for k in ('encode','decode','verify','selection','generation','final_check'):
            if r.get(k):
                r[k]=median(float(q[k]) for q in rr[-3:])
        r['peak']=max(int(q['peak']) for q in rr)
        r['events_s']=int(r['events'])/r['encode']
        r['particles_s']=int(r['particles'])/r['encode']
        b=(TMP/f'{corpus}_{p}_{m}.bin').read_bytes()
        if len(b)!=int(r['wrapped']) or sha(b)!=r['sha256']:
            raise ValueError(m)
        summary.append(r)
    for (corpus,p),rr in groups(summary,'corpus','percent').items():
        vals={r['method']:r for r in rr}
        for r in rr:
            for k,m in [('gain','scalar-hybrid'),('matched_gain','matched')]:
                if k=='matched_gain' and r['method'].startswith('refined'):
                    m='refined-scalar'
                r[k]=100*(1-int(r['wrapped'])/int(vals[m]['wrapped']))
            r['speedup']=vals['hybrid']['encode']/r['encode']
            r['frontier']=not any(int(q['wrapped'])<=int(r['wrapped']) and q['encode']<=r['encode']
                                  and (q['encode']<r['encode'] or int(q['wrapped'])<int(r['wrapped']))
                                  for q in rr if q['calls']==r['calls'])
    save(OUT/'summary.csv',summary)
    save(OUT/'ablation.csv',[r for r in summary if float(r['percent'])==1])
    return summary


def derived():
    rows=read('events')
    diag=[]
    selection=[]
    for (name,),rr in groups(rows,'corpus').items():
        if name=='excluded':
            continue
        by=groups(rr,'method')
        for (method,),sub in by.items():
            if method not in ('scalar','fast','short','oracle'):
                continue
            oracle=by['oracle',]
            selection.append(dict(corpus=name,method=method,
                matches=sum(a['kind']==b['kind'] for a,b in zip(sub,oracle)),
                events=len(sub),missed_bytes=sum(int(a['charge'])-int(b['charge']) for a,b in zip(sub,oracle)),
                feature_s=sum(float(a['selector_s']) for a in sub)))
        for s,t,h,b,a in zip(*(by[k,] for k in ('scalar-hybrid','tree-greedy','hybrid','clusters','fast')),strict=True):
            diag.append(dict(**s,tree_charge=t['charge'],tree_scales=t.get('scales') or 0,
                topology=t.get('tree') or 0,tree_angles=t.get('angles') or 0,
                tree_width=t['wx'],tree_gain=int(s['charge'])-int(t['charge']),
                hybrid_gain=int(s['charge'])-int(h['charge']),cluster_charge=b['charge'],fast_charge=a['charge']))
    save(OUT/'diagnostics.csv',diag)
    save(OUT/'selector.csv',selection)
    return diag


def plots(summary,diag):
    def finish(fig,name,title,rows):
        fig.suptitle(title,fontsize=15,fontweight='bold')
        save(F/(name+'.csv'),rows)
        fig.savefig(F/(name+'.png'),dpi=160)
        path=F/(name+'.svg')
        fig.savefig(path,metadata={'Date':None})
        path.write_text('\n'.join(line.rstrip() for line in path.read_text(encoding='utf8').splitlines())+'\n',encoding='utf8')
        plt.close(fig)

    ordinary=[r for r in summary if r['corpus']=='ordinary' and float(r['percent'])==1]
    def bars(name,title,rows,key,label,unit):
        fig,ax=plt.subplots(figsize=(9,max(4,1.1+.31*len(rows))),layout='constrained')
        v=[float(r[key]) for r in rows]
        ax.barh([r[label] for r in rows],v,color=[orange if z<0 else blue for z in v])
        ax.invert_yaxis()
        ax.set_xlabel(unit)
        ax.grid(axis='x',alpha=.18)
        if key=='gain':
            ax.axvline(10,ls='--',color=green)
        finish(fig,name,title,rows)

    def use(names):
        return [r for r in ordinary if r['method'] in names.split()]
    shortlist=use('scalar-hybrid hybrid matched combined refined refined-scalar')
    bars('01_gain','Ordinary events at 1%',use('hybrid zero affine clusters linear neighbor discrete shuffle-64 fast portfolio matched combined refined refined-scalar'),
         'gain','method','Wrapped savings versus frozen scalar (%)')
    bars('02_excluded','Stress events excluding the near category',
         [r for r in summary if r['corpus']=='excluded'],'gain','method','Wrapped savings versus frozen scalar (%)')
    factorial=[r for r in diag if r['corpus']=='factorial']
    fig,axes=plt.subplots(1,3,figsize=(12,4.5),layout='constrained')
    for ax,(n,), in zip(axes,groups(factorial,'n')):
        sub=[r for r in factorial if r['n']==n]
        grid=np.array([int(r['hybrid_gain']) for r in sub]).reshape(3,4)
        ax.imshow(grid,cmap='Blues',aspect='auto',vmin=0,vmax=max(int(r['hybrid_gain']) for r in factorial))
        ax.set_xticks(range(4),['0','1e−18','.019','10⁴'])
        ax.set_yticks(range(3),['1','.01','1e−6'])
        ax.set(title='n = '+n,xlabel='Mass squared',ylabel='Slope scale')
        for (i,j),z in np.ndenumerate(grid):
            ax.text(j,i,z,ha='center',va='center',color='white' if int(z)>55 else '#18344c')
    finish(fig,'03_factorial','Frozen hybrid savings in bare bytes per event',factorial)
    fig,ax=plt.subplots(figsize=(8,4.8),layout='constrained')
    for (label,),sub in groups(diag,'corpus').items():
        ax.scatter([float(r['alpha']) for r in sub],[int(r['hybrid_gain']) for r in sub],alpha=.6,label=label)
    ax.legend()
    ax.set(xlabel='Mean angular fraction over positive references',ylabel='Bare bytes saved per event')
    finish(fig,'04_alpha','Angular contribution and frozen hybrid gain',diag)
    mult=[]
    for (n,),rr in sorted(groups(diag,'n').items(),key=lambda x:int(x[0][0])):
        mult.append(dict(n=n,value=100*(1-sum(int(r['fast_charge']) for r in rr)/sum(int(r['charge']) for r in rr))))
    bars('05_n','All development events by multiplicity',mult,'value','n','Record savings versus frozen scalar (%)')
    fig,ax=plt.subplots(figsize=(9,5),layout='constrained')
    offset=np.zeros(len(shortlist))
    for label,keys in [('Mass','mass_payload'),('Energy','energy'),('Slopes','angles xbytes ybytes'),
                       ('Other','')]:
        y=[sum(int(r.get(k) or 0) for k in keys.split()) for r in shortlist] if keys else [int(r['inner'])-v for r,v in zip(shortlist,offset)]
        ax.bar([r['method'] for r in shortlist],y,bottom=offset,label=label)
        offset+=y
    ax.legend(ncol=4,loc='upper center',bbox_to_anchor=(.5,-.08))
    ax.set_ylabel('Bytes including stream headers')
    finish(fig,'06_overhead','Ordinary inner file at 1%',shortlist)
    bars('07_cluster','Tree and cluster costs at 1%',use('tree-greedy tree-uniform grid radius forest hierarchy clusters combined'),'wrapped','method','Complete wrapped bytes')
    bars('08_layout','Block transformations at 1%',[r for r in ordinary if r['method'].split('-')[0] in ('row','columns','planes','rle','shuffle')],'wrapped','method','Complete wrapped bytes')
    bars('09_choice','Selection policies at 1%',use('hybrid scalar entropy block whole portfolio combined'),'wrapped','method','Complete wrapped bytes')
    fig,ax=plt.subplots(figsize=(9,5),layout='constrained')
    labels=[r['method'] for r in shortlist]
    y=[float(r['generation']) for r in shortlist]
    ax.bar(labels,y,label='Candidate work')
    ax.bar(labels,[float(r['encode'])-t for t,r in zip(y,shortlist)],bottom=y,label='Other incl. final check')
    ax.legend()
    ax.set_ylabel('Seconds per file')
    finish(fig,'10_runtime','Ordinary isolated encoding at 1%',shortlist)
    profile=[]
    for (name,mode),rr in groups(read('profiling'),'corpus','mode').items():
        profile.append(dict(label=name+' / '+mode,seconds=median(float(r['seconds']) for r in rr[1:])))
    bars('11_cache','Four checks per event including a single-particle edit',profile,'seconds','label','Median seconds')
    fig,ax=plt.subplots(figsize=(8,5),layout='constrained')
    for i,r in enumerate(shortlist):
        ax.scatter(r['encode'],int(r['wrapped']),s=95,marker=['o','s','+','x','D','^'][i],label=r['method'])
    frontier=sorted((r['encode'],int(r['wrapped'])) for r in shortlist if r['frontier'])
    ax.plot(*zip(*frontier),ls='--',color=green)
    ax.set(xlabel='Median seconds',ylabel='Wrapped bytes')
    ax.legend()
    finish(fig,'12_pareto','Ordinary size and runtime at 1%',shortlist)
    bars('13_ablation','All ordinary development methods at 1%',ordinary,'gain','method','Wrapped savings versus frozen scalar (%)')
    data=[dict(**r,label=r['percent']+'% / '+r['method'],fraction=100*float(r['max_relative'])/float(r['percent']))
          for r in summary if r['corpus']=='ordinary' and r['calls']==4]
    bars('14_error','Maximum exact cross errors',data,'fraction','label','Fraction of allowed tolerance')


if __name__=='__main__':
    plots(summaries(),derived())
