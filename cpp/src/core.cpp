#include <physcompress/core.hpp>
#include <boost/multiprecision/cpp_int.hpp>
#include <json.hpp>
#include <zstd.h>
#include <bit>
#include <cmath>
#include <filesystem>
#include <fstream>
#include <chrono>
#include <random>
#include <sstream>
#include <cfenv>
#include <set>
#include <numeric>
#ifdef _WIN32
#include <windows.h>
#include <psapi.h>
#else
#include <sys/resource.h>
#endif
namespace pc {
using namespace std;
using J=nlohmann::json;
using B=string;
using View=string_view;
using I=boost::multiprecision::cpp_int;
using R=boost::multiprecision::cpp_rational;
using Mask=vector<int>;
using Clock=chrono::steady_clock;
static double elapsed(Clock::time_point t){return chrono::duration<double>(Clock::now()-t).count();}
static void need(bool v,string why="malformed record",int code=2){if(!v)throw Error(code,why);}
constexpr size_t limit=128u<<20;
thread_local Progress progress;
struct Timings{double prep=0,pairs=0,quant=0,generation=0,serialize=0,wrap=0,decode=0,verify=0,ingest=0;};
thread_local Timings times;
#include "arithmetic.inc"
#include "wire.inc"
#include "px.inc"
#include "encoder.inc"
#include "legacy.inc"
#include "driver.inc"
}
