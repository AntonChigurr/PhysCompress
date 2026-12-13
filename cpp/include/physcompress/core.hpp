#pragma once
#include <string>
#include <vector>
#include <array>
#include <functional>
#include <stdexcept>
namespace pc {
struct Particle {
    double q,x,y,mu;
    double axis(int i) const {return i==0?q:i==1?x:y;}
    bool operator==(const Particle&) const=default;
};
using Event=std::vector<Particle>;
using Events=std::vector<Event>;
struct Error:std::runtime_error{
    int code;
    Error(int c,std::string msg):std::runtime_error(msg),code(c){}
};
using Progress=std::function<void(size_t,size_t)>;
std::string execute(std::string command,std::string input,std::string output,std::string options,Progress tick,std::string* wire=nullptr,std::string* response=nullptr);
}
