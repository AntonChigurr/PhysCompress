"""Arb ball arithmetic on exact input words. Energies in GeV."""
from flint import arb,ctx
import math
import struct

ctx.prec=160
F32=struct.Struct("<f")


def source(row):
    if len(row)!=4:
        raise ValueError("missing_total_energy_and_mass")
    pt,eta,phi,m=map(float,row)
    if not all(map(math.isfinite,(pt,eta,phi,m))):
        raise ValueError("nonfinite")
    if m<0:
        raise ValueError("negative_m")
    if pt<=0 or abs(phi)>math.pi+1e-6:
        raise ValueError("invalid_pt_mass_or_phi")
    if abs(eta)>700:
        raise ValueError("extreme_eta")
    t=arb(pt)/1000
    z=t*arb(eta).sinh()
    mu=(arb(m)/1000)**2
    transverse=t*t+mu
    energy=(transverse+z*z).sqrt()
    q=transverse/(energy-z) if eta<0 else energy+z
    if not q>arb(1e-300):
        raise ValueError("near_zero_or_uncertain_q")
    return q,t*arb(phi).cos()/q,t*arb(phi).sin()/q,mu


def convert(row):
    a=source(row)
    point=tuple(map(float,a))
    if not all(math.isfinite(v) for v in point):
        raise ValueError("overflow")
    if any(v==0 and not ball.is_zero() for v,ball in zip(point,a)):
        raise ValueError("underflow_or_uncertain_zero")
    return point


def project(event):
    points=[]
    reasons=[]
    for j,group in enumerate(event.groups):
        for i,row in enumerate(group):
            try:
                points.append(convert(row))
            except (ValueError,ArithmeticError) as ex:
                reasons.append((j,i,str(ex)))
    if len(points)>256:
        reasons.append((-1,-1,"codec_size"))
    return (None if reasons else tuple(points)),reasons


def cart(p):
    q,x,y,m=p
    r=q*(x*x+y*y)+m/q
    return (q+r)/2,q*x,q*y,(q-r)/2


def export(point):
    q,x,y,m=map(arb,point)
    e,a,b,z=cart((q,x,y,m))
    pt=(a*a+b*b).sqrt()
    if not pt>0:
        raise ValueError("undefined_direction")
    row=(float(pt*1000),float((z/pt).asinh()),float(arb.atan2(b,a)),
         F32.unpack(F32.pack(float(m.sqrt()*1000)))[0])
    if not all(map(math.isfinite,row)):
        raise ValueError("export_overflow")
    return row


def cross(a,b):
    q,x,y,m=a
    r,u,v,n=b
    return q*r*((x-u)**2+(y-v)**2)+m*r/q+n*q/r


def decide(lhs,rhs):
    if lhs<=rhs:
        return "pass"
    if lhs>rhs:
        return "fail"
    return "unresolved"


def external(rows,initial,reconstructed,exported,g):
    from itertools import combinations
    original=[source(p) for p in rows]
    converted=[tuple(map(arb,p)) for p in initial]
    decoded=[tuple(map(arb,p)) for p in reconstructed]
    final=[source(p) for p in exported]
    eps=arb(g.epsilon.numerator)/g.epsilon.denominator
    status=set()
    metrics={}
    def add(key,x):
        metrics[key]=max(metrics.get(key,0.),float(abs(x)))
    for i,(a,b,c,d) in enumerate(zip(original,converted,decoded,final,strict=True)):
        same=F32.pack(rows[i][3])==F32.pack(exported[i][3])
        status.add("pass" if same else "fail")
        for key,u,v in (("conversion",a,b),("compression",b,c),("export",c,d),("total",a,d)):
            add(key+"_mu",0 if key=="total" and same else u[3]-v[3])
            add(key+"_q",v[0]/u[0]-1)
            add(key+"_slope",abs(u[1]-v[1]).max(abs(u[2]-v[2])))
        status.update([decide(100*a[0],101*d[0]),decide(100*d[0],101*a[0]),
                       decide(1000*abs(a[1]-d[1]),arb(1)),decide(1000*abs(a[2]-d[2]),arb(1))])
    for i,j in combinations(range(len(original)),2):
        a,b,c,d=[cross(group[i],group[j]) for group in (original,converted,decoded,final)]
        status.add(decide(abs(d-a),eps*a))
        for key,u,v in (("conversion",a,b),("compression",b,c),("export",c,d),("total",a,d)):
            add(key+"_pair_abs",u-v)
            if u>0:
                add(key+"_pair_rel",(u-v)/u)
    return ("fail" if "fail" in status else "unresolved" if "unresolved" in status else "pass"),metrics
