"""MXB1, selected 80001 prefix. Independent of PCS1 and AT1 dispatch."""
import hashlib,struct,zlib,math
from fractions import Fraction
from collections import Counter
from dataclasses import dataclass
import numpy as np
import zstandard as zstd
from .. import experimental as px
from ..codec import Reader,seal,zstd_wrap
from ..verify_massive import Guarantees
from .ingest import check,Event,WIDTH
from .conversion import export

TOKEN='62ff0bb26a2190924c8f26dd8b9b0081d12ae399dc535bbc241354bb71ff85e9'
MU=105.6583715
POLICY=(b'80001/CollectionTree/Athena-24.0.21/ROOT-6.28.10/MeV/rad/'
        b'E:M:P:J/f32/pt-eta-phi-m/muon3:405a6a22c2374795/jet:signed/GeV2/v1')
DIGEST=hashlib.sha256(POLICY).digest()
MAGIC=b'MXB1'
HEAD=struct.Struct('<4s32s32sHBBBB')
BLOCK=struct.Struct('<BII')
ITEM=struct.Struct('<IIIQ4HI')
TOLS=('0.01','0.1','0.5','1','5')
SCOPES=('strict','absolute','selected')
LIMIT=16<<20
# escape code 0 = supported, 1 = signed, 2 = missing policy,
# 3 = whole-event policy, 4 = promoted, 5 = lossless control, 6 = undefined.
@dataclass
class Frame:
    event: Event
    codes: bytes
    points: tuple
    mask: object
    rows: list

def guarantees(tol):
    return Guarantees(Fraction(tol)/100)

def flat(e):
    return [(k,r) for k,group in enumerate(e.groups) for r in group]

def massword(m):
    return float((Fraction.from_float(float(m))/1000)**2)

def rearrange(data,width,layout,reverse=False):
    if not layout:
        return data
    typ='u1' if layout==2 else '<u4'
    n=width*4 if layout==2 else width
    a=np.frombuffer(data,typ)
    return (a.reshape(n,-1) if reverse else a.reshape(-1,n)).T.copy().tobytes()

def column(blob,groups,strip,restore=False):
    """Move only the canonical mass column of a fixed one-block PX5."""
    r=Reader(blob)
    magic,mode,n=r.fields(px.HEAD)
    check((magic,mode,n)==(b'PX5',10,len(groups)) and n<=64,'PX profile')
    cols=[bytes(r.take(px.number(r))) for _ in range(6)]
    check(r.pos==len(blob),'PX extent')
    meta=Reader(px.transpose(cols[0],2,True))
    mass=bytearray()
    for group in groups:
        size,tag,*_=px.parse(meta)
        check(size==len(group),'Ordinal count')
        values=[massword(m) for m in group]
        if tag==0:
            check(not any(values),'Implicit mass')
        if tag==1:
            check(len(set(values))==1,'Common mass')
        for m in (values if tag>=2 else values[:tag]):
            mass+=px.D.pack(m)
    check(meta.pos==len(meta.data),'PX metadata')
    expected=px.transpose(bytes(mass),2)
    check(cols[1]==(b'' if restore and strip else expected),'Mass words')
    cols[1]=expected if restore or not strip else b''
    data=blob[:6]+b''.join(px.var(len(x))+x for x in cols)
    return data,[len(x) for x in cols]

def auxiliary(data):
    r=Reader(data)
    n=int.from_bytes(r.take(4),'little')
    check(n<=4096,'MET count')
    for _ in range(n):
        r.take(20)
        bytes(r.take(int.from_bytes(r.take(2),'little'))).decode()
    check(r.pos==len(data),'MET length')

def encode_block(events,codes,pxbare,layout,strip,account):
    head,masses,escape,flags,reasons,side=[bytearray() for _ in range(6)]
    groups=[]
    for e,cs in zip(events,codes,strict=True):
        head+=ITEM.pack(e.entry,e.run,e.lumi,e.number,*e.counts,len(e.auxiliary))
        side+=e.auxiliary
        group=[]
        for (k,r),c in zip(flat(e),cs,strict=True):
            if k!=1:
                masses+=r[3:].tobytes()
            flags.append(int(c!=0))
            if c:
                reasons.append(c)
                escape+=r[:3].tobytes()
            else:
                group.append(MU if k==1 else r[3])
        groups.append(group)
    bits=np.packbits(np.frombuffer(flags,'u1')).tobytes()
    pxdata,lens=column(pxbare[:-4],groups,strip)
    account.update(identity=20*len(events),counts=8*len(events),met=len(side),native_mass=len(masses),
                   escape_xyz=len(escape),bitmap=len(bits),reasons=len(reasons),canonical_mass=lens[1],
                   coordinates=sum(lens[2:]),px_metadata=len(pxdata)-sum(lens[1:]),
                   block_headers=BLOCK.size+4*len(events),checksums=4)
    body=bytes(head)+bytes(side)+bits+bytes(reasons)+rearrange(masses,1,layout)+rearrange(escape,3,layout)+pxdata
    return seal(BLOCK.pack(len(events),len(body),len(pxdata))+body)

