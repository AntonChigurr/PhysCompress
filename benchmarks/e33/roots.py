"""Native ROOT writers, with separate Uproot round trip."""
from .common import *
import awkward as ak
import uproot
import struct
from physcompress.atlas.ingest import NAMES,WIDTH,FIELDS
from array import array
import ROOT as R
R.DisableImplicitMT()
CODES={"zstd":503,"zlib":106,"lz4":404,"lzma":206}
TYPES=dict(entry="uint32_t",run="uint32_t",lumi="uint32_t",event="uint64_t")
for name,width in zip(NAMES,WIDTH):
    TYPES.update({name+"_"+k:"std::vector<float>" for k in FIELDS[:width]})
TYPES.update(dict(mpx="std::vector<float>",mpy="std::vector<float>",sumet="std::vector<float>",
                  source="std::vector<std::uint64_t>",name="std::vector<std::string>"))


def row(e):
    out=[e.entry,e.run,e.lumi,e.number]
    for a in e.groups:
        out.extend(a.T.tolist())
    n=struct.unpack_from("<I",e.auxiliary)[0]
    met=[[] for _ in range(5)]
    pos=4
    for _ in range(n):
        x,y,s,k,l=struct.unpack_from("<fffQH",e.auxiliary,pos)
        pos+=22
        for a,v in zip(met,(x,y,s,k,e.auxiliary[pos:pos+l].decode())):
            a.append(v)
        pos+=l
    check(pos==len(e.auxiliary),"MET")
    return out+met


def write(path,rows,fmt,codec,chunk,meta):
    c=CODES[codec]
    if fmt=="tree":
        f=R.TFile(str(path),"RECREATE","",c)
        t=R.TTree("Events","E33")
        holders=[]
        for name,ty in TYPES.items():
            if "vector" in ty:
                v=R.std.vector(ty[12:-1])()
                t.Branch(name,v,chunk)
            else:
                v=array("I" if ty=="uint32_t" else "Q",[0])
                t.Branch(name,v,name+("/i" if v.typecode=="I" else "/l"),chunk)
            holders.append(v)
        t.SetAutoFlush(-32*1024*1024)
        for r in rows:
            for i,v in enumerate(r):
                h=holders[i]
                if i<4:
                    h[0]=v
                else:
                    h.clear()
                    for x in v:
                        h.push_back(x)
            t.Fill()
        t.Write()
        R.TObjString(meta).Write("provenance")
        f.Close()
    else:
        model=R.RNTupleModel.Create()
        for k,ty in TYPES.items():
            model.MakeField[ty](k)
        opt=R.RNTupleWriteOptions()
        opt.SetCompression(c)
        opt.SetApproxZippedClusterSize(chunk)
        with R.RNTupleWriter.Recreate(model,"Events",str(path),opt) as writer:
            entry=writer.CreateEntry()
            for r in rows:
                for k,v in zip(TYPES,r):
                    entry[k]=v
                writer.Fill(entry)
        with R.TFile(str(path),"UPDATE") as f:
            R.TObjString(meta).Write("provenance")


def measure(indices,fmt,codec,chunk):
    guard()
    t=now()
    datasets=[load(i) for i in indices]
    rows=[row(e) for _,events in datasets for e in events]
    meta=canonical([w for w,_ in datasets]).decode()
    prep=now()-t
    import tempfile
    with tempfile.TemporaryDirectory() as temp:
        path=Path(temp)/"events.root"
        t=now()
        write(path,rows,fmt,codec,chunk,meta)
        enc=now()-t
        t=now()
        with uproot.open(path) as f:
            check(str(f["provenance"])==meta,"ROOT metadata")
            data=f["Events"].arrays(library="ak",how=dict)
        dec=now()-t
        t=now()
        for (key,ty),col in zip(TYPES.items(),zip(*rows)):
            value=data[key]
            if "vector" in ty:
                check(ak.to_list(ak.num(value))==list(map(len,col)),key)
                if "string" in ty:
                    check(ak.to_list(value)==list(col),key)
                    continue
                value=ak.flatten(value)
                col=[x for a in col for x in a]
            dtype=np.dtype("f4" if "float" in ty else ("u8" if "64" in ty else "u4"))
            arr=ak.to_numpy(value)
            check(arr.dtype==dtype and arr.tobytes()==np.asarray(col,dtype).tobytes(),key)
        return dict(size=path.stat().st_size,enc=enc,dec=dec,audit=now()-t,prep=prep,
                    fmt=fmt,codec=codec,chunk=chunk,version=R.gROOT.GetVersion(),
                    rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*1024)


if __name__=="__main__":
    import sys
    for fmt in ("tree","ntuple"):
        for c in CODES:
            for size in ([32000,256000] if fmt=="tree" else [128*1024,16*2**20]):
                record=measure([0],fmt,c,size)
                print(record,flush=True)
                save(OUT/"benchmarks"/f"dev-{fmt}-{c}-{size}.json",record)
