using Col=array<B,6>;
using Triple=array<int,3>;
using XY=array<double,2>;
int64_t unzig(unsigned x){return x%2?-int64_t(x/2)-1:int64_t(x/2);}
unsigned zig(int64_t x){return unsigned(x<0?-2*x-1:2*x);}
void restore(array<Reader*,6> c,Decoded& out){
    auto& r=*c[0];auto& m=*c[1];auto& esc=*c[2];
    auto& cost=out.costs;
    size_t start=r.v.size();
    int tag=r.number(),n=tag/4;tag%=4;
    need(n<=256&&(n||tag==3));
    vector<int> ids(n);
    vector<XY> org(1);
    Triple k{},w{};
    int pred=0,count=0,base=0;
    if(tag!=3){
        int t=r.byte();
        if(t<128){
            k={6+t/16,9+t%16,9+t%16};
            w={k[0]+3,k[1]+1,k[2]+1};base=3;
        }else{
            need(t<=137);pred=r.byte();need(pred<=4);
            for(auto& a:k){a=r.byte();need(a<=48);}
            for(auto& a:w){a=r.byte();need(a<=32);}
            if(t>=133){
                int groups=r.number();need(groups>=1&&groups<=n);org.resize(groups);
                Bits b{r};set<int> seen;
                for(auto& i:ids){i=int(b.read(int(bit_width(unsigned(groups-1)))));need(i<groups);seen.insert(i);}
                b.finish();need(int(seen.size())==groups);
            }
            if(t>128)for(auto& a:org)for(auto& x:a){x=r.real();need(isfinite(x));}
            if(pred==1||pred==2){base=bit_cast<int16_t>(uint16_t(r.get(2)));need(base>=-1074&&base<=1024);}
            count=r.number();need(count<=3*n);
        }
    }
    cost["metadata"]+=start-r.v.size();
    Event e(n);
    double common=tag==1?m.real():0;
    for(auto& p:e)p.mu=tag>=2?m.real():common;
    cost["mass"]+=8*(tag>=2?n:tag);
    if(tag==3){
        for(auto& p:e){p.q=esc.real();p.x=esc.real();p.y=esc.real();}
        cost["escape"]+=24*n;out.append(std::move(e),all(n));return;
    }
    Mask mask;map<int,double> literal;
    start=esc.v.size();
    while(count--){
        int z=esc.number();need(z<3*n&&!literal.count(z));mask.push_back(z);literal[z]=esc.real();
    }
    cost["escape"]+=start-esc.v.size();
    vector<array<int64_t,3>> vals(n);
    for(int a=0;a<3;a++){
        Bits b{*c[a+3]};
        for(auto& row:vals)row[a]=unzig(b.read(w[a]));
        b.finish();cost[a?"angles":"energy"]+=(n*w[a]+7)/8;
    }
    vector<int64_t> last(org.size());
    for(int i=0;i<n;i++){
        auto [q,x,y]=vals[i];int key=pred==4?ids[i]:0;
        if(pred>=3)q+=last[key];
        last[key]=q;
        auto [ox,oy]=org[ids[i]];
        e[i].q=literal.count(3*i)?literal[3*i]:pred==1?ldexp(double(q),base-k[0]):pow(2.,base+ldexp(double(q),-k[0]));
        e[i].x=literal.count(3*i+1)?literal[3*i+1]:ox+ldexp(double(x),-k[1]);
        e[i].y=literal.count(3*i+2)?literal[3*i+2]:oy+ldexp(double(y),-k[2]);
    }
    out.append(std::move(e),std::move(mask));
}
void pxread(Reader r,Decoded& out){
    out.format="PX5";out.costs["headers"]+=10;
    need(r.take(3)=="PX5");
    int flag=r.byte(),total=int(r.get(2));need(flag/8<3&&flag%8<=5);
    int block=16<<(2*(flag/8));
    for(int i=0;i<total;i+=block){
        int layout=flag%8;
        if(layout==5){layout=r.byte();out.costs["headers"]++;}
        need(layout<=4);
        Col data;array<Reader,6> readers{};array<Reader*,6> ptr{};
        ptr.fill(&r);
        if(layout)for(int j=0;j<6;j++){
            size_t pos=r.v.size();int length=r.number();need(length<=1<<24);
            out.costs["headers"]+=pos-r.v.size();
            auto col=r.take(length);
            if(layout==4&&!j){
                Reader runs{col};
                while(!runs.v.empty()){
                    int run=runs.number();need(run>0&&run<=65536-int(data[j].size()));
                    data[j].append(run,char(runs.byte()));
                }
                out.costs["metadata"]+=int64_t(length)-int64_t(data[j].size());
            }else data[j]=transform(col,layout,true);
            readers[j]={data[j]};ptr[j]=&readers[j];
        }
        for(int j=0;j<min(block,total-i);j++)restore(ptr,out);
        for(auto a:readers)a.end();
    }
    r.end();
}
