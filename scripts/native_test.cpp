#include "../firmware/tiny_runtime.h"
#include <chrono>
#include <cstdio>
int main(){
 fprintf(stderr,"workspace_bytes=%u\n",runtimeWorkspaceBytes());
 for(unsigned n=0;n<256;n++){
  char bits[9];auto start=std::chrono::steady_clock::now();bool valid=inferBinary(n,bits);
  double ms=std::chrono::duration<double,std::milli>(std::chrono::steady_clock::now()-start).count();
  printf("%u,%s,%d,%.4f\n",n,bits,int(valid),ms);
 }
 char bits[9];if(inferBinary(256,bits))return 2;
}
