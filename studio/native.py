"""Versioned, fail-closed Studio adapter. Native processes own no published path."""
import json
import os
import subprocess
import sys
import tempfile
import time
import uuid
import struct
from pathlib import Path
from physcompress.atlas.ingest import check
from physcompress import experimental as px
from physcompress.verify_massive import verify

BACKENDS=['Python reference','Native C++20 • canonical','Hybrid • C++20 + Python ATLAS','Optimized persistent hybrid']

def executable():
    if 'PHYSCOMPRESS_NATIVE' in os.environ:
        return Path(os.environ['PHYSCOMPRESS_NATIVE'])
    if getattr(sys,'frozen',False):
        return Path(sys._MEIPASS)/'physcompress.exe'
    win=os.name=='nt'
    return Path(__file__).resolve().parents[1]/'build'/('windows-release' if win else 'linux-release')/('physcompress.exe' if win else 'physcompress')

def rational(x):
    return f'{x.numerator}/{x.denominator}'

def words(event):
    return ''.join(struct.pack('<4d',*p).hex() for p in event)

class Native:
    def __init__(self,req,tick):
        self.req=req
        self.tick=tick
        self.results=[]
        self.exe=executable()
        check(self.exe.is_file(),'Native executable missing. Build it or select Python explicitly.')

    def invoke(self,cmd,payload,g=None,style='fast',comparison=None):
        with tempfile.TemporaryDirectory(dir=self.req['temp']) as folder:
            base=Path(folder)
            src=base/'in'
            dst=base/'out'
            src.write_bytes(payload if isinstance(payload,bytes) else json.dumps(payload,allow_nan=False).encode())
            if comparison is not None:
                dst.write_bytes(comparison)
            opt=dict(atlas_canonical=True,protocol=1,id=uuid.uuid4().hex,style=style,cancel=str(base/'cancel'),progress=True)
            if g:
                opt.update(epsilon=rational(g.epsilon),factor=rational(g.energy_factor),slope=rational(g.x_cap))
            args=[str(self.exe),cmd,str(src),str(dst),json.dumps(opt)]
            with subprocess.Popen(args,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                                  creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0)) as proc:
                start=time.monotonic()
                try:
                    while True:
                        try:
                            out,log=proc.communicate(timeout=.15)
                            break
                        except subprocess.TimeoutExpired:
                            self.tick(0,0,'C++20 '+cmd)
                            if time.monotonic()-start>180:
                                raise TimeoutError('Native block timeout')
                except BaseException:
                    (base/'cancel').touch()
                    try:
                        proc.communicate(timeout=2)
                    except subprocess.TimeoutExpired:
                        proc.kill()
                        proc.communicate()
                    raise
            result=json.loads(out)
            check(result['id']==opt['id'] and result['protocol']==1,'Native protocol mismatch')
            check(result['code']==proc.returncode==0,result.get('error','Native process failed'))
            check(result['peak']<=self.req['memory']*2**20,'Native working set exceeded')
            result['progress']=[json.loads(line) for line in log.splitlines()]
            self.results.append(result)
            self.tick(1,1,'C++20 '+cmd+' completed')
            return dst.read_bytes() if dst.exists() else None

    def encode(self,events,g,method):
        blob=self.invoke('compress',dict(unit='GeV',events=events),g,method[3:])
        decoded,masks,_,_=px.decode(blob)
        check(verify(events,decoded,g,masks).accepted,'Python cross-check failed')
        return blob

    def lossless(self,events,method,token):
        return self.invoke('compress',dict(protocol=1,source=token,rows=[
            dict(entry=e.entry,run=e.run,lumi=e.lumi,event=e.number,counts=e.counts,
                 native=e.native.hex(),aux=e.auxiliary.hex()) for e in events]),style=method)

    def compare(self,blob,items,original=None,g=None):
        data=json.loads(self.invoke('decompress',blob))
        check(data['words']==[words(q or ()) for _,q,_,_ in items],'Native decoded-word mismatch')
        for i,(e,q,mask,rec) in enumerate(items):
            if e is not None:
                a=data['identities'][i]
                check((e.entry,e.run,e.lumi,e.number,e.counts,e.auxiliary.hex())==
                     (a['entry'],a['run'],a['lumi'],a['event'],tuple(a['counts']),a['aux']),'Native identity mismatch')
                check((q is None)==a['lossless'] and (q is not None or e.native.hex()==a['native']),'Native fallback mismatch')
            if q is not None:
                expected=list(range(3*len(q))) if mask is None else [3*j+k for j,k in mask]
                check(expected==data['masks'][i],'Native escape mismatch')
        if original is not None and any(q is not None for _,q,_,_ in items):
            points=[p if q is not None else [] for p,(_,q,_,_) in zip(original,items,strict=True)]
            self.invoke('verify',dict(unit='GeV',events=points),g,comparison=blob)
