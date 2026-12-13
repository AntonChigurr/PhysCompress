// Isolated x86-64 SSE2 experiment. No changes to codec dispatch.
#include <chrono>
#include <fstream>
#include <iostream>
#include <string>
#include <stdexcept>
#include <emmintrin.h>
using namespace std;
void shuffle(const string& input,string& out,bool simd){
    size_t k=0;
    for(size_t col=0;col<8;col++){
        size_t j=0;
        if(simd)for(;j+16*8<=input.size();j+=16*8){
            __m128i a[8];
            for(size_t i=0;i<8;i++){
                auto x=_mm_loadu_si128(reinterpret_cast<const __m128i*>(input.data()+j+i*16));
                a[i]=_mm_and_si128(_mm_srl_epi64(x,_mm_cvtsi32_si128(int(8*col))),_mm_set1_epi64x(255));
            }
            for(int i=0;i<4;i++)a[i]=_mm_castps_si128(_mm_shuffle_ps(_mm_castsi128_ps(a[2*i]),_mm_castsi128_ps(a[2*i+1]),0x88));
            auto packed=_mm_packus_epi16(_mm_packs_epi32(a[0],a[1]),_mm_packs_epi32(a[2],a[3]));
            _mm_storeu_si128(reinterpret_cast<__m128i*>(out.data()+k),packed);
            k+=16;
        }
        for(j+=col;j<input.size();j+=8)out[k++]=input[j];
    }
}
int main(int argc,char** argv){
    if(argc!=2)return 1;
    ifstream f(argv[1],ios::binary);
    string in((istreambuf_iterator<char>(f)),{}),out(in.size(),0),ref=out;
    if(in.empty())return 1;
    shuffle(in,ref,false);
    cout<<"rep,mode,bytes,seconds"<<endl;
    for(int rep=0;rep<4;rep++)for(int mode=0;mode<2;mode++){
        auto start=chrono::steady_clock::now();
        for(int i=0;i<1000;i++){
            shuffle(in,out,mode!=0);
            if(out!=ref)throw runtime_error("shuffle difference");
        }
        cout<<rep<<","<<(mode?"SSE2":"scalar")<<","<<in.size()<<","<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<endl;
    }
}
