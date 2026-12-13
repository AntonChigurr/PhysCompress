#include <SZ3/api/sz.hpp>
#include "CxxUtils/FloatCompressor.h"
#include <cstring>
extern "C" void ath(float *p, int n, int bits) {
    CxxUtils::FloatCompressor c(bits);
    for(int i=0;i<n;++i) p[i]=c.reduceFloatPrecision(p[i]);
}
extern "C" int pack33(float *p,int n,double eb,int rel,char *out,int cap) {
    try {
        SZ3::Config c(n);
        c.errorBoundMode = rel ? SZ3::EB_REL : SZ3::EB_ABS;
        c.absErrorBound=c.relErrorBound=eb;
        c.cmprAlgo=SZ3::ALGO_INTERP_LORENZO;
        c.openmp=false;
        size_t size=0;
        auto bytes=SZ_compress<float>(c,p,size);
        if(size <= size_t(cap)) std::memcpy(out,bytes,size);
        delete[] bytes;
        return size<=size_t(cap) ? int(size) : -1;
    } catch (...) {return -1;}
}
extern "C" int unpack33(const char *p,int size,float *out,int n) {
    try {
        SZ3::Config c;
        float *decoded=nullptr;
        SZ_decompress<float>(c,p,size,decoded);
        if(c.num==size_t(n)) std::memcpy(out,decoded,n*sizeof(float));
        delete[] decoded;
        return c.num==size_t(n);
    } catch (...) {return 0;}
}
