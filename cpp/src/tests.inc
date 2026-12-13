J tests(B cmd){
    mt19937_64 rng(31001);int runs=0;auto t=Clock::now();
    if(cmd=="golden"||cmd=="malformed"||cmd=="fuzz"){
        auto vectors=J::parse(readfile(cmd=="malformed"?"results/e3_1/golden/invalid.json":"results/e3_1/golden/vectors.json"));
        for(auto& [name,v]:vectors.items()){
            auto b=v.is_string()?unhex(v.get<B>()):v.contains("path")?readfile(v.at("path")):unhex(v["blob"].get<B>());
            if(cmd=="malformed"){
                bool rejected=false;try{decode(b);}catch(const Error&){rejected=true;}
                need(rejected,name);runs++;continue;
            }
            if(cmd=="fuzz"){
                if(b.starts_with("PCS1"))continue;
                b=unwrap(b);
                for(int i=0;i<128;i++){
                    B test=b;test[rng()%(b.size()-4)]^=char(1<<(rng()%8));
                    test.resize(test.size()-4);put(test,crc(test),4);
                    try{decode(test);}catch(const Error&){}
                    ++runs;
                }
                continue;
            }
            auto d=decode(b);need(b.size()==v["bytes"],name);
            if(v.contains("decoded")){
                need(d.events.size()==v["decoded"].size(),name);
                for(size_t i=0;i<d.events.size();i++){
                    auto& a=v["decoded"][i];
                    if(a.is_null())need(d.identities[i]["native"]==v["lossless"][i],name);
                    else need(words(d.events[i])==words(inputEvents(J::array({a}))[0]),name+" word "+to_string(i));
                }
            }
            ++runs;
        }
    }else if(cmd=="arithmetic"){
        for(int i=0;i<4096;i++){
            double a=bit_cast<double>(rng()),b=bit_cast<double>(rng());
            if(!isfinite(a)||!isfinite(b)||b==0)continue;
            R x=exact(a),y=exact(b);
            need(x==R(a)&&y==R(b)&&R((x+y)-y)==x&&R((x*y)/y)==x&&abs(x)>=0&&((x<y)==(a<b)),"arithmetic");
            ++runs;
        }
    }else if(cmd=="adversarial"){
        Event a={{numeric_limits<double>::denorm_min(),-0.,0.,numeric_limits<double>::max()},{1,0,0,0},{1,0,0,0}};
        Stats stats;Cache(a,{}).check(a,all(a.size()),&stats);
        auto b=a;b[1].x=numeric_limits<double>::denorm_min();need(!Cache(a,{}).check(b));
        Event x={{100,0,0,0},{1,1,0,0}},y=x;y[0].q=101;need(Cache(x,{}).check(y));
        y[0].q=nextafter(101.,102.);need(!Cache(x,{}).check(y));
        b=a;b[0].x=0.;need(!Cache(a,{}).check(b,{1}));runs=5;
    }else{
        Event a;for(int i=0;i<7;i++)a.push_back({double(i+1),i*.03,-i*.07,i%2?.25:0.});
        auto b=decode(encode({a},{},true)).events[0];Cache c(a,{});
        if(cmd=="subsets")for(unsigned m=0;m<128;m++){
            R x=subset(a,m),y=subset(b,m),mu=0;
            for(size_t i=0;i<a.size();i++)if(m&(1u<<i))mu+=exact(a[i].mu);
            need(abs(x-y)*100<=x-mu&&x-mu<=x);runs++;
        }else for(int i=0;i<500;i++){
            auto y=b;y[rng()%7].x+=(i%2?.1:1e-7);
            need(c.check(y)==Cache(a,{}).check(y));if(i%3==0)need(c.check(b));runs++;
        }
    }
    return {{"test",cmd},{"cases",runs},{"seconds",elapsed(t)}};
}
