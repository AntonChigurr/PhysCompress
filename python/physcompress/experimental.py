"""Experimental PX5. All heuristic choices end in exact verification."""
import math
import struct
import zlib
from fractions import Fraction as F
from collections import Counter
from statistics import median
from itertools import combinations, groupby
from time import perf_counter

from . import codec_v4 as v4
from .codec import Reader, pack, unpack, seal, zstd_wrap
from .verify_massive import canonical, verify, Guarantees
from .geometry import mst
from .massive_hybrid import encode as baseline

D = struct.Struct("<d")
HEAD = struct.Struct("<3sBH")
ORIGINS = ("zero","box","median","anchor","dyadic","grid","radius","forest","hierarchy","shared")
ENERGY = ("log","linear","offset","neighbor","group")
LAYOUT = ("row","columns","shuffle","planes","rle")


def require(cond):
    if not cond:
        raise ValueError("invalid PX5 stream")


def var(n):
    require(0<=n<2**28)
    return bytes([128+n%128])+var(n>>7) if n>=128 else bytes([n])


def byte(r):
    return r.take(1)[0]


def number(r):
    n=0
    for i in range(4):
        b=byte(r)
        n|=(b&127)<<(7*i)
        if b<128:
            require(not i or b)
            return n
    raise ValueError("oversized integer")


def zig(x):
    return 2*x if x>=0 else -2*x-1


def unzig(x):
    return (x>>1)^-(x&1)


def pairs(e):
    return combinations(range(len(e)),2)


def prepare(e):
    return [(F(q),F(x),F(y),F(mu)/F(q)) for q,x,y,mu in e]


def terms(a,b):
    q,x,y,m=a
    r,u,v,n=b
    return q*r*((x-u)**2+(y-v)**2),m*r,n*q


class Cache:
    """Only reuse accepted states. Never reuse a failed pair test as a pass."""
    def __init__(self,event,g):
        self.e=event
        self.g=g
        self.src=prepare(event)
        self.refs={}
        self.good=None
        self.memo={}

    def accept(self,out):
        if len(out)!=len(self.e):
            return False
        try:
            out=canonical(out)
        except ValueError:
            return False
        key=b''.join(struct.pack('<4d',*p) for p in out)
        if key in self.memo:
            return self.memo[key]
        changed={i for i,p in enumerate(out) if self.good is None or self.good[i]!=p}
        new=prepare(out)
        for i in changed:
            a,b=self.src[i],new[i]
            if (self.e[i][3]!=out[i][3] or max(a[0]/b[0],b[0]/a[0])>self.g.energy_factor
                or abs(a[1]-b[1])>self.g.x_cap or abs(a[2]-b[2])>self.g.y_cap):
                return False
        for i,j in pairs(out):
            if i not in changed and j not in changed:
                continue
            if (i,j) not in self.refs:
                self.refs[i,j]=sum(terms(self.src[i],self.src[j]))
            ref=self.refs[i,j]
            if abs(sum(terms(new[i],new[j]))-ref)>self.g.epsilon*ref:
                self.memo[key]=False
                return False
        self.memo[key]=True
        self.good=out
        return True


def groups(xy,mode):
    n=len(xy)
    if mode<5:
        return [0]*n
    if mode in (5,9):
        labels=[(math.floor(x*8),math.floor(y*8)) if mode==5 else (x,y) for x,y in xy]
    elif mode==6:
        centers=[]
        labels=[]
        for p in xy:
            j=next((k for k,c in enumerate(centers) if math.dist(c,p)<.08),len(centers))
            if j==len(centers):
                centers.append(p)
            labels.append(j)
    else:
        labels=list(range(n))
        if mode==7:
            edges=sorted((math.dist(xy[i],xy[j]),i,j) for i,j in enumerate(mst(xy)) if j>=0)
        else:
            edges=sorted((math.dist(xy[i],xy[j]),i,j) for i,j in pairs(xy))
        for d,i,j in edges:
            if d>.08:
                break
            a,b=labels[i],labels[j]
            if a!=b and (mode==7 or labels.count(a)+labels.count(b)<=16):
                labels=[a if k==b else k for k in labels]
    ids={v:i for i,v in enumerate(dict.fromkeys(labels))}
    return [ids[v] for v in labels]


