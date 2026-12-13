"""E33 selected-record framing. Only decode authenticated local research artifacts."""
import ctypes as ct
import functools
import lzma
from pathlib import Path
import struct
import zlib
import numpy as np
import zstandard as zs
from physcompress.atlas.ingest import Event, WIDTH, check
from physcompress.atlas.windows42 import frame, canonical, sha, HEAD

ITEM=struct.Struct("<IIIQ4HI")
U=struct.Struct("<I")
Z=zs.ZstdCompressor(level=3,write_checksum=True,threads=0)


def fields(events):
    side=bytearray()
    for e in events:
        side.extend(ITEM.pack(e.entry,e.run,e.lumi,e.number,*e.counts,len(e.auxiliary)))
        side.extend(e.auxiliary)
    groups=[np.concatenate([e.groups[k] for e in events]) for k in range(4)]
    check(all(g.dtype==np.dtype("<f4") for g in groups),"dtype")
    return bytes(side),groups


def layout(side):
    offset=0
    rows=[]
    while offset<len(side):
        *info,size=ITEM.unpack_from(side,offset)
        offset+=ITEM.size
        rows.append((info,side[offset:offset+size]))
        offset+=size
    check(offset==len(side),"auxiliary extent")
    return rows


def restore(rows,groups):
    cursors=[0]*4
    for info,aux in rows:
        parts=[]
        for k,n in enumerate(info[4:]):
            i=cursors[k]
            parts.append(groups[k][i:i+n])
            cursors[k]+=n
        yield Event(*info[:4],tuple(parts),aux)
    check(cursors==list(map(len,groups)),"extent")


def serialize(a,style):
    if style=="row":
        return a.tobytes()
    if style=="col":
        return a.T.tobytes()
    return a.T.copy().view("u1").reshape(a.shape[1],-1,4).transpose(0,2,1).tobytes()


def matrix(buf,n,d,style):
    if style=="shuffle":
        buf=np.frombuffer(buf,"u1").reshape(d,4,n).transpose(0,2,1).tobytes()
    a=np.frombuffer(buf,"<f4")
    return a.reshape(n,d) if style=="row" else a.reshape(d,n).T


def wrap(method,b):
    if method=="lz4":
        import lz4.frame
        return lz4.frame.compress(b,compression_level=9,content_checksum=True)
    if method=="zlib":
        return zlib.compress(b,9)
    if method=="lzma":
        return lzma.compress(b,preset=6)
    return zs.ZstdCompressor(level=int(method[1:]),write_checksum=True).compress(b)


def unwrap(method,b):
    if method=="lz4":
        import lz4.frame
        return lz4.frame.decompress(b)
    if method=="zlib":
        return zlib.decompress(b)
    if method=="lzma":
        return lzma.decompress(b)
    return zs.ZstdDecompressor().decompress(b)


def unframe(blob):
    import json
    magic,h,n=HEAD.unpack_from(blob)
    check(magic==b"MW42" and len(blob)==HEAD.size+h+n+32 and sha(blob[:-32])==blob[-32:].hex(),"frame integrity")
    return json.loads(blob[HEAD.size:HEAD.size+h]),blob[HEAD.size+h:-32]


@functools.cache
def bridge():
    return ct.CDLL(str(Path.home()/"e33/bridge.so"))


def encode_field(x,kind,p,j):
    x=np.array(x,dtype="<f4",copy=True)
    if kind.startswith("zfp"):
        import zfpy
        opts={"zfp":dict(tolerance=p[j]),"zfpRate":dict(rate=p[j]),
              "zfpPrecision":dict(precision=p[j]),"zfpExact":{}}
        return zfpy.compress_numpy(x,**opts[kind])
    if kind=="qpet":
        import qpet
        return qpet.compress(x,"x^2",p[j],qoi_tol_mode="abs",threads=1,quantile=0.1)
    if kind.startswith("sz"):
        out=ct.create_string_buffer(8*x.nbytes+65536)
        n=bridge().pack33(ct.c_void_p(x.ctypes.data),len(x),ct.c_double(p[j]),int(kind=="szRel"),out,len(out))
        check(n>0,"SZ3")
        return out.raw[:n]
    raise ValueError("unsupported codec")


def decode_field(buf,n,kind):
    if kind.startswith("zfp"):
        import zfpy
        x=zfpy.decompress_numpy(buf)
    elif kind=="qpet":
        import qpet
        x=qpet.decompress(buf)
    else:
        x=np.empty(n,dtype="<f4")
        check(bridge().unpack33(buf,len(buf),ct.c_void_p(x.ctypes.data),n)==1,"SZ3 decode")
    check(x.dtype==np.float32 and x.shape==(n,),"field")
    return x


