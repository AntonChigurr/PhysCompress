"""Explicit source schema, binary32 rows and event association."""
from dataclasses import dataclass
import struct
import awkward as ak
import numpy as np
import uproot

NAMES=("Electrons","Muons","Photons","Jets")
FIELDS=("pt","eta","phi","m")
WIDTH=(4,3,4,4)
MET="MET_Core_AnalysisMETAuxDyn."
INFO="EventInfoAuxDyn."


def check(ok,reason):
    if not ok:
        raise ValueError(reason)


@dataclass
class Event:
    entry:int
    run:int
    lumi:int
    number:int
    groups:tuple
    auxiliary:bytes

    @property
    def counts(self):
        return tuple(map(len,self.groups))

    @property
    def native(self):
        return b''.join(a.tobytes() for a in self.groups)


def align(arrays):
    lengths=[ak.to_list(ak.num(a)) for a in arrays]
    check(all(v==lengths[0] for v in lengths),"misaligned jagged vectors")
    return lengths[0]


def branches(tree,spec,limit,start=0):
    for key,t in spec.items():
        check(tree[key].typename==t,(key,t,tree[key].typename))
    data=tree.arrays(list(spec),entry_start=start,entry_stop=start+limit,library="ak",how=dict)
    check(all(len(v)==min(limit,tree.num_entries-start) for v in data.values()),"entry mismatch")
    return data


def matrix(arrays,i):
    return np.column_stack([ak.to_numpy(a[i]) for a in arrays]).astype("<f4",copy=False)


def research(path,count=1000,start=0):
    with uproot.open(path,num_workers=1) as f:
        tree=f["CollectionTree"]
        check(start>=0 and tree.num_entries>=start+count,"short file")
        cols=[[f"Analysis{name}AuxDyn.{key}" for key in FIELDS[:w]] for name,w in zip(NAMES,WIDTH)]
        met=[MET+k for k in ("mpx","mpy","sumet","source","name")]
        spec={k:"std::vector<float>" for k in sum(cols,[])+met[:3]}
        spec.update({met[3]:"std::vector<uint64_t>",met[4]:"std::vector<std::string>",
                     INFO+"runNumber":"uint32_t",INFO+"eventNumber":"uint64_t",INFO+"lumiBlock":"uint32_t"})
        data=branches(tree,spec,count,start)
        for keys in cols:
            align([data[k] for k in keys])
        lengths=align([data[k] for k in met])
        aux=[ak.to_list(data[k]) for k in met[-2:]]
        result=[]
        for i,n in enumerate(lengths):
            soft=matrix([data[k] for k in met[:3]],i)
            side=bytearray(struct.pack("<I",n))
            for term,source,name in zip(soft,aux[0][i],aux[1][i],strict=True):
                key=name.encode()
                side.extend(term.tobytes()+struct.pack("<QH",source,len(key))+key)
            groups=tuple(matrix([data[k] for k in keys],i) for keys in cols)
            result.append(Event(start+i,*(int(data[INFO+k][i]) for k in ("runNumber","lumiBlock","eventNumber")),
                                groups,bytes(side)))
        return result


def education(path,group):
    with uproot.open(path,num_workers=1) as f:
        tree=f["mini"]
        cols=[group+"_"+k for k in ("pt","eta","phi","E")]
        spec={k:"std::vector<float>" for k in cols}
        spec.update(runNumber="int32_t",eventNumber="int32_t")
        spec[group+"_n"]="uint32_t"
        d=branches(tree,spec,100)
        sizes=align([d[k] for k in cols])
        check(sizes==ak.to_list(d[group+"_n"]),"count disagreement")
        return [dict(entry=i,run=int(d["runNumber"][i]),event=int(d["eventNumber"][i]),
                     objects=n,bytes=matrix([d[k] for k in cols],i).tobytes()) for i,n in enumerate(sizes)]
