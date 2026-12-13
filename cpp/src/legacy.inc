vector<unsigned> lsb(Reader& r,int n,int w){
    vector<unsigned> v(n);int bits=0;unsigned b=0;
    for(auto& x:v){
        while(bits<w){b|=unsigned(r.byte())<<bits;bits+=8;}
        x=b&((1u<<w)-1);b>>=w;bits-=w;
    }
    need(!b,"mass padding");return v;
}
void v4read(Reader r,Decoded& out){
    need(r.take(6)==View("PHYC\4\0",6),"version",3);
    auto total=r.get(8),remaining=r.get(8);need(total<=100000&&remaining<=1000000);
    for(double x:{0.,0.,0.,24.,4.,4.})need(r.real()==x);
    need(!r.get(3));
    auto& costs=out.costs;costs["headers"]+=77;out.format="PHYC4";
    for(size_t h=0;h<total;h++){
        Reader body{r.take(r.u32())};int cls=body.byte(),tag=body.byte();
        Reader a{body.take(body.u32())};
        int kind=a.byte();unsigned nn=a.u32();need(nn<=remaining&&kind<=2);
        remaining-=nn;int n=int(nn);
        costs["metadata"]+=15;
        Event event;Mask mask;
        if(kind==0){
            need(a.v.size()==24*nn);event.resize(n);mask=all(n);costs["escape"]+=24*n;
            for(auto& p:event){p.q=a.real();p.x=a.real();p.y=a.real();}
        }else{
            need(n>0&&n<=4096);event.resize(n);
            int flags=a.byte();need(flags<16&&(!(flags&12)||(flags&1)));costs["metadata"]++;
            int m=n;vector<int> group(n);iota(group.begin(),group.end(),0);
            if(flags&2){
                unsigned count=a.u32();need(count>0&&count<nn);m=int(count);
                int w=int(bit_width(count-1));Bits b{a};set<int> seen;
                for(auto& x:group){x=int(b.read(w));need(x<m);seen.insert(x);}
                b.finish();need(int(seen.size())==m);costs["metadata"]+=4+(n*w+7)/8;
            }
            vector<int> parent(m),order{0};
            if(kind==2){
                Bits b{a};int w=int(bit_width(unsigned(m-1)));costs["metadata"]+=((m-1)*w+7)/8;
                for(int j=1;j<m;j++){parent[j]=int(b.read(w));need(parent[j]<m);}
                b.finish();
                vector<int> seen(m);seen[0]=1;
                for(int i=1;i<m;i++){
                    vector<int> chain;int j=i;
                    while(!seen[j]){chain.push_back(j);seen[j]=-1;j=parent[j];}
                    need(seen[j]>0,"tree cycle");
                    for(auto k=chain.rbegin();k!=chain.rend();++k){order.push_back(*k);seen[*k]=1;}
                }
            }
            for(int axis=0;axis<3;axis++){
                size_t start=a.v.size();int len=axis?m:n;
                int t=a.byte();vector<int> widths(len,t);Bits b{a};
                if(t==255)for(auto& w:widths)w=int(b.read(6));
                else if(t>=128&&t<=160)for(auto& w:widths)w=b.read(1)?63:t-128;
                b.finish();
                int nq=0;for(int w:widths){need(w<=32||w==63);nq+=w!=63;}
                bool local=axis&&(flags&1),shared=axis&&(flags&(2<<axis));
                need(!shared||nq>=2);
                vector<int> expn(local?(shared?1:nq):0);
                for(auto& v:expn)v=bit_cast<int8_t>(uint8_t(a.byte()));
                costs["metadata"]+=start-a.v.size();
                start=a.v.size();vector<R> val(len);vector<double> literal(len);
                int index=0;
                for(int i=0;i<len;i++)if(widths[i]!=63){
                    int w=widths[i],k=local?expn[shared?0:index]:-128;
                    R scale=k==-128?R(axis?4:24):exact(ldexp(1.,k));
                    val[i]=scale*(R(I(b.read(w))*2+1,I(1)<<w)-1);index++;
                }
                b.finish();costs[axis?"angles":"energy"]+=start-a.v.size();
                for(int i=0;i<len;i++)if(widths[i]==63){
                    literal[i]=a.real();val[i]=exact(literal[i]);costs["escape"]+=8;
                }
                if(axis&&kind==2)for(int i:order)if(i&&widths[i]!=63)val[i]+=val[parent[i]];
                for(int i=0;i<n;i++){
                    int j=axis?group[i]:i;
                    double x=val[j].convert_to<double>();
                    if(widths[j]==63){x=literal[j];mask.push_back(3*i+axis);}
                    else if(!axis)x=exp(x);
                    (axis==0?event[i].q:axis==1?event[i].x:event[i].y)=x;
                }
            }
        }
        a.end();
        auto mass=[&](){costs["mass"]+=8;return body.real();};
        if(tag==1){for(auto& p:event)p.mu=mass();}
        else if(tag==2){
            auto bits=lsb(body,n,1);costs["metadata"]+=(n+7)/8;
            for(int i=0;i<n;i++)if(bits[i]){event[i].mu=mass();need(event[i].mu>0);}
        }else if(tag==3){need(cls==1);double x=mass();for(auto& p:event)p.mu=x;}
        else if(tag==4){
            auto d=body.u32();need(d&&d<=nn&&d*8<=body.v.size());
            vector<double> dict(d);double prev=-1;
            for(double& x:dict){x=mass();need(x>prev);prev=x;}
            int w=int(bit_width(d-1));auto ids=lsb(body,n,w);
            costs["metadata"]+=4+(n*w+7)/8;
            set<unsigned> used;
            for(int i=0;i<n;i++){need(ids[i]<d);used.insert(ids[i]);event[i].mu=dict[ids[i]];}
            need(used.size()==d);
        }else need(!tag);
        int positives=0;for(auto p:event)positives+=p.mu>0;
        need(cls==(!positives?0:positives==n?1:2)&&(!tag==!cls),"mass class");
        body.end();out.append(std::move(event),std::move(mask));
    }
    need(!remaining);r.end();
}
struct Row{
    unsigned entry,run,lumi;uint64_t number;array<unsigned,4> counts;
    B aux,source;bool skip=false;
    size_t bytes()const{return 16*size_t(accumulate(counts.begin(),counts.end(),0ULL))-4*counts[1];}
};
constexpr int widths4[]={4,3,4,4};
B columns(vector<Row>& rows,int mode,View src={},bool restoreRows=false){
    size_t size=0;for(auto& a:rows)size+=a.bytes();
    need(size<=limit&&(!restoreRows||size==src.size()));
    B b(restoreRows?0:size,0);size_t start=0;
    if(!mode){
        for(auto& a:rows){
            if(restoreRows)a.source=src.substr(start,a.bytes());else b.replace(start,a.bytes(),a.source);
            start+=a.bytes();
        }
        return b;
    }
    for(auto& a:rows)if(restoreRows)a.source.resize(a.bytes());
    for(int j=0;j<4;j++){
        size_t n=0;for(auto& a:rows)n+=a.counts[j];
        size_t prior=0;
        for(auto& a:rows){
            size_t offset=0;for(int k=0;k<j;k++)offset+=4*widths4[k]*a.counts[k];
            for(size_t i=0;i<a.counts[j];i++)for(int k=0;k<widths4[j];k++)for(int z=0;z<4;z++){
                size_t x=offset+(i*widths4[j]+k)*4+z,v=k*n+prior+i;
                size_t y=start+(mode==2?z*n*widths4[j]+v:v*4+z);
                if(restoreRows)a.source[x]=src[y];else b[y]=a.source[x];
            }
            prior+=a.counts[j];
        }
        start+=4*n*widths4[j];
    }
    return b;
}
B lossless(vector<Row> rows,int mode,View token){
    need(mode>=0&&mode<=2&&token.size()==32&&rows.size()<=64&&!rows.empty());
    B b="AT1";put(b,mode);b+=token;put(b,rows.size(),4);
    B side;
    for(auto& a:rows){
        need(a.bytes()==a.source.size()&&a.aux.size()<=limit);
        put(side,a.entry,4);put(side,a.run,4);put(side,a.lumi,4);put(side,a.number,8);
        for(auto n:a.counts)put(side,n,4);
        put(side,a.aux.size(),4);put(side,0);side+=a.aux;
    }
    auto payload=columns(rows,mode);
    put(b,rows.size(),4);put(b,side.size(),4);put(b,payload.size(),4);b+=side;b+=payload;
    put(b,crc(b),4);return wrap(b);
}
void atread(Reader r,Decoded& out){
    need(r.take(3)=="AT1");int mode=r.byte();need(mode<=7);
    B digest=hexify(r.take(32));auto count=r.u32();need(count<=100000);
    out.costs["headers"]+=44;out.format="AT1";
    while(count){
        unsigned n=r.u32(),s=r.u32(),k=r.u32();need(n&&n<=64&&n<=count);count-=n;
        Reader side{r.take(s)};auto payload=r.take(k);out.costs["headers"]+=12;
        vector<Row> rows(n);size_t active=0;
        for(auto& a:rows){
            a.entry=side.u32();a.run=side.u32();a.lumi=side.u32();a.number=side.get(8);
            for(auto& x:a.counts){x=side.u32();need(x<=1000000);}
            need(a.bytes()<=16000000);
            auto len=side.u32();int flag=side.byte();need(flag<=1&&(!flag||mode>=3));
            a.skip=flag!=0;a.aux=side.take(len);
            out.costs["identity"]+=20;out.costs["collections"]+=16;out.costs["auxiliary"]+=len;out.costs["headers"]+=5;
            if(flag){a.source=side.take(a.bytes());out.costs["fallback"]+=a.bytes();}
            else active++;
        }
        side.end();
        Decoded inner;Reader rawdata{payload};
        if(mode<3){columns(rows,mode,payload,true);out.costs["native"]+=k;}
        if(mode>3){
            if(active){
                if(mode<6)v4read(checked(payload),inner);else pxread(checked(payload),inner);
                need(inner.events.size()==active);for(auto& [key,v]:inner.costs)out.costs[key]+=v;
            }else need(!k);
        }
        size_t j=0;
        for(auto& a:rows){
            size_t num=accumulate(a.counts.begin(),a.counts.end(),size_t{});
            out.identities.push_back({{"entry",a.entry},{"run",a.run},{"lumi",a.lumi},{"event",a.number},{"counts",a.counts},
                {"aux",hexify(a.aux)},{"native",hexify(a.source)},{"lossless",mode<3||a.skip},{"digest",digest},{"mode",mode}});
            if(mode<3||a.skip)out.append({},{});
            else if(mode==3){
                need(num<=rawdata.v.size()/32);Event e(num);
                for(auto& p:e)p={rawdata.real(),rawdata.real(),rawdata.real(),rawdata.real()};
                out.costs["mass"]+=8*num;out.costs["coordinates"]+=24*num;out.append(std::move(e),all(num));
            }else{
                need(inner.events[j].size()==num);out.append(std::move(inner.events[j]),std::move(inner.masks[j]));++j;
            }
        }
        if(mode==3)rawdata.end();
    }
    r.end();
}
Decoded decode(View blob){
    Decoded out;
    if(blob.starts_with("PCS1")){
        size_t pos=blob.find('\n');need(pos>=4&&pos<4100);
        J meta=J::parse(blob.substr(4,pos-4));Reader stream{blob.substr(pos+1)};
        out.format="PCS1";out.costs["envelope"]=pos+1;
        while(!stream.v.empty()){
            auto frame=stream.take(stream.u32());need(!frame.starts_with("PCS1")&&!frame.empty());
            auto sub=decode(frame);
            static const array<B,8> names={"native","columns","shuffle","canonical","v4_scalar","v4_geo","px_scalar","px_fast"};
            auto method=meta.at("method").get<B>();
            need(find(names.begin(),names.end(),method)!=names.end());
            if(sub.format=="AT1"){
                for(auto& id:sub.identities)need(names.at(id["mode"].get<size_t>())==method,"AT1 method");
            }else need(sub.format=="PX5"?method.starts_with("px_"):method.starts_with("v4_"));
            out.costs["envelope"]+=4;
            for(auto& [k,v]:sub.costs)out.costs[k]+=v;
            for(size_t i=0;i<sub.events.size();i++)out.append(std::move(sub.events[i]),std::move(sub.masks[i]));
            for(auto& id:sub.identities){need(id["digest"]==meta.at("source"));out.identities.push_back(id);}
        }
        need(!out.events.empty()&&meta.at("scope").at("count")==out.events.size());
    }else{
        B b=unwrap(blob);auto r=checked(b);
        if(b.starts_with("PX5"))pxread(r,out);
        else if(b.starts_with("AT1"))atread(r,out);
        else if(b.starts_with("PHYC"))v4read(r,out);
        else throw Error(3,"unsupported format");
        int64_t sum=0;for(auto& [k,v]:out.costs)sum+=v;
        need(sum==int64_t(b.size()),"inner accounting");
        out.costs["wrapper_delta"]=int64_t(blob.size())-sum;
    }
    return out;
}
