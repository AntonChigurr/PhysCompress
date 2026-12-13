"""Offline transformation of CERN metadata only."""
from physcompress.atlas.windows42 import *
import csv,gzip,io,re
out=Path('results/e2_4_2_a/manifests')
p=json.loads(Path('results/e3_2_b/manifests/producer.json').read_bytes())
p.update(record=80001,dataset='data16_13TeV DAOD_PHYSLITE',id='d661cf42-bd11-416c-b6a4-c4633037a9e4',
    review='E3_2_B_SOURCE_SEMANTICS.md + E2_4_2_A_POLICY_REGISTRY.md, development entries 0..999',
    units='MeV, rad',coordinates='Athena getter, ROOT PtEtaPhiM4D double',muon='binary64 405a6a22c2374795',
    guards='finite, pt>0, |eta|<=700, |phi|<=pi, positive E2 and signed constructor guard',
    signed='jets only, m<0 gives -m^2')
key=sha(canonical(p))
print(key)
(out/'policies.json').write_bytes(canonical([dict(policy=p,digest=key)])+b'\n')
for name,ranges in [('pilot',[(0,1000)]),('split',[(0,512),(512,488)])]:
    plan=[dict(sha=p['source'],policy=key,file=p['id'],record=80001,start=a,count=n,
        cluster='296939',stratum='development') for a,n in ranges]
    (out/(name+'.json')).write_bytes(canonical(plan)+b'\n')
s=io.StringIO()
wr=csv.writer(s,lineterminator='\n')
wr.writerow('record year run file key name size checksum availability entries stream lumi status'.split())
for year,path in [(2015,'tmp/scale/80000.json'),(2016,'tmp/b/record.json')]:
    m=json.loads(Path(path).read_bytes())['metadata']
    runs=set()
    ids=set()
    count=size=excluded=0
    for group in m['_file_indices']:
        for f in group['files']:
            run=int(re.search('Run_(\\d+)',f['key'])[1])
            runs.add(run)
            ids.add(f['file_id'])
            count+=1
            size+=f['size']
            excluded+=run==296939
            wr.writerow([80000+year-2015,year,run,f['file_id'],f['key'],f['filename'],f['size'],
                f['checksum'],f['availability'],'?','?','?','excluded' if run==296939 else 'unresolved'])
    print(year,len(runs),count,len(ids),size,excluded,sha(Path(path).read_bytes()))
(out/'frame.csv.gz').write_bytes(gzip.compress(s.getvalue().encode(),mtime=0))
