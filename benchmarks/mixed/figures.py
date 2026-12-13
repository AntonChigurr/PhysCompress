"""Every figure is backed by measured rows. Re-run after jobs.py."""
import csv,math,statistics
from pathlib import Path
from collections import Counter
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
out=Path('results/e3_2_b')
def read(name):
    with (out/(name+'.csv')).open() as f:
        return list(csv.DictReader(f))
a=read('ablation')
ab={r['variant']:r for r in a if r['tol']=='1' and r['contract']=='strict'}
o=read('objects')
j=read('summary')
def med(k,field):
    return statistics.median(float(r[field]) for r in j if r['method']==k and int(r['rep'])>0 and r['tol']=='1')
def chart(name,title,unit,values,dist=False):
    fig,ax=plt.subplots(figsize=(9,4.6))
    if dist:
        counts,bins=np.histogram(values,36)
        rows=[dict(left=l,right=r,count=int(c)) for l,r,c in zip(bins,bins[1:],counts)]
        ax.stairs(counts,bins,fill=True,color='#177c80')
        ax.set_xlabel(unit)
        ax.set_ylabel('Count')
    else:
        rows=[dict(category=k,value=float(v),unit=unit) for k,v in values.items()]
        vs=[r['value'] for r in rows]
        bars=ax.barh(list(values),vs,color=['#385978']*(len(vs)-1)+['#008278'],height=.66)
        ax.invert_yaxis()
        ax.bar_label(bars,fmt='%.6g',padding=4)
        ax.set_xlim(0,max(vs)*1.2)
        ax.set_xlabel(unit)
    ax.grid(axis='x',alpha=.2)
    ax.spines[['top','right','left']].set_visible(False)
    ax.set_axisbelow(True)
    ax.set_title(title,loc='left',weight='bold',pad=12)
    fig.tight_layout()
    path=out/'figures'/name
    with path.with_suffix('.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,rows[0],lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
    for ext in ('.png','.svg'):
        p=path.with_suffix(ext)
        fig.savefig(p,dpi=150)
        if ext=='.svg':
            p.write_text('\n'.join(x.rstrip() for x in p.read_text(encoding='utf8').splitlines())+'\n',encoding='utf8',newline='\n')
    plt.close(fig)

c=ab['combined']
chart('01_fallback','Whole-event fallback • 1%','Events',{'PCS1':med('px_fast','lossless'),'Muon policy':ab['muon']['whole'],'Individual escapes':ab['escape']['whole'],'Combined':c['whole']})
chart('02_causes','Source exceptions and final promotions','Objects',{'Missing muon field':sum(x['derived']=='1' for x in o),'Signed jets':sum(x['reason']=='1' for x in o),
    **{k+' promoted':sum(x['reason']=='4' and x['collection']==str(i) for x in o) for i,k in enumerate(['Electrons','Muons','Photons','Jets'])}})
chart('03_muon','Derived mass policy • all muons','Objects',{'Derived':c['derived'],'Escaped':sum(x['derived']=='1' and x['reason']!='0' for x in o),'Canonical':sum(x['derived']=='1' and x['reason']=='0' for x in o)})
chart('04_jets','Negative jet source words','Signed mass (MeV)',[float(x['mass_MeV']) for x in o if x['mass_MeV'] and float(x['mass_MeV'])<0],True)
chart('05_cross','Cross terms in signed events • all observed terms positive','log10(C / GeV²)',[math.log10(float(x['cross'])) for x in read('logs/signed_pairs')],True)
chart('06_condition','Signed subsets through eight objects • moving endpoints','1 − |M²| / sum of absolute contributions',[1-float(x['ratio']) for x in read('logs/ratio')],True)
chart('07_bytes','Complete containers • 1%','Bytes',{'PCS1 PX5':med('px_fast','bytes'),'PCS1 shuffle':med('shuffle','bytes'),'MXB1 lossless':ab['lossless']['bytes'],'MXB1 strict':c['bytes']})
chart('08_mass','Native mass serialization • same whole-event policy','Complete bytes',{'Dual mass':ab['base']['bytes'],'Source words':ab['mass']['bytes']})
chart('09_escapes','MXB1 bare lane sizes • 1%','Bytes',{k:c['bytes_'+k] for k in ('bitmap','reasons','escape_xyz','native_mass','coordinates','met')})
chart('10_certificates','Universal relative scope • 1%','Events',{k:c[k] for k in ('causal','signed_exact','signed_enum','signed_reserve')})
chart('11_tolerance','Strict portfolio • verified outputs','Complete bytes',{x['tol']+'%':x['bytes'] for x in a if x['variant']=='portfolio'})
chart('12_observables','Selection changes and pair shifts • 1%','Count',{'pt25 migrations':sum(int(x['into'])+int(x['out']) for x in read('migration') if x['variant']=='combined'),'Signed event pairs with >0.5% cross shift':sum(float(x['relative'])>.005 for x in read('logs/signed_pairs'))})
chart('13_latency','Full Studio worker • median of three','Seconds',{k:med(k,'seconds') for k in ['shuffle','px_fast','mxb1']})
fig,(ax,latency)=plt.subplots(1,2,figsize=(11,5.6),sharey=True)
rows=[dict(method=k,seconds=float(r['wall_s']),bytes=int(r['bytes'])) for k,r in ab.items()]
for axis,field,unit,color in ((ax,'bytes','Complete bytes','#385978'),(latency,'seconds','In-process seconds','#008278')):
    values=[r[field] for r in rows]
    bars=axis.barh(list(ab),values,color=color,height=.63)
    axis.bar_label(bars,fmt='%.6g' if field=='bytes' else '%.2f',padding=3)
    axis.set_xlim(0,max(values)*1.27)
    axis.set_xlabel(unit)
    axis.spines[['top','right','left']].set_visible(False)
ax.invert_yaxis()
fig.suptitle('Ablation • exploratory passes at 1% including portfolio search',weight='bold')
fig.tight_layout()
p=out/'figures/14_ablation'
with p.with_suffix('.csv').open('w',newline='') as f:
    w=csv.DictWriter(f,rows[0],lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
for ext in ('.png','.svg'):
    f=p.with_suffix(ext)
    fig.savefig(f,dpi=150)
    if ext=='.svg':
        f.write_text('\n'.join(x.rstrip() for x in f.read_text(encoding='utf8').splitlines())+'\n',encoding='utf8',newline='\n')
