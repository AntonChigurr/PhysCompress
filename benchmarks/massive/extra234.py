"""Matched refinement and an exact transform-only v4 control."""
from final234 import *
from physcompress.codec import seal
import zlib


def transform(events,g,policy,layout):
    t=clock()
    inner,log=encode(events,g,policy,False,32)
    transformed=b'PT1'+bytes([layout])+x.transpose(inner,layout)
    blob=zstd_wrap(seal(transformed))
    seconds=clock()-t
    data=v4.unwrap(blob)
    if data[:3]!=b'PT1' or zlib.crc32(data[:-4])!=int.from_bytes(data[-4:],'little'):
        raise ValueError('bad control')
    original=x.transpose(data[4:-4],data[3],True)
    decoded,masks,_,_=v4.decode(original)
    verdict=verify(events,decoded,g,masks)
    if not verdict.accepted or original!=inner:
        raise ArithmeticError('bad inverse')
    return dict(policy=policy,layout=layout,v4_bytes=len(zstd_wrap(inner)),header=8,
                inner=len(data),wrapped=len(blob),pairs=verdict.pairs,seconds=seconds,sha256=sha(blob))


if __name__=='__main__':
    data=[]
    for name in ('ordinary','stress','factorial','excluded'):
        for tol in TOLS if name=='ordinary' else TOLS[:1]:
            data.extend(measure(name,tol,'refined-scalar',partial(selected,style='scalar',strategy='discrete'),
                                4 if name=='ordinary' else 1))
            save(OUT/'extra.csv',data)
    rows=[transform(dataset('ordinary'),Guarantees(),m,l)
          for m in ('scalar-hybrid','hybrid') for l in (2,3)]
    save(OUT/'transforms.csv',rows)
