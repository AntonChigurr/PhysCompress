#include <physcompress/core.hpp>
#include <iostream>
#include <filesystem>
#include <json.hpp>
using J=nlohmann::json;
#include "server.inc"
int main(int argc,char** argv){
    if(argc==2&&std::string(argv[1])=="serve")return serve();
    std::string id;
    auto fail=[&](int code,std::string msg){
        std::cout<<J{{"protocol",1},{"id",id},{"error",msg},{"code",code}}.dump()<<std::endl;
        return code;
    };
    try{
        J opt=argc>4?J::parse(argv[4]):J::object();
        id=opt.value("id","");
        std::string cancel=opt.value("cancel","");
        auto tick=[&](size_t i,size_t n){
            if(!cancel.empty()&&std::filesystem::exists(cancel))throw pc::Error(6,"cancelled");
            if(opt.value("progress",false))std::cerr<<J{{"protocol",1},{"id",id},{"done",i},{"total",n}}.dump()<<std::endl;
        };
        tick(0,0);
        auto result=pc::execute(argc>1?argv[1]:"version",argc>2?argv[2]:"",argc>3?argv[3]:"",opt.dump(),tick);
        J reply=J::parse(result);reply["protocol"]=1;reply["id"]=id;reply["code"]=0;
        std::cout<<reply.dump()<<std::endl;return 0;
    }catch(const pc::Error& e){return fail(e.code,e.what());}
    catch(const std::bad_alloc&){return fail(5,"allocation");}
    catch(const J::exception& e){return fail(2,e.what());}
    catch(const std::exception& e){return fail(7,e.what());}
}
