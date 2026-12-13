// Compile against the unmodified tagged ROOT coordinate headers.
#include "Math/GenVector/PtEtaPhiM4D.h"
#include <iomanip>
#include <iostream>
#include <bit>
#include <cstdint>
using P=ROOT::Math::PtEtaPhiM4D<double>;
int main(){
    double t,h,f,m;
    std::cout<<"entry,ordinal,kind,pt,eta,phi,m,accessor_m,mu,E,energy_word,guard\n";
    int e,i,k;
    while(std::cin>>e>>i>>k>>t>>h>>f>>m){
        if(k==1)m=105.6583715;
        P a(t,h,f,m),b;
        b.SetPt(t);b.SetEta(h);b.SetPhi(f);b.SetM(m);
        if(a.E()!=b.E()||a.M()!=b.M()||b.M2()!=a.M2())return 1;
        std::cout<<std::setprecision(17)<<e<<','<<i<<','<<k<<','<<t<<','<<h<<','<<f<<','<<m<<','
                 <<b.M()<<','<<b.M2()<<','<<b.E()<<','<<std::hex<<std::bit_cast<uint64_t>(b.E())
                 <<std::dec<<','<<(m!=b.M())<<'\n';
    }
}
