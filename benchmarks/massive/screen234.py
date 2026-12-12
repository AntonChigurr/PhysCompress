"""Controlled ablations and standalone repetitions."""
from dev234 import *
from physcompress import experimental as x
from functools import partial


def screen():
    cases={m:dict(style=m,layout=0) for m in x.ORIGINS}
    cases.update({'shared-scale':dict(style='box',shared=True,layout=0),
                  'split-scale':dict(style='box',strategy='discrete',layout=0),
                  'cluster-predict':dict(style='radius',pred=4,layout=0)})
    cases.update({p:dict(pred=i,layout=0) for i,p in enumerate(x.ENERGY) if i})
    cases.update({p:dict(strategy=p,layout=0) for p in ['weighted','discrete']})
    cases.update({f'{label}-{n}':dict(layout=i,size=n)
                  for i,label in enumerate(x.LAYOUT) for n in (16,64,256)})
    cases.update({label:dict(layout=i) for i,label in enumerate(['block','entropy','whole'],5)})
    cases['portfolio']=dict(portfolio=True)
    cases.update({m:dict(style=m) for m in ('oracle','short','fast','scalar','affine','clusters')})
    log=[]
    for name in SEEDS:
        for method in ('scalar-global','scalar-local','scalar-shared','tree-uniform','tree-greedy','hybrid-convex'):
            if name!='ordinary' and method not in ('tree-greedy','tree-uniform'):
                continue
            log.extend(measure(name,TOLS[0],method,baseline(method),1))
            save(OUT/'screen.csv',log)
        for label,options in cases.items():
            if name!='ordinary' and label not in ('fast','scalar','oracle','short','affine','clusters','weighted','discrete','cluster-predict'):
                continue
            log.extend(measure(name,TOLS[0],label,partial(x.encode,**dict({'style':'scalar'},**options)),1))
            save(OUT/'screen.csv',log)


if __name__=='__main__':
    screen()