def permutation(rows):
    # Event-major verifier ordinals to collection-major field positions.
    order=[[] for _ in WIDTH]
    j=0
    for info,_ in rows:
        for k,n in enumerate(info[4:]):
            order[k].extend(range(j,j+n))
            j+=n
    return np.asarray(sum(order,[]),dtype=int)


def encode(data,meta,repair=None):
    side,groups=data
    name=meta["codec"]
    numeric=bytearray()
    if name=="raw":
        stream=wrap(meta["zip"],U.pack(len(side))+side+b"".join(serialize(g,meta["layout"]) for g in groups))
        return frame(meta,stream),dict(combined=len(stream))
    mask=np.zeros(sum(map(len,groups)),bool) if repair is None else repair
    order=permutation(layout(side))
    mask=mask[order]
    masses=b"".join(g[:,3].tobytes() for g in groups if g.shape[1]==4)
    fixed=np.concatenate([g[:,3]<0 if g.shape[1]==4 else np.zeros(len(g),bool) for g in groups])
    xyz=np.concatenate([g[:,:3] for g in groups])
    index=np.packbits(mask).tobytes() if meta["strict"] else b""
    # Only the pointwise Athena transform permits removal without changing neighbours.
    take=~fixed & ~mask if name=="athena" else ~fixed
    values=xyz[take]
    if name=="athena":
        bridge().ath(ct.c_void_p(values.ctypes.data),values.size,meta["param"][0])
        numeric.extend(Z.compress(serialize(values,"shuffle")))
    elif len(values):
        for j in range(3):
            b=encode_field(values[:,j],name,meta["param"],j)
            numeric.extend(U.pack(len(b))+b)
    base=Z.compress(U.pack(len(side))+side+masses+xyz[fixed].tobytes())
    patch=Z.compress(index+xyz[mask].tobytes()) if meta["strict"] else b""
    body=U.pack(len(base))+base+U.pack(len(patch))+patch+numeric
    return frame(meta,body),dict(numeric=len(numeric),side_mass_fixed=len(base),patch=len(patch),lengths=8)


def decode(blob):
    meta,b=unframe(blob)
    name=meta["codec"]
    if name=="raw":
        raw=unwrap(meta["zip"],b)
    else:
        size=U.unpack_from(b)[0]
        raw=unwrap("z3",b[4:4+size])
        p=U.unpack_from(b,4+size)[0]
        patch=unwrap("z3",b[8+size:8+size+p]) if p else b""
        b=b[8+size+p:]
    stop=4+U.unpack_from(raw)[0]
    rows=layout(raw[4:stop])
    counts=list(map(sum,zip(*(info[4:] for info,_ in rows))))
    groups=[]
    n=sum(counts)
    mask=np.zeros(n,bool)
    if name=="raw":
        for count,d in zip(counts,WIDTH):
            end=stop+4*d*count
            groups.append(matrix(raw[stop:end],count,d,meta["layout"]))
            stop=end
        check(stop==len(raw),"length")
    else:
        for count,d in zip(counts,WIDTH):
            a=np.zeros((count,d),"<f4")
            if d==4:
                a[:,3]=np.frombuffer(raw,"<f4",count,stop)
                stop+=4*count
            groups.append(a)
        fixed=np.concatenate([a[:,3]<0 if a.shape[1]==4 else np.zeros(len(a),bool) for a in groups])
        xyz=np.empty((n,3),"<f4")
        xyz[fixed]=np.frombuffer(raw[stop:],"<f4").reshape(-1,3)
        if meta["strict"]:
            j=(n+7)//8
            mask=np.unpackbits(np.frombuffer(patch[:j],"u1"))[:n].astype(bool)
        take=~fixed & ~mask if name=="athena" else ~fixed
        if name=="athena":
            xyz[take]=matrix(unwrap("z3",b),int(take.sum()),3,"shuffle")
        elif take.any():
            for k in range(3):
                length=U.unpack_from(b)[0]
                xyz[take,k]=decode_field(b[4:4+length],int(take.sum()),name)
                b=b[4+length:]
            check(not b,"trailing")
        if meta["strict"]:
            xyz[mask]=np.frombuffer(patch[j:],"<f4").reshape(-1,3)
        i=0
        for a in groups:
            a[:,:3]=xyz[i:i+len(a)]
            i+=len(a)
    return list(restore(rows,groups)),mask[np.argsort(permutation(rows))]
