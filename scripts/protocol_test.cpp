#include "../firmware/protocol.h"
#include <cassert>
#include <cstring>
#include <cstdio>
#include <initializer_list>
int main(){
 unsigned n;
 for(auto s:{"-1","256","999","1.5","","0x10","1e2","12x","0000","+1","1 2"})assert(!parseDecimal(s,strlen(s),n));
 for(auto s:{"0","255"," 42 ","007"})assert(parseDecimal(s,strlen(s),n));
 for(auto s:{"","0","1111111","111111111","1010101x","10101010\n"})assert(!validBits(s));
 assert(validBits("00000000"));assert(validBits("11111111"));assert(validBits("10101010"));
 puts("PASS: decimal range, malformed inputs, exact eight-bit output validation");
}
