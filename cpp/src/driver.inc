B readfile(const B& path){
    ifstream f(filesystem::path(u8string(path.begin(),path.end())),ios::binary|ios::ate);
    need(bool(f),"input unavailable");auto n=f.tellg();need(n>=0&&uint64_t(n)<=limit,"input too large",5);
    B b(size_t(n),0);f.seekg(0);need(bool(f.read(b.data(),n)),"read failed");return b;
}
void publish(const B& path,View data){
    namespace fs=filesystem;
    auto dest=fs::path(u8string(path.begin(),path.end()));need(!path.empty()&&!fs::exists(dest),"choose a new output file");
    auto tmp=dest;tmp+=".tmp-"+to_string(random_device{}());
    try{
        ofstream f(tmp,ios::binary);f.write(data.data(),streamsize(data.size()));f.close();need(bool(f),"output failed");
        progress(1,1);fs::create_hard_link(tmp,dest);fs::remove(tmp);
    }catch(...){error_code ec;fs::remove(tmp,ec);throw;}
}
size_t memory(){
#ifdef _WIN32
    PROCESS_MEMORY_COUNTERS p{};GetProcessMemoryInfo(GetCurrentProcess(),&p,sizeof(p));return p.PeakWorkingSetSize;
#else
    rusage r{};getrusage(RUSAGE_SELF,&r);return size_t(r.ru_maxrss)*1024;
#endif
}
Events inputEvents(const J& data){
    need(data.is_array()&&data.size()<=65535);
    Events result;size_t count=0;
    for(auto& a:data){
        need(a.is_array()&&a.size()<=4096);
        Event e;
        for(auto& p:a){
            need(p.is_array()&&p.size()==4&&++count<=1000000);
            for(auto& x:p)need(x.is_number()&&(!x.is_number_integer()||abs(x.get<double>())<=9007199254740991.));
            Particle v{p[0],p[1],p[2],p[3]};domain(v);e.push_back(v);
        }
        result.push_back(std::move(e));
    }
    return result;
}
J report(const Decoded& d,size_t bytes){
    auto costs=d.costs;
    return {{"format",d.format},{"events",d.events.size()},{"canonical_particles",d.particles},
            {"bytes",bytes},{"sections",costs},{"bare",int64_t(bytes)-costs["wrapper_delta"]-costs["envelope"]}};
}
J tests(B cmd);
R ratio(B text){
    need(!text.empty()&&text.size()<100&&text.find_first_not_of("0123456789/")==B::npos);
    auto pos=text.find('/');
    need(pos!=B::npos&&pos&&pos+1<text.size()&&text.find('/',pos+1)==B::npos);
    I a=0,b=0;
    for(char c:text.substr(0,pos))a=a*10+(c-'0');
    for(char c:text.substr(pos+1))b=b*10+(c-'0');
    need(b>0);return R(a,b);
}
B execute(B cmd,B input,B output,B options,Progress tick,B* wire,B* response){
    times={};progress=tick?tick:[](size_t,size_t){};
    need(fegetround()==FE_TONEAREST,"rounding mode");
    J opt=J::parse(options);
    lanes=opt.value("threads",1u);need(lanes>=1&&lanes<=8,"threads");
    compact=opt.value("compact",false);
    need(opt.value("protocol",1)==1,"protocol",3);
    if(cmd=="version"||cmd=="capabilities")return J{{"worker",2},{"signed_box",1},{"backend","C++20"},{"version","0.2.0"},{"zstd",ZSTD_versionString()},
        {"read",{"PX5","PHYC4","AT1","PCS1"}},{"write",{"PX5 fast","PX5 scalar","AT1 lossless"}},{"external",false}}.dump();
    for(auto name:{"golden","malformed","arithmetic","subsets","incremental","adversarial","fuzz"})if(cmd==name)return tests(cmd).dump();
    Bounds g{ratio(opt.value("epsilon","1/100")),ratio(opt.value("factor","101/100")),ratio(opt.value("slope","1/1000"))};
    need(g.eps>0&&g.eps<=R(1,20)&&g.factor>=1&&g.factor<=R(101,100)&&g.slope<=R(1,1000),"bounds");
    auto t=Clock::now();
    auto buf=wire?std::move(*wire):readfile(input);Events src;B blob;bool writer=cmd=="compress"||cmd=="benchmark";
    if(cmd=="signed"){
        need(wire!=nullptr,"worker required");
        auto result=signedBoxes(buf,g);
        result["peak"]=memory();
        result["seconds"]={{"signed",elapsed(t)}};
        return result.dump();
    }
    auto mode=opt.value("style","fast");
    bool native=writer&&(mode=="shuffle"||mode=="native"||mode=="columns");
    vector<Row> rows;B token;
    if(native){
        auto doc=J::parse(buf);need(doc.at("protocol")==1);
        token=unhex(doc.at("source").get<B>());
        for(auto& j:doc.at("rows")){
            need(j.at("counts").size()==4);
            Row a{j.at("entry"),j.at("run"),j.at("lumi"),j.at("event"),j.at("counts").get<array<unsigned,4>>(),
                unhex(j.at("aux").get<B>()),unhex(j.at("native").get<B>())};
            for(auto n:a.counts)need(n<=1000000);
            rows.push_back(std::move(a));
        }
    }else if(writer||cmd=="verify"){
        if(wire&&opt.value("schema","")=="f64le"){
            Reader rd{buf};auto n=rd.u32();need(n<=65535);
            size_t count=0;
            for(unsigned i=0;i<n;i++){
                unsigned size=rd.u32();count+=size;
                need(size<=4096&&count<=1000000&&size<=rd.v.size()/32);
                Event e;e.reserve(size);
                for(unsigned j=0;j<size;j++){
                    Particle p{rd.real(),rd.real(),rd.real(),rd.real()};domain(p);e.push_back(p);
                }
                src.push_back(std::move(e));
            }
            rd.end();
        }else{
            auto doc=J::parse(buf);need(doc.at("unit")=="GeV");src=inputEvents(doc.at("events"));
        }
        need(mode=="fast"||mode=="scalar","method",3);
    }else need(cmd=="inspect"||cmd=="account"||cmd=="decompress","command",3);
    times.ingest=elapsed(t);t=Clock::now();
    if(writer)blob=native?lossless(rows,mode=="native"?0:mode=="columns"?1:2,token):encode(src,g,mode=="fast");
    else blob=cmd=="verify"?(wire?std::move(*response):readfile(output)):std::move(buf);
    double generate_s=elapsed(t);t=Clock::now();
    auto d=decode(blob);times.decode=elapsed(t);J result=report(d,blob.size());
    if(native){
        need(d.identities.size()==rows.size());
        for(size_t i=0;i<rows.size();i++){
            auto& a=rows[i];auto& b=d.identities[i];
            need(b["native"]==hexify(a.source)&&b["digest"]==hexify(token)&&b["aux"]==hexify(a.aux)&&b["entry"]==a.entry&&
                b["run"]==a.run&&b["lumi"]==a.lumi&&b["event"]==a.number&&b["counts"]==a.counts,"lossless mismatch",4);
        }
        result["lossless"]=true;
    }else if(writer||cmd=="verify"){
        if(!d.identities.empty()){
            need(opt.value("atlas_canonical",false),"ATLAS canonical verification requires explicit projected input",3);
            size_t supported=0;
            for(auto& row:d.identities)if(!row["lossless"].get<bool>())supported++;
            result["physical_events"]=supported;
            result["unsupported_events"]=d.identities.size()-supported;
            result["scope"]="canonical only, excludes lossless rows";
            need(supported>0,"no canonical events",3);
        }
        t=Clock::now();auto stats=verify(src,d.events,d.masks,g);times.verify=elapsed(t);
        result["exact"]=stats.report();result["verified"]=true;
    }
    if(writer&&cmd!="benchmark"){if(wire)*response=blob;else publish(output,blob);}
    if(cmd=="decompress"){
        J doc={{"protocol",1},{"masks",d.masks},{"identities",d.identities},{"words",J::array()}};
        for(auto& e:d.events)doc["words"].push_back(hexify(words(e)));
        if(wire)*response=doc.dump();else publish(output,doc.dump());
    }
    result["peak"]=memory();
    result["seconds"]={{"ingest",times.ingest},{"prepare",times.prep},{"pairs",times.pairs},{"generate",times.generation},
        {"quantize",times.quant},{"serialize",times.serialize},{"wrap",times.wrap},{"decode",times.decode},{"verify",times.verify},
        {"complete_encode",generate_s+times.decode+times.verify}};
    return result.dump();
}
#include "tests.inc"
