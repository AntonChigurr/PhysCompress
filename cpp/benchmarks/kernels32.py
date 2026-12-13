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
out=Path('results/e3_2_a/benchmarks')
def save(name,values):
    with (out/name).open('w',newline='') as f:
        w=csv.DictWriter(f,list(dict.fromkeys(k for row in values for k in row)),lineterminator='\n')
        w.writeheader()
        w.writerows(values)

historical={r['sha256'] for r in csv.DictReader(open('results/e3_1/benchmarks/trials.csv'))}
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
                for lang in (['oracle','compact1','compact2','compact4','compact8'] if key.startswith('high') else ['oracle','compact4']):
                    target=folder/(lang+str(i))
                    r=interop.call(exe,'compress',source,target,dict(compact=lang!='oracle',
                        threads=1 if lang=='oracle' else int(lang[-1])))
                    blob=target.read_bytes()
                    sha=hashlib.sha256(blob).hexdigest()
                    assert sha in historical
                    hashes.append(sha)
                    dec,masks,records,_=px.decode(blob)
                    t=clock()
                    v=verify(e,dec,Guarantees(),masks)
                    audit=clock()-t
                    assert v.accepted
                    if r['verified']:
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


suite(sys.argv[1])
