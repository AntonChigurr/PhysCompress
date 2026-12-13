"""Explicit optional test, independent of the core pytest discovery path."""
from .campaign import settings
from .trial import *
from .codec import encode_field,decode_field,bridge
import ctypes as ct


def main():
    guard()
    x=np.linspace(-2.,2.,6011,dtype="<f4")
    for name in ("sz","szRel","qpet","zfp","zfpPrecision","zfpRate","zfpExact"):
        param=settings()[name if name=="zfpExact" else name+"-1"][2]
        p=param if isinstance(param,list) else [param]*3
        buf=encode_field(x,name,p,1)
        restored=decode_field(buf,len(x),name)
        check(x.dtype==restored.dtype and len(x)==len(restored),name)
        check(encode_field(x,name,p,1)==buf,"determinism")
        err=max(abs(x.astype(float)-restored))
        if name in ("zfp","sz"):
            check(err<=p[1],"ABS")
        if name=="szRel":
            check(err<=p[1]*float(np.ptp(x)),"REL")
        if name=="qpet":
            check(max(abs(x.astype(float)**2-restored.astype(float)**2))<=p[1],"QoI")
        if name=="zfpExact":
            check(x.tobytes()==restored.tobytes(),"ZFP reversible")
        print(name,len(buf),err)
    for bits in (5,14,23):
        data=x.copy()
        bridge().ath(ct.c_void_p(data.ctypes.data),len(x),bits)
        check(not np.any(data.view("<u4") & ((1<<(23-bits))-1)),"rounding mask")
    print("8 optional method checks passed")


if __name__=="__main__":
    main()
