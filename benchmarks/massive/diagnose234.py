"""Mechanistic diagnostics on stored, independently verified files."""
from dev234 import *
from physcompress import experimental as x
from physcompress.geometry import mst, root_paths, directions, angular_residuals
from physcompress import codec_e2 as geo, codec as c
from itertools import combinations


def entropy(values):
    return sum(v/len(values)*math.log2(len(values)/v) for v in Counter(values).values())


def widths(frame):
    r=c.Reader(frame)
    _,_,_,length=r.fields(v4.FRAME)
    kind,n=r.fields(c.EVENT)
    if not kind:
        return [0]*3
    flags=r.take(1)[0]
    m=n
    if flags&2:
        m,=r.fields(c.COUNT)
        r.take((n*(m-1).bit_length()+7)//8)
    if kind==2:
        r.take(((m-1)*(m-1).bit_length()+7)//8)
    out=[]
    for axis,k in enumerate((n,m,m)):
        ww=geo._widths_decode(r,k)
        q=[w for w in ww if w!=geo.ESC]
        out.append(sum(q)/max(1,len(q)))
        if axis and flags&1:
            r.take(1 if flags&(2<<axis) else len(q))
        r.take((sum(q)+7)//8+8*(k-len(q)))
    return out


def describe(e):
    src=x.prepare(e)
    ratios=[]
    distances=[]
    for i,j in x.pairs(e):
        a,b,d=x.terms(src[i],src[j])
        ref=a+b+d
        distances.append(math.dist(e[i][1:3],e[j][1:3]))
        if ref:
            ratios.append(tuple(float(z/ref) for z in (a,b,d,abs(a-b+d),abs(a+b-d))))
    xy,ids=directions([p[:3] for p in e],True)
    parents=mst(xy)
    paths=root_paths(parents)
    residual=angular_residuals(xy,parents)
    lengths=[sum(math.dist(xy[j],xy[parents[j]]) for j in path) for path in paths]
    def ent(points):
        return entropy([round(float(v)*512) for p in points for v in p])
    q,xx,yy,mu=zip(*e)
    pos=[m for m in mu if m]
    def mean(v):
        return sum(v)/len(v)
    fractions=list(map(mean,zip(*ratios))) if ratios else [0]*5
    du,dx,dy,f=x.sensitivity(e)
    return dict(n=len(e),xrange=max(xx)-min(xx),yrange=max(yy)-min(yy),qrange=max(q)/min(q),
                murange=max(pos)/min(pos) if pos else 0,nearest=min(distances),typical=median(distances),
                alpha=fractions[0],beta=fractions[1],gamma=fractions[2],left=fractions[3],right=fractions[4],
                max_du=du,max_dx=dx,max_dy=dy,zero=len(distances)-len(ratios),
                depth=max(map(len,paths)),path=mean(lengths),residual_H=ent(residual),absolute_H=ent(xy))


def diagnostic():
    log=[]
    profiles=[]
    sizes=[]
    for name in SEEDS:
        rows=list(sample(name))
        features=[]
        for i,(cat,mu,e) in enumerate(rows):
            t=clock()
            flag=x.features(e)
            elapsed=clock()-t
            features.append(dict(corpus=name,event=i,category=cat,mass_class=mu,flag=flag,selector_s=elapsed,**describe(e)))
        for path in sorted(TMP.glob(name+'_1.0_*.bin')):
            method=path.stem.split('_',2)[-1]
            blob=path.read_bytes()
            data=v4.unwrap(blob)
            out,masks,records,version=x.decode(blob)
            offset=c.HEADER.size
            for base,r,e,b,mask in zip(features,records,dataset(name),out,masks,strict=True):
                sec=r['sections']
                length=sum(sec.values())
                row=dict(**base,method=method,kind=r['kind'],charge=length,escapes=len(mask or ()),**sec)
                if version==4:
                    frame=data[offset:offset+length]
                    row['wq'],row['wx'],row['wy']=widths(frame)
                    offset+=length
                if method in ('hybrid','scalar-hybrid','oracle','fast','scalar','short','tree-greedy','clusters','affine'):
                    verdict=verify([e],[b],Guarantees(),[mask])
                    if not verdict.accepted:
                        raise ArithmeticError(path)
                    row['error']=float(verdict.max_relative)
                    row['dx']=float(verdict.max_x)
                log.append(row)
        events=dataset(name)
        decoded=x.decode((TMP/f'{name}_1.0_fast.bin').read_bytes())[0]
        for rep in range(4):
            for mode in ('fraction','cached'):
                t=clock()
                caches=[x.Cache(e,Guarantees()) for e in events] if mode=='cached' else []
                for i,(e,b) in enumerate(zip(events,decoded)):
                    alt=list(b)
                    alt[0]=e[0]
                    for test in (b,b,tuple(alt),b):
                        if mode=='cached':
                            ok=caches[i].accept(test)
                        else:
                            ok=verify([e],[test]).accepted
                        sizes.append(ok)
                profiles.append(dict(corpus=name,rep=rep,mode=mode,seconds=clock()-t,checks=4*len(events)))
                if mode=='cached':
                    mid=len(sizes)//2
                    if sizes[:mid]!=sizes[mid:]:
                        raise ArithmeticError("cache mismatch")
                    sizes.clear()
    save(OUT/'events.csv',log)
    save(OUT/'profiling.csv',profiles)


if __name__=='__main__':
    diagnostic()
