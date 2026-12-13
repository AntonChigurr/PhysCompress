"""One warm-up plus three sequential measurements per implementation."""
import json,sys,time,tempfile,csv,hashlib,subprocess,statistics
from pathlib import Path
from physcompress import experimental as px
from physcompress.verify_massive import verify,Guarantees
from physcompress.atlas import conversion,ingest
from physcompress.codec import zstd_wrap
from studio.services import peak,rows
sys.path.extend(['cpp/tests','benchmarks/massive'])
import interop,frozen235
clock=time.perf_counter
out=Path('results/e3_1/benchmarks')
def save(name,values):
    with (out/name).open('w',newline='') as f:
        w=csv.DictWriter(f,list(dict.fromkeys(k for row in values for k in row)),lineterminator='\n')
        w.writeheader()
        w.writerows(values)

def reference(source,target):
    start=clock()
    data=json.loads(source.read_bytes())['events']
    g=Guarantees()
    e=tuple(map(px.canonical,data))
    ingest_s=clock()-start
    t=clock()
    rec=[px.generate(a,g,'fast','discrete') for a in e]
    generation=clock()-t
    t=clock()
    b=px.assemble(rec,2,64)
    serialize=clock()-t
    t=clock()
    blob=zstd_wrap(b)
    wrap=clock()-t
    t=clock()
    dec,masks,info,_=px.decode(blob)
    decode=clock()-t
    t=clock()
    v=verify(e,dec,g,masks)
    assert v.accepted
    ver=clock()-t
    target.write_bytes(blob)
    seconds=dict(ingest=ingest_s,generate=generation,serialize=serialize,wrap=wrap,decode=decode,verify=ver,
                 complete_encode=generation+serialize+wrap+decode+ver)
    return dict(peak=peak(),bytes=len(blob),bare=len(b),seconds=seconds)

def suite(exe):
    import os
    atlas=ingest.research(next(Path('tmp/e241').glob('800*.root')))
    cases={n:(frozen235.inputs(n)[1],[]) for n in frozen235.PLAN}
    for key,n in [('atlas',1000),('demo',64)]:
        eligible=[a for a in atlas[:n] if conversion.project(a)[0] is not None]
        cases[key]=([conversion.project(a)[0] for a in eligible],eligible)
    cases['stress']=([[(2.**(i-50),.25,-.125,.5) for i in range(10)] for _ in range(20)],[])
    allrows=[]
    for key,(e,external) in cases.items():
        with tempfile.TemporaryDirectory() as root:
            folder=Path(root)
            source=folder/'input.json'
            source.write_text(json.dumps(dict(unit='GeV',events=e)))
            hashes=[]
            for i in range(4):
                for lang in ['Python','C++']:
                    target=folder/(lang+str(i))
                    if lang=='Python':
                        text=subprocess.check_output([sys.executable,__file__,'ref',str(source),str(target)],timeout=300)
                        r=json.loads(text)
                    else:
                        r=interop.call(exe,'compress',source,target)
                    blob=target.read_bytes()
                    sha=hashlib.sha256(blob).hexdigest()
                    hashes.append(sha)
                    dec,masks,records,_=px.decode(blob)
                    t=clock()
                    v=verify(e,dec,Guarantees(),masks)
                    audit=clock()-t
                    assert v.accepted
                    if lang=='C++':
                        for field,value in r['exact'].items():
                            assert interop.Fraction(value)==getattr(v,field),field
                    for a,p,q in zip(external,e,dec):
                        assert conversion.external(rows(a),p,q,[conversion.export(x) for x in q],Guarantees())[0]=='pass'
                    sec={k:sum(z['sections'][k] for z in records) for k in records[0]['sections']}
                    if i==0:
                        interop.same(exe,blob,e,folder)
                    assert len(set(hashes))==1,(key,lang,sha)
                    assert sum(sec.values())+10==r['bare']
                    allrows.append(dict(corpus=key,backend=lang,rep=i,events=len(e),particles=v.particles,pair_count=v.pairs,
                        input_bytes=32*v.particles,wrapped=r['bytes'],bare=r['bare'],header=10,auxiliary=0,**sec,
                        sha256=sha,verified=True,external=len(external),max_relative=str(v.max_relative),
                        peak_MiB=r['peak']/2**20,events_s=len(e)/r['seconds']['complete_encode'],
                        particles_s=v.particles/r['seconds']['complete_encode'],audit=audit,**r['seconds']))
                    print(key,i,lang,r['bytes'],round(r['seconds']['complete_encode'],4),flush=True)
                    save('trials.csv',allrows)

if __name__=='__main__':
    if sys.argv[1]=='ref':
        print(json.dumps(reference(*map(Path,sys.argv[2:]))))
    else:
        suite(sys.argv[1])
