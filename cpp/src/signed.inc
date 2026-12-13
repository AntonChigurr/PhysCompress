// Version 1. All supplied endpoints are signed 256-bit grid integers.
// Reference and difference share the same positive denominator.
struct BoxSum {
    I lo,hi,dl,dh;
    void add(const BoxSum& b){
        lo+=b.lo;hi+=b.hi;dl+=b.dl;dh+=b.dh;
    }
};
J signedBoxes(View data,const Bounds& g){
    Reader r{data};
    need(r.byte()==1,"signed protocol");
    unsigned n=unsigned(r.byte()),fixed=unsigned(r.byte());
    need(n>=2&&n<=8&&fixed<(1u<<n),"signed scope");
    auto integer=[&]()->I{
        I value=0;
        for(int i=0;i<4;++i)value+=I(r.get(8))<<(64*i);
        if(bit_test(value,255))value-=I(1)<<256;
        return value;
    };
    auto interval=[&](){
        BoxSum a{integer(),integer(),integer(),integer()};
        need(a.lo<=a.hi&&a.dl<=a.dh,"bad enclosure");
        return a;
    };
    BoxSum terms[8][8];
    for(unsigned j=0;j<n;j++)for(unsigned i=0;i<=j;i++){
        auto a=interval();
        if(i==j||((fixed>>i)&(fixed>>j)&1))need(a.dl==0&&a.dh==0,"fixed difference");
        terms[i][j]=std::move(a);
    }
    r.end();
    auto en=numerator(g.eps),ed=denominator(g.eps);
    vector<BoxSum> sums(size_t(1)<<n);
    unsigned checked=0;
    for(unsigned mask=1;mask<sums.size();mask++){
        unsigned j=unsigned(bit_width(mask)-1);
        auto sub=mask^(1u<<j);
        auto& a=sums[mask];
        a=sums[sub];a.add(terms[j][j]);
        for(unsigned i=0;i<j;++i)if((sub>>i)&1)a.add(terms[i][j]);
        if(!sub||!(mask&~fixed))continue;
        ++checked;
        I lower=0;
        if(a.lo>0)lower=a.lo;
        if(a.hi<0)lower=-a.hi;
        I error=max(abs(a.dl),abs(a.dh));
        if(error*ed>lower*en)return {{"pass",false},{"checked",checked}};
    }
    return {{"pass",true},{"checked",checked}};
}
