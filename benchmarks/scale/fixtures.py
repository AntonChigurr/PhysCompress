"""Create two explicitly related parser fixtures using only the pinned pilot."""
from benchmarks.scale.runner import HERE,load,canonical,sha,mxb,Path,check
def make(path,folder):
    data=path.read_bytes()
    check(sha(data)==mxb.TOKEN,'Pilot required')
    policies=load(HERE/'policies.json')[:1]
    plan=load(HERE/'split.json')
    for i,w in enumerate(plan):
        suffix=('fixture-'+str(i)).encode()
        blob=data+suffix
        target=folder/(suffix.decode()+'.root')
        target.write_bytes(blob)
        p=dict(policies[0]['policy'],source=sha(blob),id=suffix.decode(),
               review='Development fixture only, identical ROOT prefix and ASCII trailer named by id',
               parent=mxb.TOKEN)
        key=sha(canonical(p))
        policies.append(dict(policy=p,digest=key))
        w.update(file=p['id'],sha=p['source'],policy=key)
        print(key,p['source'])
    (HERE/'policies.json').write_bytes(canonical(policies)+b'\n')
    (HERE/'fixtures.json').write_bytes(canonical(plan)+b'\n')
if __name__=='__main__':
    import sys
    make(Path(sys.argv[1]),Path(sys.argv[2]))
