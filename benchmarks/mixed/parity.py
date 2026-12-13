"""Full Python reference encoding vs archived native-supported candidate."""
from run import *
def source():
    return (e for e,_ in windows(path,Scope(count=1000),tick))
assert digest(path)==TOKEN
b,acct,times,log=encode(source(),1000,'1',tick)
assert b==(tmp/'combined-1-strict.mxb').read_bytes()
stats=audit(b,source(),tick)
print('Full Python and persistent PX5 matched',len(b),hashlib.sha256(b).hexdigest(),stats['objects'],stats['pairs'])
