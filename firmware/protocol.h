#pragma once
#include <stddef.h>
inline bool parseDecimal(const char* line,size_t len,unsigned& n){
 size_t a=0,b=len;while(a<b && line[a]==' ')a++;while(b>a && line[b-1]==' ')b--;
 if(b<=a || b-a>3)return false;
 n=0;
 for(size_t i=a;i<b;i++){if(line[i]<'0'||line[i]>'9')return false;n=n*10+unsigned(line[i]-'0');}
 return n<=255;
}
inline bool validBits(const char* bits){
 for(int i=0;i<8;i++)if(bits[i]!='0' && bits[i]!='1')return false;
 return bits[8]==0;
}
