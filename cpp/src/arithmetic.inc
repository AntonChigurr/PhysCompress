static_assert(sizeof(double)==8 && numeric_limits<double>::is_iec559);
uint64_t word(double x){return bit_cast<uint64_t>(x);}
void domain(Particle p){
    need(isfinite(p.q)&&p.q>0&&isfinite(p.x)&&isfinite(p.y)&&isfinite(p.mu)&&!signbit(p.mu),"canonical domain");
}
struct Dyad{
    int64_t m; int e;
    explicit Dyad(double x){
        need(isfinite(x),"nonfinite");
        uint64_t u=word(x),a=u&((1ULL<<52)-1);
        int b=int((u>>52)&2047);
        if(b)a|=1ULL<<52;
        int k=a?countr_zero(a):0;
        m=int64_t(a>>k);if(u>>63)m=-m;
        e=a?max(1,b)-1075+k:0;
    }
    I scaled(int k)const{need(k+e>=0);return I(m)<<(k+e);}
};
R exact(double x){
    Dyad d(x);
    int k=max(0,-d.e);
    return R(d.scaled(k),I(1)<<k);
}
struct Fraction{
    I a=0,b=1;
    void update(I n,I d){if(n*b>a*d){a=std::move(n);b=std::move(d);}}
    string str()const{return R(a,b).str();}
};
struct Bounds{
    R eps=R(1,100),factor=R(101,100),slope=R(1,1000);
};
struct Stats{
    Fraction rel,absolute,x,y,q{1,1};
    size_t count=0;
    J report()const{return {{"pairs",count},{"max_relative",rel.str()},{"max_absolute",absolute.str()},
        {"max_x",x.str()},{"max_y",y.str()},{"max_q_factor",q.str()}};}
};
struct Point{I q,x,y,m,sq;};
struct Term{I a,b;};
static Term cross(const Point& p,const Point& t){
    I x=p.x-t.x,y=p.y-t.y;
    return {p.sq*t.sq*(x*x+y*y)+p.m*t.sq+t.m*p.sq,p.q*t.q};
}
// Common dyadic scale D. q,x,y multiply by D and mu by D^4.
// C = numerator / (Q_i Q_j D^4). Cache keys include the scale.
struct Cache{
    Event src,good;
    vector<Point> original;
    map<pair<size_t,size_t>,Term> refs;
    int scale=-1;
    Bounds g;
    Cache(const Event& e,const Bounds& limits):src(e),g(limits){for(auto p:e)domain(p);}
    bool check(const Event& out,const Mask& escapes={},Stats* stats=nullptr,size_t event=0){
        auto start=Clock::now();
        auto bad=[&](string message,size_t i){
            if(stats)throw Error(4,"event "+to_string(event)+" particle "+to_string(i)+" "+message);
            return false;
        };
        if(out.size()!=src.size())return bad("boundary",0);
        for(int k:escapes){
            size_t i=size_t(k/3);
            if(i>=out.size()||word(out[i].axis(k%3))!=word(src[i].axis(k%3)))return bad("escape",i);
        }
        int s=0;
        for(const Event* list:array<const Event*,2>{&src,&out})for(auto p:*list){
            domain(p);
            s=max({s,-Dyad(p.q).e,-Dyad(p.x).e,-Dyad(p.y).e,(-Dyad(p.mu).e+3)/4});
        }
        auto prepare=[&](const Event& e){
            vector<Point> a;a.reserve(e.size());
            for(auto p:e){
                I q=Dyad(p.q).scaled(s);
                a.push_back({q,Dyad(p.x).scaled(s),Dyad(p.y).scaled(s),Dyad(p.mu).scaled(4*s),q*q});
            }
            return a;
        };
        if(scale!=s){original=prepare(src);refs.clear();scale=s;}
        auto now=prepare(out);
        I D=I(1)<<s;
        I fn=numerator(g.factor),fd=denominator(g.factor),sn=numerator(g.slope)*D,sd=denominator(g.slope);
        vector<bool> change(out.size(),true);
        for(size_t i=0;i<out.size();i++){
            if(!stats&&good.size()==out.size()&&good[i]==out[i]){change[i]=false;continue;}
            auto& p=original[i];auto& t=now[i];
            if(p.m!=t.m)return bad("mass",i);
            I h=max(p.q,t.q),l=min(p.q,t.q),x=abs(p.x-t.x),y=abs(p.y-t.y);
            if(h*fd>l*fn)return bad("q",i);
            if(x*sd>sn||y*sd>sn)return bad("slope",i);
            if(stats){stats->x.update(x,D);stats->y.update(y,D);stats->q.update(h,l);}
        }
        if(stats)times.prep+=elapsed(start);
        start=Clock::now();
        I en=numerator(g.eps),ed=denominator(g.eps);
        for(size_t i=0;i<out.size();i++)for(size_t j=0;j<i;j++){
            if(!change[i]&&!change[j])continue;
            Term ref;
            if(stats)ref=cross(original[i],original[j]);
            else{
                auto [it,fresh]=refs.try_emplace({i,j});
                if(fresh)it->second=cross(original[i],original[j]);
                ref=it->second;
            }
            Term val=cross(now[i],now[j]);
            I base=ref.a*val.b;
            I diff=compact?I(abs(base-val.a*ref.b)):I(abs(ref.a*val.b-val.a*ref.b));
            if(diff*ed>en*base)return bad("pair with "+to_string(j),i);
            if(stats){
                ++stats->count;
                if(base!=0)stats->rel.update(diff,base);
                stats->absolute.update(diff,(ref.b*val.b)<<(4*s));
            }
        }
        if(stats)times.pairs+=elapsed(start);
        else good=out;
        return true;
    }
};
Stats verify(const Events& src,const Events& dst,const vector<Mask>& masks,const Bounds& g){
    need(src.size()==dst.size()&&src.size()==masks.size(),"event count",4);
    Stats s;
    if(lanes>1&&src.size()>1){
        for(size_t begin=0;begin<src.size();begin+=64){
            progress(begin,src.size());
            vector<Stats> partial(min<size_t>(64,src.size()-begin));
            parallelEvents(partial.size(),[&](size_t k){
                auto i=k+begin;
                Cache(src[i],g).check(dst[i],masks[i],&partial[k],i);
            });
            for(auto& p:partial){
                s.count+=p.count;
                for(auto f:{&Stats::rel,&Stats::absolute,&Stats::x,&Stats::y,&Stats::q})
                    (s.*f).update((p.*f).a,(p.*f).b);
            }
        }
        return s;
    }
    for(size_t i=0;i<src.size();i++){
        if(i%64==0)progress(i,src.size());
        Cache(src[i],g).check(dst[i],masks[i],&s,i);
    }
    return s;
}
using Four=array<R,4>;
Four cart(Particle p){
    R q=exact(p.q),x=exact(p.x),y=exact(p.y),m=exact(p.mu),r=q*(x*x+y*y)+m/q;
    return {(q+r)/2,q*x,q*y,(q-r)/2};
}
R norm4(const Four& p){return p[0]*p[0]-p[1]*p[1]-p[2]*p[2]-p[3]*p[3];}
R subset(const Event& e,unsigned mask){
    Four sum{};R expansion=0;
    for(size_t i=0;i<e.size();i++)if(mask&(1u<<i)){
        auto p=cart(e[i]);need(norm4(p)==exact(e[i].mu),"shell");
        for(size_t k=0;k<4;k++)sum[k]+=p[k];
        auto [q,x,y,m]=e[i];expansion+=exact(m);
        for(size_t j=0;j<i;j++)if(mask&(1u<<j)){
            auto [r,u,v,n]=e[j];R a=exact(x)-exact(u),b=exact(y)-exact(v);
            expansion+=exact(q)*exact(r)*(a*a+b*b)+exact(m)*exact(r)/exact(q)+exact(n)*exact(q)/exact(r);
        }
    }
    need(norm4(sum)==expansion,"subset expansion");return expansion;
}
