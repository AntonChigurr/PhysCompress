size_t cost(const Col& a){size_t n=0;for(auto& b:a)n+=b.size();return n;}
Col raw(const Event& e){
    Col a;var(a[0],4*e.size()+3);
    for(auto p:e){dbl(a[1],p.mu);dbl(a[2],p.q);dbl(a[2],p.x);dbl(a[2],p.y);}
    return a;
}
bool features(const Event& e){
    if(e.size()<2)return false;
    double x=e[0].x,u=x,y=e[0].y,v=y;
    for(size_t i=0;i<e.size();i++){
        auto a=e[i];x=min(x,a.x);u=max(u,a.x);y=min(y,a.y);v=max(v,a.y);
        for(size_t j=0;j<i;j++)if((a.x==e[j].x&&a.y==e[j].y)||
            (e.size()>=8&&hypot(a.x-e[j].x,a.y-e[j].y)<.006))return true;
    }
    return max(u-x,v-y)<.04;
}
double square(double v){return pow(v,2.);}
double approx(Particle p,Particle r){
    return p.q*r.q*(square(p.x-r.x)+square(p.y-r.y))+p.mu*r.q/p.q+r.mu*p.q/r.q;
}
bool feasible(const Event& a,const Event& b,double eps){
    for(size_t i=0;i<a.size();i++)for(size_t j=i+1;j<a.size();j++){
        double x=approx(a[i],a[j]);
        if(abs(approx(b[i],b[j])-x)>eps*x)return false;
    }
    return true;
}
vector<Triple> plans(const Event& e,double eps){
    vector<Triple> result;
    auto add=[&](Triple v){if(find(result.begin(),result.end(),v)==result.end())result.push_back(v);};
    double du=0,dx=0,dy=0,weight=0;
    for(size_t i=0;i<e.size();i++)for(size_t j=i+1;j<e.size();j++){
        auto [q,x,y,m]=e[i];auto [r,u,v,n]=e[j];
        double a=q*r*(square(x-u)+square(y-v)),b=m*r/q,c=n*q/r,z=a+b+c;
        if(!isfinite(z))return {};
        if(z){
            du=max({du,abs(a-b+c)/z,abs(a+b-c)/z});
            dx=max(dx,2*q*r*abs(x-u)/z);dy=max(dy,2*q*r*abs(y-v)/z);
            weight+=a/z;
        }
    }
    auto bits=[&](double v,int lo){return int(clamp(ceil(log2(max(1.,v/eps))),double(lo),40.));};
    int q=bits(.52,6),a=bits(1,9);
    Triple w={bits(du,6),bits(dx,9),bits(dy,9)};
    add(w);
    for(int i=0;i<3;i++){auto v=w;v[i]=max(i?9:6,v[i]-2);add(v);}
    if(weight/max(1.,double(e.size()*(e.size()-1)/2))<.25)add({q,9,9});
    for(int i:{0,1,2,4,8,16,24})add({min(40,q+min(i,6)),min(40,a+i),min(40,a+i)});
    return result;
}
struct Centers{
    vector<unsigned> ids;vector<XY> org;
    Centers(const Event& e,int mode){
        vector<XY> lo,hi;
        for(auto p:e){
            unsigned i=0;
            if(mode>=5)while(i<org.size()&&(mode==6?hypot(p.x-org[i][0],p.y-org[i][1])>=.08:
                p.x!=org[i][0]||p.y!=org[i][1]))++i;
            if(i==org.size()){org.push_back({p.x,p.y});lo.push_back(org.back());hi.push_back(org.back());}
            ids.push_back(i);
            for(int j=0;j<2;j++){lo[i][j]=min(lo[i][j],p.axis(j+1));hi[i][j]=max(hi[i][j],p.axis(j+1));}
        }
        for(size_t i=0;i<org.size();i++)for(int j=0;j<2;j++)org[i][j]=mode?lo[i][j]/2+hi[i][j]/2:0.;
    }
};
Col record(const Event& e,const Centers& centers,int mode,Triple k){
    Col a;B& meta=a[0];
    bool same=true;
    for(auto p:e)if(p.mu!=e.front().mu)same=false;
    int tag=same?(e.front().mu?1:0):2;
    var(meta,e.size()*4+tag);
    if(tag==1)dbl(a[1],e.front().mu);
    if(tag==2)for(auto p:e)dbl(a[1],p.mu);
    array<vector<unsigned>,3> codes;
    Triple widths{};
    size_t escapes=0;
    for(size_t i=0;i<e.size();i++){
        auto [x,y]=centers.org[centers.ids[i]];
        array<double,3> delta{log2(e[i].q),e[i].x-x,e[i].y-y};
        for(int j=0;j<3;j++){
            double z=nearbyint(ldexp(delta[j],k[j]));
            if(!isfinite(z)||z< -2147483648.||z>2147483647.){
                var(a[2],3*i+j);dbl(a[2],e[i].axis(j));++escapes;z=0;
            }
            unsigned value=zig(int64_t(z));
            codes[j].push_back(value);widths[j]=max(widths[j],int(bit_width(value)));
        }
    }
    bool simple=!mode&&!escapes&&k[1]==k[2]&&k[0]<=13&&k[1]<=24&&widths[0]<=k[0]+4&&
        widths[1]<=k[1]+1&&widths[2]<=k[2]+1;
    if(simple){
        auto shifted=codes[0];
        for(auto& v:shifted){v=zig(unzig(v)-(3<<k[0]));if(v>=(1u<<(k[0]+3)))simple=false;}
        if(simple){codes[0]=shifted;widths={k[0]+3,k[1]+1,k[2]+1};}
    }
    if(simple)put(meta,(k[0]-6)*16+k[1]-9);
    else{
        put(meta,128+mode);put(meta,0);
        for(int x:k)put(meta,x);
        for(int x:widths)put(meta,x);
        if(mode>=5){var(meta,centers.org.size());pack(meta,centers.ids,int(bit_width(centers.org.size()-1)));}
        if(mode)for(auto p:centers.org){dbl(meta,p[0]);dbl(meta,p[1]);}
        var(meta,escapes);
    }
    for(int j=0;j<3;j++)pack(a[j+3],codes[j],widths[j]);
    return a;
}
Col generate(const Event& e,const Bounds& g,bool fast){
    need(e.size()<=256,"PX5 event limit",5);
    if(e.empty())return raw(e);
    Cache cache(e,g);Col best=raw(e);
    vector<int> modes{0};if(fast&&features(e))modes={0,1,6,9};
    double eps=g.eps.convert_to<double>();
    auto proposals=plans(e,eps);
    for(int mode:modes){
        Centers c(e,mode);
        for(auto k:proposals){
            auto start=Clock::now();
            auto a=record(e,c,mode,k);
            times.quant+=elapsed(start);
            if(cost(a)>=cost(best))continue;
            array<Reader,6> r;array<Reader*,6> streams{};
            for(int i=0;i<6;i++){r[i]={a[i]};streams[i]=&r[i];}
            Decoded trial;
            try{restore(streams,trial);}catch(const Error&){break;}
            auto& out=trial.events.front();
            if(feasible(e,out,eps)&&cache.check(out))best=std::move(a);
        }
    }
    return best;
}
B encode(const Events& src,const Bounds& g,bool fast){
    need(src.size()<=65535,"event limit",5);
    B b="PX5";put(b,10);put(b,src.size(),2);
    for(size_t start=0;start<src.size();start+=64){
        progress(start,src.size());Col cols;
        auto t=Clock::now();
        vector<Col> records(min<size_t>(64,src.size()-start));
        vector<double> costQ(records.size());
        parallelEvents(records.size(),[&](size_t i){
            auto before=times.quant;
            records[i]=generate(src[i+start],g,fast);
            costQ[i]=times.quant-before;
        });
        if(lanes>1&&records.size()>1)times.quant+=accumulate(costQ.begin(),costQ.end(),0.);
        for(auto& rec:records){
            for(int j=0;j<6;j++)cols[j]+=rec[j];
        }
        times.generation+=elapsed(t);
        t=Clock::now();
        for(auto& col:cols){var(b,col.size());b+=transform(col,2,false);}
        times.serialize+=elapsed(t);
    }
    put(b,crc(b),4);
    auto t=Clock::now();auto result=wrap(b);times.wrap+=elapsed(t);
    return result;
}
