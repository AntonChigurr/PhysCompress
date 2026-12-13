#include <chrono>
#ifdef _WIN32
#include <io.h>
#include <fcntl.h>
#endif
namespace {
using B=std::string;
constexpr unsigned cap=128u<<20;
unsigned sizeField(const J& h,const char* name){
    auto& x=h.at(name);
    if(!x.is_number_unsigned()||x.get<uint64_t>()>cap)throw pc::Error(2,"size");
    return x.get<unsigned>();
}
B receive(unsigned n){
    B data(n,0);
    if(!std::cin.read(data.data(),n))throw pc::Error(2,"short frame");
    return data;
}
void sendFrame(J h,const B& b={}){
    if(b.size()>cap)throw pc::Error(5,"reply limit");
    h["length"]=b.size();h["protocol"]=2;
    auto text=h.dump();
    if(text.size()>65536)throw pc::Error(5,"metadata limit");
    for(int i=0;i<4;i++)std::cout.put(char((text.size()>>(8*i))&255));
    std::cout<<text<<b<<std::flush;
}
int serve(){
#ifdef _WIN32
    _setmode(_fileno(stdin),_O_BINARY);
    _setmode(_fileno(stdout),_O_BINARY);
#endif
    using clock=std::chrono::steady_clock;
    try{
        sendFrame({{"id",0},{"ready",true}});
        uint64_t previous=0;
        while(std::cin.peek()!=EOF){
            unsigned n=0;
            for(unsigned i=0;i<4;i++)n|=unsigned(uint8_t(std::cin.get()))<<(8*i);
            if(!n||n>65536)return 2;
            auto h=J::parse(receive(n));
            auto a=sizeField(h,"length"),b=sizeField(h,"comparison");
            if(a>cap-b||h.at("protocol")!=2||!h.at("id").is_number_unsigned())return 2;
            auto id=h.at("id").get<uint64_t>();
            if(id<=previous)return 2;
            previous=id;
            B input=receive(a),output=receive(b);
            try{
                B cmd=h.at("command"),schema=h.at("schema");
                if(!(((cmd=="decompress"||cmd=="signed")&&schema=="blob")||
                   ((cmd=="compress"||cmd=="verify")&&(schema=="json"||schema=="f64le")))||
                   ((cmd=="verify")!=(b>0)))throw pc::Error(2,"command or schema");
                J config=h.at("config");
                config["schema"]=schema;
                B cancel=config.value("cancel","");
                auto tick=[&](size_t i,size_t count){
                    if(!cancel.empty()&&std::filesystem::exists(cancel))throw pc::Error(6,"cancelled");
                    if(count)sendFrame({{"id",id},{"progress",i},{"total",count}});
                };
                tick(0,0);
                auto start=clock::now();
                auto report=pc::execute(cmd,"","",config.dump(),tick,&input,&output);
                if(cmd=="verify")output.clear();
                tick(0,0);
                J reply=J::parse(report);
                reply["native_wall"]=std::chrono::duration<double>(clock::now()-start).count();
                reply["id"]=id;reply["code"]=0;
                sendFrame(reply,output);
            }catch(const pc::Error& e){sendFrame({{"id",id},{"code",e.code},{"error",e.what()}});}
            catch(const std::exception& e){sendFrame({{"id",id},{"code",2},{"error",e.what()}});}
        }
        return 0;
    }catch(...){return 2;}
}
}