def centers(xy,ids,mode):
    if not mode:
        return [(0.,0.)]
    def origin(v):
        m=min(v)/2+max(v)/2
        return median(v) if mode==2 else v[0] if mode==3 else round(m*64)/64 if mode==4 else m
    return [tuple(origin(v) for v in zip(*(p for i,p in enumerate(xy) if ids[i]==k)))
            for k in range(max(ids)+1)]


def masses(e):
    mu=[p[3] for p in e]
    if not any(mu):
        return 0,b''
    if len(set(mu))==1:
        return 1,D.pack(mu[0])
    return 2,b''.join(map(D.pack,mu))


def record(e,k,mode=0,pred=0,shared=False):
    n=len(e)
    tag,mass=masses(e)
    xy=[p[1:3] for p in e]
    ids=groups(xy,mode)
    org=centers(xy,ids,mode)
    extra=bytearray()
    if mode>=5:
        extra.extend(var(len(org)))
        extra.extend(pack(ids,[(len(org)-1).bit_length()]*n))
    if mode:
        for x,y in org:
            extra.extend(struct.pack("<dd",x,y))
    logs=[math.log2(p[0]) for p in e]
    base=math.ceil(max(logs)) if pred==1 else math.floor(min(logs)) if pred==2 else 0
    if pred in (1,2):
        extra.extend(struct.pack("<h",base))
    codes=[[],[],[]]
    escapes=[]
    last={}
    for i,(q,x,y,_) in enumerate(e):
        key=ids[i] if pred==4 else 0
        v=round(math.ldexp(q,k[0]-base)) if pred==1 else round((logs[i]-base)*2**k[0])
        delta=v-last.get(key,0) if pred>=3 else v
        ox,oy=org[ids[i]]
        for a,z in enumerate((delta,round((x-ox)*2**k[1]),round((y-oy)*2**k[2]))):
            if zig(z).bit_length()>32 or (a==0 and pred==1 and v<=0):
                escapes.append((3*i+a,e[i][a]))
                z=0
            codes[a].append(zig(z))
        last[key]=v
    widths=[max(col).bit_length() for col in codes]
    if shared:
        widths[1:]=[max(widths[1:])]*2
    simple=(not mode and not pred and not escapes and k[1]==k[2] and
            6<=k[0]<=13 and 9<=k[1]<=24 and all(w<=b+2+(2 if a==0 else 0)
            for a,(w,b) in enumerate(zip(widths,k))))
    meta=var(n*4+tag)
    if simple:
        shifted=[zig(unzig(z)-(3<<k[0])) for z in codes[0]]
        widths=[k[0]+3,k[1]+1,k[2]+1]
        simple=max(shifted)<1<<widths[0] and all(max(codes[a])<1<<widths[a] for a in (1,2))
        if simple:
            codes[0]=shifted
        else:
            widths=[max(col).bit_length() for col in codes]
    if simple:
        meta+=bytes([(k[0]-6)*16+k[1]-9])
    else:
        meta+=bytes([128+mode,pred,*k,*widths])+extra+var(len(escapes))
    esc=b''.join(var(i)+D.pack(v) for i,v in escapes)
    return meta,mass,esc,codes,widths


def raw(e):
    return var(len(e)*4+3),b''.join(D.pack(p[3]) for p in e),b''.join(
        struct.pack('<ddd',*p[:3]) for p in e),[[],[],[]],[0]*3


def payload(rec):
    return [pack(col,[w]*len(col)) for col,w in zip(rec[3],rec[4])]


