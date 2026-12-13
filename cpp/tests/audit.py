"""Audit compatibility evidence independently from CTest and benchmark timings."""
import json,sys,csv,tempfile,hashlib,struct,subprocess
from fractions import Fraction
from pathlib import Path
from physcompress.verify_massive import verify,Guarantees
from physcompress import experimental as px
from interop import call,words
BASE='6707c9681a861bc3d0da1e0f1e2ba116fb2c7f95'
root=Path('results/e3_1')
def sha(b):return hashlib.sha256(b).hexdigest()
def check(exe,d):
    manifest=json.loads((root/'manifests/reference.json').read_bytes())
    for name,h in manifest.items():
        assert sha(subprocess.check_output(['git','show',BASE+':'+name]).replace(b'\r\n',b'\n'))==h,name
    cases=json.loads((root/'golden/vectors.json').read_bytes())
    rows=[]
    for key,v in cases.items():
        b=bytes.fromhex(v['blob']) if 'blob' in v else Path(v['path']).read_bytes()
        assert sha(b)==v['sha256']
        target=d/(key+'.out')
        blob=d/(key+'.bin')
        blob.write_bytes(b)
        info=call(exe,'decompress',blob,target)
        out=json.loads(target.read_bytes())
        assert info['bytes']==v['bytes'] and sum(info['sections'].values())==len(b)
        row=dict(name=key,format=info['format'],events=info['events'],bytes=len(b),bare=info['bare'],sha256=sha(b))
        if 'original' in v and 'masks' in v:
            assert out['words']==list(map(words,v['decoded']))
            expected=v['verdict']['accepted']
            src=d/(key+'.json')
            src.write_text(json.dumps(dict(unit='GeV',events=v['original'])))
            verdict=call(exe,'verify',src,blob,code=0 if expected else 4)
            row.update(python_accept=expected,native_accept=verdict['code']==0)
            for field,value in verdict.get('exact',{}).items():
                assert Fraction(value)==Fraction(v['verdict'][field])
        elif 'lossless' in v:
            for orig,new,decoded,actual in zip(v['original'],out['identities'],v['decoded'],out['words'],strict=True):
                assert all(orig[k]==new[k] for k in ('entry','counts','aux','event'))
                if decoded is None:
                    assert new['native']==orig['native']
                else:
                    assert actual==words(decoded)
        rows.append(row)
    with (root/'golden/comparison.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for r in rows for k in r)),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
    print(len(rows),'golden files and',len(manifest),'baseline hashes checked')
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as d:
        check(sys.argv[1],Path(d))
