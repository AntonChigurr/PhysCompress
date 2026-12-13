"""One exposed prefix only. Run from repository root."""
from pathlib import Path
from dataclasses import asdict
from collections import Counter,defaultdict
from contextlib import closing
import csv,sys,json,time,hashlib,os
from studio.stream import Persistent,windows
from studio.models import Scope
from studio.services import digest
from physcompress.atlas.mixed_encode import encode,VARIANTS
from physcompress.atlas.mixed_audit import audit
from physcompress.atlas.mxb import TOKEN,TOLS,flat
out=Path('results/e3_2_b')
tmp=Path('tmp/b')
path=next(Path('tmp/e241').glob('800*.root'))
clock=time.perf_counter
def save(name,rows):
    with (out/name).open('w',newline='',encoding='utf8') as f:
        w=csv.DictWriter(f,list(dict.fromkeys(k for r in rows for k in r)),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)

def tick(*args): pass

def trial(native,variant,tol,contract,detail=False):
    start=clock()
    times=Counter()
    def source():
        iterator=windows(path,Scope(count=1000),tick)
        while True:
            t=clock()
            block=next(iterator,None)
            times['ingest_s']+=clock()-t
            if block is None:
                break
            yield block[0]
    b,account,timing,promotions=encode(source(),1000,tol,tick,native,variant,contract)
    times.update(timing)
    events,objects=[],[]
    def visit(e,f,kind):
        events.append(dict(entry=e.entry,run=e.run,lumi=e.lumi,event=e.number,objects=len(f.codes),
            escaped=sum(map(bool,f.codes)),scope=kind,counts=str(e.counts)))
        for i,((k,r),code) in enumerate(zip(flat(e),f.codes)):
            objects.append(dict(entry=e.entry,ordinal=i,collection=k,index=i-sum(e.counts[:k]),
                reason=code,derived=int(k==1),mass_MeV='' if k==1 else float(r[3]),
                mass_le='' if k==1 else r[3:].tobytes().hex()))
    diag=defaultdict(list) if detail else None
    t=clock()
    stats=audit(b,source(),tick,native,visit if detail else None,diag)
    times['readback_s']=clock()-t
    times['wall_s']=clock()-start
    assert digest(path)==TOKEN and stats['objects']==6709 and stats['derived']==80 and stats['signed_objects']==459
    assert stats['pairs']==stats['SS']+stats['SE']+stats['EE'] and stats['max_compression_mu']==0
    assert sum(account.values())==len(b)
    key=f'{variant}-{tol}-{contract}'
    (tmp/(key+'.mxb')).write_bytes(b)
    if detail:
        save('objects.csv',objects)
        save('events.csv',events)
        for k,values in diag.items():
            save('logs/'+k+'.csv',[{k:v} for v in values])
    (out/'logs'/(key+'.json')).write_text(json.dumps(dict(promotions=promotions,stats=stats,account=account),indent=1)+'\n')
    row=dict(variant=variant,tol=tol,contract=contract,bytes=len(b),bare=len(b)-4-account['wrapper_delta'],
             native_bytes=6709*16-80*4,sha=hashlib.sha256(b).hexdigest(),attempts=len(promotions),**stats,**times)
    row.update({'bytes_'+k:v for k,v in account.items()})
    print(key,len(b),stats['whole'],stats['mixed'],stats['canonical'],round(times['wall_s'],3),flush=True)
    return row

def main():
    assert digest(path)==TOKEN
    rows=[]
    with closing(Persistent(dict(memory=1024,temp='tmp',threads=4),tick)) as native:
        for variant in VARIANTS:
            rows.append(trial(native,variant,'1','strict',variant=='combined'))
            save('ablation.csv',rows)
        for tol in TOLS:
            if tol!='1':
                for v in ['combined','plain']:
                    rows.append(trial(native,v,tol,'strict'))
            choices=[r for r in rows if r['tol']==tol and r['contract']=='strict' and r['variant'] in ('combined','plain')]
            best=min(choices,key=lambda r:r['bytes'])
            rows.append(dict(best,variant='portfolio',winner=best['variant'],wall_s=sum(r['wall_s'] for r in choices)))
            save('ablation.csv',rows)
        for mode in ('absolute','selected'):
            rows.append(trial(native,'combined','1',mode))
        save('ablation.csv',rows)
if __name__=='__main__':
    main()
