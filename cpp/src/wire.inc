void put(B& b,uint64_t v,int n=1){for(int i=0;i<n;i++){b+=char(v&255);v>>=8;}}
void var(B& b,size_t v){need(v<(1u<<28));while(v>=128){put(b,128+v%128);v>>=7;}put(b,v);}
void dbl(B& b,double v){put(b,word(v),8);}
uint32_t crc(View b){
    uint32_t c=~0u;
    for(unsigned char x:b){c^=x;for(int i=0;i<8;i++)c=(c>>1)^((c&1)?0xedb88320u:0u);}
    return ~c;
}
struct Reader{
    View v;
    View take(size_t n){need(n<=v.size(),"truncated");auto b=v.substr(0,n);v.remove_prefix(n);return b;}
    uint64_t get(int n){uint64_t a=0;int shift=0;for(unsigned char x:take(n)){a|=uint64_t(x)<<shift;shift+=8;}return a;}
    int byte(){return int(get(1));}
    unsigned u32(){return unsigned(get(4));}
    double real(){return bit_cast<double>(get(8));}
    int number(){
        int x=0;for(int i=0;i<4;i++){int b=byte();x|=(b&127)<<(7*i);if(b<128){need(!i||b);return x;}}
        throw Error(2,"varint");
    }
    void end(){need(v.empty(),"trailing data");}
};
struct Bits{
    Reader& r;int left=0,b=0;
    unsigned read(int w){
        need(w>=0&&w<=32);unsigned a=0;
        while(w--){if(!left){left=8;b=r.byte();}a=2*a+((b>>--left)&1);}
        return a;
    }
    void finish(){need(!(b&((1<<left)-1)),"padding");}
};
void pack(B& b,const vector<unsigned>& codes,int w){
    uint64_t a=0;int bits=0;
    for(auto x:codes){
        need(w<=32&&x<(1ULL<<w));a=(a<<w)|x;bits+=w;
        while(bits>=8){bits-=8;put(b,a>>bits);}
    }
    if(bits)put(b,a<<(8-bits));
}
B wrap(View b){
    B z(ZSTD_compressBound(b.size()),0);
    unique_ptr<ZSTD_CCtx,decltype(&ZSTD_freeCCtx)> ctx(ZSTD_createCCtx(),ZSTD_freeCCtx);
    need(bool(ctx),"zstd allocation",5);
    ZSTD_CCtx_setParameter(ctx.get(),ZSTD_c_compressionLevel,3);
    ZSTD_CCtx_setParameter(ctx.get(),ZSTD_c_checksumFlag,1);
    auto n=ZSTD_compress2(ctx.get(),z.data(),z.size(),b.data(),b.size());
    need(!ZSTD_isError(n),"zstd encode",7);z.resize(n);return z;
}
B unwrap(View blob){
    if(!blob.starts_with("\x28\xb5\x2f\xfd"))return B(blob);
    auto n=ZSTD_getFrameContentSize(blob.data(),blob.size());
    need(n&&n<=limit&&ZSTD_findFrameCompressedSize(blob.data(),blob.size())==blob.size(),"Zstd length");
    B b(size_t(n),0);
    need(ZSTD_decompress(b.data(),b.size(),blob.data(),blob.size())==n,"Zstd decode");
    if(b.starts_with("PHYC"))need(blob[4]&4,"Zstd checksum");
    return b;
}
Reader checked(View b){
    need(b.size()>=4);
    auto body=b.substr(0,b.size()-4);
    need(crc(body)==Reader{b.substr(body.size())}.u32(),"CRC");return {body};
}
B transform(View data,int layout,bool inverse){
    if(layout==2){
        B b(data.size(),0);size_t k=0;
        for(size_t i=0;i<8;i++)for(size_t j=i;j<data.size();j+=8){
            if(inverse)b[j]=data[k++];else b[k++]=data[j];
        }
        return b;
    }
    if(layout==3){
        B b(data.size(),0);
        for(size_t j=0;j<data.size();j++)for(size_t i=0;i<8;i++){
            size_t k=i*data.size()+j;
            b[j]=char((unsigned char)b[j]|(((data[k/8]>>(7-k%8))&1)<<(7-i)));
        }
        return b;
    }
    return B(data);
}
B hexify(View b){B h;for(unsigned char c:b){h+="0123456789abcdef"[c>>4];h+="0123456789abcdef"[c&15];}return h;}
B unhex(View b){
    need(b.size()%2==0);B out;
    auto val=[](char c){if(c>='0'&&c<='9')return c-'0';need(c>='a'&&c<='f');return c-'a'+10;};
    for(size_t i=0;i<b.size();i+=2)out+=char(16*val(b[i])+val(b[i+1]));
    return out;
}
B words(const Event& a){B b;for(auto p:a){dbl(b,p.q);dbl(b,p.x);dbl(b,p.y);dbl(b,p.mu);}return b;}
struct Decoded{
    Events events;vector<Mask> masks;
    map<B,int64_t> costs;B format;
    J identities=J::array();
    size_t particles=0;
    void append(Event e,Mask m){
        particles+=e.size();need(particles<=1000000&&events.size()<100000,"count limit",5);
        for(auto p:e)domain(p);
        events.push_back(std::move(e));masks.push_back(std::move(m));
    }
};
Mask all(size_t n){Mask a(n*3);iota(a.begin(),a.end(),0);return a;}
