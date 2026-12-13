"""Zenodo v1.2.1, CPU model. Uses only the archived CMS checkpoint."""
from .common import *
from .codec import U,serialize,unframe,frame,layout,matrix,restore,WIDTH
from .audit import aligned
import sys
home=Path.home()/"e33/boa"
sys.path.insert(0,str(home))
import torch
import model
from codec import compress_CPU,decompress_CPU
torch.set_num_threads(1)
weights=(home/"cms_experiment_final_model_fp32.pt").read_bytes()
assert sha(weights)=="ac3bf0aaee8c5ba1cbf0e2f5e0861230bee160c9c4cfbc7c841f1ac2db88f776"


def net(data):
    import io
    m=model.BoaConstrictor(d_model=256,num_layers=1,device="cpu")
    m.load_state_dict(torch.load(io.BytesIO(data),map_location="cpu",weights_only=True),strict=True)
    return m.eval()


@torch.inference_mode()
def measure(events,data,w):
    t=now()
    side,groups=data
    raw=U.pack(len(side))+side+b"".join(serialize(a,"shuffle") for a in groups)
    x=torch.from_numpy(np.frombuffer(raw,dtype=np.uint8).copy())
    lanes=list(x.reshape(1,-1).split(1024,dim=1))
    compressed,first,sizes=compress_CPU(net(weights),lanes,progress=False,num_workers=1)
    chunks=b"".join(U.pack(n)+bytes([f])+U.pack(c.nbytes)+c.tobytes()
                   for n,f,c in zip(sizes,first,compressed,strict=True))
    blob=frame(dict(w,codec="boa",version="1.2.1",model="CMS-256-1",layout="shuffle"),
               U.pack(len(weights))+weights+chunks)
    enc=now()-t
    t=now()
    _,buf=unframe(blob)
    cut=4+U.unpack_from(buf)[0]
    m=net(buf[4:cut])
    lengths,starts,streams=[],[],[]
    while cut<len(buf):
        lengths.append(U.unpack_from(buf,cut)[0])
        starts.append(buf[cut+4])
        n=U.unpack_from(buf,cut+5)[0]
        streams.append(np.frombuffer(buf,np.uint32,n//4,cut+9).copy())
        cut+=9+n
    output=decompress_CPU(m,streams,lengths,starts,progress=False,num_workers=1)
    buf=b"".join(o.tobytes() for o in output)
    stop=4+U.unpack_from(buf)[0]
    rows=layout(buf[4:stop])
    groups=[]
    for n,d in zip(map(sum,zip(*(info[4:] for info,_ in rows))),WIDTH):
        end=stop+n*d*4
        groups.append(matrix(buf[stop:end],n,d,"shuffle"))
        stop=end
    result=list(restore(rows,groups))
    dec=now()-t
    t=now()
    check(buf==raw,"BOA bytes")
    for a,b in zip(events,result,strict=True):
        aligned(a,b,True)
    return dict(size=len(blob),digest=sha(blob),parts=dict(weights=len(weights),streams=len(chunks)+4),
                enc=enc,dec=dec,audit=now()-t)