def wrap(blocks,count,tol,scope,layout,strip,account,binding=None):
    tag,sha,policy,_=binding or (MAGIC,TOKEN,DIGEST,0)
    head=HEAD.pack(tag,bytes.fromhex(sha),policy,count,TOLS.index(tol),SCOPES.index(scope),layout,int(strip))
    data=seal(head+b''.join(blocks))
    check(len(data)<=LIMIT,'Bare limit')
    out=tag+zstd_wrap(data)
    account.update(policy=32,source_hash=32,format=HEAD.size-64+4,checksums=4)
    check(sum(account.values())==len(data)+4,'Accounting')
    account.update(wrapper_delta=len(out)-4-len(data))
    return out

def checked(r,n):
    data=bytes(r.take(n))
    check(zlib.crc32(data)==int.from_bytes(r.take(4),'little'),'CRC')
    return data

def decode(blob):
    return _decode(blob,None)

def _decode(blob,binding):
    tag,sha,policy,base_entry=binding or (MAGIC,TOKEN,DIGEST,0)
    check(blob[:4]==tag and len(blob)<=LIMIT+65536,'MXB1 size')
    z=blob[4:]
    params=zstd.get_frame_parameters(z)
    check(params.has_checksum and HEAD.size+4<=params.content_size<=LIMIT and params.window_size<=LIMIT,'Zstd bounds')
    data=zstd.ZstdDecompressor().decompress(z,allow_extra_data=False)
    r=Reader(checked(Reader(data),len(data)-4))
    magic,token,digest,n,t,s,layout,strip=r.fields(HEAD)
    check(magic==tag and token==bytes.fromhex(sha) and digest==policy,'Source policy')
    check(1<=n<=1000 and t<len(TOLS) and s<len(SCOPES) and layout<=2 and strip<=1,'MXB1 configuration')
    def blocks():
        start=0
        while start<n:
            size,body,plen=BLOCK.unpack(r.data[r.pos:r.pos+BLOCK.size])
            check(0<size<=min(64,n-start) and plen<=body<=LIMIT,'Block dimensions')
            b=Reader(checked(r,BLOCK.size+body))
            b.take(BLOCK.size)
            table=[b.fields(ITEM) for _ in range(size)]
            total=sum(sum(x[4:8]) for x in table)
            check(total<=4096 and all(sum(x[4:8])<=256 for x in table),'Multiplicity')
            side=[bytes(b.take(x[-1])) for x in table]
            for a in side:
                auxiliary(a)
            flags=np.unpackbits(np.frombuffer(b.take((total+7)//8),'u1'))
            check(not any(flags[total:]),'Bitmap padding')
            escaped=int(flags.sum())
            reasons=iter(bytes(b.take(escaped)))
            masses=Reader(rearrange(b.take(4*(total-sum(x[5] for x in table))),1,layout,True))
            xyz=Reader(rearrange(b.take(12*escaped),3,layout,True))
            groups=[]
            items=[]
            offset=0
            for j,(entry,run,lumi,num,*tail) in enumerate(table):
                check(entry==base_entry+start+j,'Entry order')
                codes=bytearray()
                group=[]
                arrays=[]
                for k,count in enumerate(tail[:4]):
                    a=np.zeros((count,WIDTH[k]),'<f4')
                    if k!=1:
                        a[:,3]=np.frombuffer(masses.take(4*count),'<f4')
                    for row in a:
                        c=0
                        if flags[offset]:
                            c=next(reasons)
                            check(1<=c<=6,'Escape reason')
                            row[:3]=np.frombuffer(xyz.take(12),'<f4')
                        else:
                            m=MU if k==1 else float(row[3])
                            check(math.isfinite(m) and m>=0,'Supported mass')
                            group.append(m)
                        codes.append(c)
                        offset+=1
                    arrays.append(a)
                groups.append(group)
                items.append((Event(entry,run,lumi,num,tuple(arrays),side[j]),bytes(codes)))
            bare,_=column(bytes(b.take(plen)),groups,strip,True)
            check(b.pos==len(b.data) and offset==total,'Block extent')
            payload=seal(bare)
            events,masks,_,_=px.decode(payload)
            frames=[]
            for (event,cs),points,mask in zip(items,events,masks,strict=True):
                it=iter(points)
                rows=[]
                for c,(k,row) in zip(cs,flat(event),strict=True):
                    if c:
                        rows.append(tuple(map(float,row)))
                    else:
                        point=next(it)
                        m=MU if k==1 else float(row[3])
                        check(px.D.pack(point[3])==px.D.pack(massword(m)),'Canonical mass')
                        rows.append((*export(point)[:3],m))
                frames.append(Frame(event,cs,points,mask,rows))
            yield frames,payload
            start+=size
        check(r.pos==len(r.data),'Trailing records')
    return n,TOLS[t],SCOPES[s],blocks()