def parts(rec):
    return [*rec[:3],*payload(rec)]


def parse(r):
    n,tag=divmod(number(r),4)
    require(0<=n<=256)
    if tag==3:
        return n,tag,0,0,[],[0]*3,[],[],0,0
    require(n>0)
    t=byte(r)
    ids=[0]*n
    org=[(0.,0.)]
    count=base=mode=pred=0
    if t<128:
        k=[6+t//16,9+t%16,9+t%16]
        widths=[k[0]+3,k[1]+1,k[2]+1]
        base=3
    else:
        mode=t-128
        pred=byte(r)
        k=list(r.take(3))
        widths=list(r.take(3))
        require(mode<len(ORIGINS) and pred<len(ENERGY) and max(k)<=48 and max(widths)<=32)
        m=1
        if mode>=5:
            m=number(r)
            require(1<=m<=n)
            w=(m-1).bit_length()
            ids=unpack(r.take((w*n+7)//8),[w]*n)
            require(set(ids)==set(range(m)))
        if mode:
            org=[struct.unpack('<dd',r.take(16)) for _ in range(m)]
            require(all(math.isfinite(x) for p in org for x in p))
        if pred in (1,2):
            base,=struct.unpack('<h',r.take(2))
            require(-1074<=base<=1024)
        count=number(r)
        require(count<=3*n)
    return n,tag,mode,pred,k,widths,ids,org,base,count


def restore(desc,streams):
    n,tag,mode,pred,k,widths,ids,org,base,count=desc
    mass,esc,*axes=streams
    mu=[mass.fields(D)[0] for _ in range(n)] if tag>=2 else [mass.fields(D)[0] if tag else 0.]*n
    if tag==3:
        return canonical([(*struct.unpack('<ddd',esc.take(24)),m) for m in mu]),None,'raw'
    exact={}
    for _ in range(count):
        z=number(esc)
        require(z<3*n and z not in exact)
        exact[z]=esc.fields(D)[0]
    values=[unpack(a.take((n*w+7)//8),[w]*n) for a,w in zip(axes,widths)]
    out=[]
    last={}
    for i,m in enumerate(mu):
        q,x,y=(unzig(col[i]) for col in values)
        key=ids[i] if pred==4 else 0
        if pred>=3:
            q+=last.get(key,0)
        last[key]=q
        ox,oy=org[ids[i]]
        if 3*i in exact:
            q=exact[3*i]
        elif pred==1:
            q=math.ldexp(float(q),base-k[0])
        else:
            q=2.**(base+q/2**k[0])
        out.append((q,exact.get(3*i+1,ox+x/2**k[1]),exact.get(3*i+2,oy+y/2**k[2]),m))
    return canonical(out),[divmod(i,3) for i in exact],ORIGINS[mode]+'/'+ENERGY[pred]


def trial(rec):
    streams=list(map(Reader,parts(rec)))
    return restore(parse(streams[0]),streams[1:])[0]


def transpose(data,layout,inverse=False):
    if layout==2:
        if not inverse:
            return b''.join(data[i::8] for i in range(8))
        result=bytearray(len(data))
        start=0
        for i in range(8):
            n=len(result[i::8])
            result[i::8]=data[start:start+n]
            start+=n
        return bytes(result)
    if layout==3:
        import numpy as np
        shape=(8,-1) if inverse else (-1,8)
        return np.packbits(np.unpackbits(np.frombuffer(data,dtype='u1')).reshape(shape).T).tobytes() if data else b''
    return data


def block(records,layout):
    rows=list(map(parts,records))
    if layout==0:
        return b''.join(map(b''.join,rows))
    cols=[transpose(b''.join(col),layout) for col in zip(*rows)]
    if layout==4:
        cols[0]=b''.join(var(len(list(g)))+bytes([v]) for v,g in groupby(cols[0]))
    return b''.join(var(len(c))+c for c in cols)


def assemble(records,layout=1,size=64):
    require(size in (16,64,256))
    data=HEAD.pack(b'PX5',layout+8*(16,64,256).index(size),len(records))
    for i in range(0,len(records),size):
        group=records[i:i+size]
        if layout==5:
            options=[bytes([j])+block(group,j) for j in range(5)]
            data+=min(options,key=lambda b:len(zstd_wrap(b)))
        else:
            data+=block(group,layout)
    return seal(data)


def decode(blob):
    data=v4.unwrap(blob)
    if not data.startswith(b'PX5'):
        return v4.decode(blob)
    require(len(data)>=10 and zlib.crc32(data[:-4])==int.from_bytes(data[-4:],'little'))
    r=Reader(data[:-4])
    _,flag,total=r.fields(HEAD)
    require(flag//8<3 and flag%8<=5)
    size=(16,64,256)[flag//8]
    events,masks,records=[],[],[]
    remaining=v4.MAX_PARTICLES
    for start in range(0,total,size):
        begin=r.pos
        layout=byte(r) if flag%8==5 else flag%8
        require(layout<=4)
        readers=[r]*6
        overhead=r.pos-begin
        adjustment=0
        if layout:
            readers=[]
            for j in range(6):
                t=r.pos
                length=number(r)
                overhead+=r.pos-t
                col=transpose(bytes(r.take(length)),layout,True)
                if layout==4 and j==0:
                    src=Reader(col)
                    result=bytearray()
                    while src.pos<len(col):
                        run=number(src)
                        require(0<run<=65536-len(result))
                        result.extend(bytes([byte(src)])*run)
                    adjustment=len(col)-len(result)
                    col=result
                readers.append(Reader(col))
        for j in range(min(size,total-start)):
            before=[a.pos for a in readers]
            desc=parse(readers[0])
            require(desc[0]<=remaining)
            remaining-=desc[0]
            try:
                e,mask,kind=restore(desc,readers[1:])
            except OverflowError as exc:
                raise ValueError("energy overflow") from exc
            if layout:
                lengths=[a.pos-b for a,b in zip(readers,before)]
            else:
                n,tag,_,_,_,widths,*_=desc
                tail=[n*8 if tag>=2 else tag*8, *[(w*n+7)//8 for w in widths]]
                meta=Reader(r.data[before[0]:])
                parse(meta)
                lengths=[meta.pos,tail[0],r.pos-before[0]-meta.pos-sum(tail),*tail[1:]]
            sections=dict(zip(('metadata','mass_payload','esc_bytes','energy','xbytes','ybytes'),lengths))
            sections.update(block_header=overhead if not j else 0,rle_delta=adjustment if not j else 0)
            records.append(dict(kind=kind,sections=sections))
            events.append(e)
            masks.append(mask)
        if layout:
            require(all(a.pos==len(a.data) for a in readers))
    require(r.pos==len(data)-4)
    return tuple(events),masks,records,5

def sensitivity(e):
    du=dx=dy=weight=0.
    for i,j in pairs(e):
        q,x,y,m=e[i]
        r,u,v,n=e[j]
        a=q*r*((x-u)**2+(y-v)**2)
        b,c=m*r/q,n*q/r
        ref=a+b+c
        if ref:
            du=max(du,abs(a-b+c)/ref,abs(a+b-c)/ref)
            dx=max(dx,2*q*r*abs(x-u)/ref)
            dy=max(dy,2*q*r*abs(y-v)/ref)
            weight+=a/ref
    return du,dx,dy,weight/max(1,len(e)*(len(e)-1)//2)


def feasible(e,out,g):
    # Rejection-only heuristic. Floating decisions cannot authorize a record.
    eps=float(g.epsilon)
    for i,j in pairs(e):
        def cross(a,b):
            q,x,y,m=a
            r,u,v,n=b
            return q*r*((x-u)**2+(y-v)**2)+m*r/q+n*q/r
        ref=cross(e[i],e[j])
        if abs(cross(out[i],out[j])-ref)>eps*ref:
            return False
    return True


def plans(e,g,strategy):
    eps=float(g.epsilon)
    q=max(6,math.ceil(math.log2(.52/eps)))
    a=max(9,math.ceil(math.log2(1/eps)))
    if strategy in ('weighted','discrete'):
        du,dx,dy,f=sensitivity(e)
        w=[max(lo,min(40,math.ceil(math.log2(max(1,z/eps)))))
           for lo,z in zip((6,9,9),(du,dx,dy))]
        yield tuple(w)
        if strategy=='discrete':
            for i in range(3):
                v=w.copy()
                v[i]=max(6 if not i else 9,v[i]-2)
                yield tuple(v)
        if f<.25:
            yield q,9,9
    for i in (0,1,2,4,8,16,24):
        yield min(40,q+min(i,6)),min(40,a+i),min(40,a+i)


def features(e):
    if len(e)<2:
        return False
    xy=[p[1:3] for p in e]
    return (len(set(xy))<len(e) or
            max(max(z)-min(z) for z in zip(*xy))<.04 or
            (len(e)>=8 and min(math.dist(xy[i],xy[j]) for i,j in pairs(e))<.006))


def generate(e,g,style='scalar',strategy='bounded',pred=0,shared=False):
    e=canonical(e)
    require(len(e)<=256)
    if not e:
        return raw(e)
    if style in ORIGINS:
        modes=[ORIGINS.index(style)]
    elif style=='clusters':
        modes=[5,6,7,8,9]
    elif style=='affine':
        modes=[1,2,3,4]
    elif style=='oracle':
        modes=list(range(10))
    elif style=='short':
        modes=[0,1,6,9] if features(e) else [0,1]
    elif style=='fast':
        modes=[0,1,6,9] if features(e) else [0]
    else:
        require(style=='scalar')
        modes=[0]
    cache=Cache(e,g)
    best=raw(e)
    cost=sum(map(len,parts(best)))
    for mode in modes:
        try:
            for k in dict.fromkeys(plans(e,g,strategy)):
                rec=record(e,k,mode,pred,shared)
                size=sum(map(len,parts(rec)))
                if size>=cost:
                    continue
                out=trial(rec)
                if feasible(e,out,g) and cache.accept(out):
                    best,cost=rec,size
                    if strategy!='discrete':
                        break
        except (OverflowError,ZeroDivisionError):
            continue
    return best


def checked(blob,events,g):
    out,masks,_,_=decode(blob)
    if not verify(events,out,g,masks).accepted:
        raise ArithmeticError("final verification")
    return blob


def encode(events,g=Guarantees(),style='fast',strategy='bounded',pred=0,shared=False,
           layout=1,size=64,portfolio=False):
    t=perf_counter()
    records=[generate(e,g,style,strategy,pred,shared) for e in events]
    generation=perf_counter()-t
    start=perf_counter()
    def candidate(l):
        return zstd_wrap(assemble(records,l,size))
    if layout==6:
        def bits(b):
            return sum(v*math.log2(len(b)/v) for v in Counter(b).values())
        blob=zstd_wrap(min((assemble(records,l,size) for l in range(5)),key=bits))
    elif layout==7 or portfolio:
        blob=min((checked(candidate(l),events,g) for l in range(5)),key=len)
    else:
        blob=candidate(layout)
    if portfolio:
        scalar,_=baseline(events,g,"scalar-hybrid",True,32)
        blob=min(scalar,blob,key=len)
    choice=perf_counter()-start
    start=perf_counter()
    checked(blob,events,g)
    return blob,dict(generation=generation,selection=choice,final_check=perf_counter()-start)


def guarded(events,g,existing,proposal):
    """Compare two available files after independently validating each."""
    checked(existing,events,g)
    checked(proposal,events,g)
    return min(existing,proposal,key=len)
