import csv,math,struct,subprocess
from pathlib import Path
from physcompress.atlas.ingest import research
events=research(next(Path('tmp/e241').glob('800*.root')))
with Path('tmp/b/data').open('w',newline='') as f:
    for e in events:
        for k in (1,3):
            for j,r in enumerate(e.groups[k]):
                if k==1 or r[3]<0:
                    print(e.entry,j,k,*map(float,r),*([0] if k==1 else []),file=f)
    print(-1,0,3,1,0,0,-2,file=f)
subprocess.run(['wsl.exe','bash','-lc','g++ -std=c++20 -O2 -ffp-contract=off -Itmp/b benchmarks/mixed/fixture.cpp -o tmp/b/probe && tmp/b/probe < tmp/b/data > results/e3_2_b/manifests/fixtures.csv'],check=True)
rows=list(csv.DictReader(open('results/e3_2_b/manifests/fixtures.csv')))
assert len(rows)==540 and rows[-1]['guard']=='1'
diff=[]
for r in rows[:-1]:
    t,h,m=map(float,(r['pt'],r['eta'],r['m']))
    if r['kind']=='1':
        assert m.hex()==(105.6583715).hex()
    p=t*math.cosh(h)
    mu=math.copysign(m*m,m)
    assert float(r['mu'])==mu and r['guard']=='0'
    diff.append(abs(struct.unpack('>Q',struct.pack('>d',math.sqrt(p*p+mu)))[0]-int(r['energy_word'],16)))
print('Tagged ROOT, constructor and setters matched',len(diff),'guards 0, synthetic guard 1, host libm differences',sum(bool(x) for x in diff),'max ULP',max(diff))
