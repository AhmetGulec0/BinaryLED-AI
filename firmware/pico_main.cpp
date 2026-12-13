#include <cstdio>
#include <cstring>
#include "pico/stdlib.h"
#include "hardware/i2c.h"
#include "tiny_runtime.h"
#include "protocol.h"
static const unsigned pins[]={2,3,4,5,6,7,8,9};
static uint8_t frame[1025]={0x40};
static bool oled_ok;
static const uint8_t digits[10][5]={{0x3e,0x51,0x49,0x45,0x3e},{0,0x42,0x7f,0x40,0},{0x42,0x61,0x51,0x49,0x46},{0x21,0x41,0x45,0x4b,0x31},{0x18,0x14,0x12,0x7f,0x10},{0x27,0x45,0x45,0x45,0x39},{0x3c,0x4a,0x49,0x49,0x30},{1,0x71,9,5,3},{0x36,0x49,0x49,0x49,0x36},{6,0x49,0x49,0x29,0x1e}};
static const uint8_t letters[26][5]={
{0x7e,0x11,0x11,0x11,0x7e},{0x7f,0x49,0x49,0x49,0x36},{0x3e,0x41,0x41,0x41,0x22},{0x7f,0x41,0x41,0x22,0x1c},{0x7f,0x49,0x49,0x49,0x41},{0x7f,9,9,9,1},{0x3e,0x41,0x49,0x49,0x7a},{0x7f,8,8,8,0x7f},{0,0x41,0x7f,0x41,0},{0x20,0x40,0x41,0x3f,1},{0x7f,8,0x14,0x22,0x41},{0x7f,0x40,0x40,0x40,0x40},{0x7f,2,0x0c,2,0x7f},{0x7f,4,8,0x10,0x7f},{0x3e,0x41,0x41,0x41,0x3e},{0x7f,9,9,9,6},{0x3e,0x41,0x51,0x21,0x5e},{0x7f,9,0x19,0x29,0x46},{0x46,0x49,0x49,0x49,0x31},{1,1,0x7f,1,1},{0x3f,0x40,0x40,0x40,0x3f},{0x1f,0x20,0x40,0x20,0x1f},{0x3f,0x40,0x38,0x40,0x3f},{0x63,0x14,8,0x14,0x63},{7,8,0x70,8,7},{0x61,0x51,0x49,0x45,0x43}};
static void text(int page,const char* s){
 for(int x=0;*s && x<122;s++,x+=6){const uint8_t* g=nullptr;if(*s>='0'&&*s<='9')g=digits[*s-'0'];if(*s>='A'&&*s<='Z')g=letters[*s-'A'];
  if(g)memcpy(frame+1+page*128+x,g,5);else if(*s==':'){frame[1+page*128+x+2]=0x36;}}
}
static bool command(const uint8_t* data,size_t count){return i2c_write_timeout_us(i2c0,0x3c,data,count,false,100000)==int(count);}
static void screen(const char* first,const char* second){
 memset(frame+1,0,1024);text(0,first);text(2,second);
 if(oled_ok){const uint8_t pos[]={0,0x21,0,127,0x22,0,7};oled_ok=command(pos,sizeof(pos)) && command(frame,sizeof(frame));}
}
static void off(){for(auto pin:pins)gpio_put(pin,0);}
static void process(const char* line,size_t len,bool overflow){
 off();unsigned n=0;
 if(overflow||!parseDecimal(line,len,n)){screen("HATA: GIRIS","LED: KAPALI");printf("ERR input=invalid expected=0..255 LED=00000000\n");return;}
 screen("LLM CALISIYOR","BEKLE");char bits[9]={};uint64_t start=time_us_64();bool ok=inferBinary(n,bits);uint64_t us=time_us_64()-start;
 if(!ok||!validBits(bits)){off();screen("HATA: MODEL","LED: KAPALI");printf("ERR number=%u raw=%s inference_us=%llu LED=00000000\n",n,bits,(unsigned long long)us);return;}
 for(int i=0;i<8;i++)gpio_put(pins[i],bits[i]=='1');
 char first[24],second[24];snprintf(first,sizeof(first),"SAYI: %u",n);snprintf(second,sizeof(second),"BIN: %s",bits);screen(first,second);
 char actual[9];for(int i=0;i<8;i++)actual[i]=gpio_get_out_level(pins[i])?'1':'0';actual[8]=0;
 printf("OK number=%u model=%s inference_us=%llu LED=%s OLED=%s|%s OLED_I2C=%s\n",n,bits,(unsigned long long)us,actual,first,second,oled_ok?"ACK":"FAIL");
}
int main(){
 for(auto pin:pins){gpio_init(pin);gpio_set_dir(pin,GPIO_OUT);gpio_put(pin,0);}stdio_init_all();
 i2c_init(i2c0,400000);gpio_set_function(20,GPIO_FUNC_I2C);gpio_set_function(21,GPIO_FUNC_I2C);gpio_pull_up(20);gpio_pull_up(21);sleep_ms(50);
 const uint8_t init[]={0,0xae,0xd5,0x80,0xa8,0x3f,0xd3,0,0x40,0x8d,0x14,0x20,0,0xa1,0xc8,0xda,0x12,0x81,0xcf,0xd9,0xf1,0xdb,0x40,0xa4,0xa6,0xaf};
 oled_ok=command(init,sizeof(init));screen("BINARYLED AI","GIRIS: 0 255");
 while(!stdio_usb_connected())sleep_ms(10);
 printf("READY TinyStories INT8 RP2350 workspace=%u OLED_I2C=%s\n",runtimeWorkspaceBytes(),oled_ok?"ACK":"FAIL");
 char line[16];size_t used=0;bool overflow=false,last_cr=false;
 while(true){int c=getchar_timeout_us(1000);if(c==PICO_ERROR_TIMEOUT)continue;
  if(c=='\n'&&last_cr){last_cr=false;continue;}
  if(c=='\r'||c=='\n'){line[used]=0;process(line,used,overflow);used=0;overflow=false;last_cr=c=='\r';}
  else{last_cr=false;if(used<sizeof(line)-1)line[used++]=char(c);else{overflow=true;off();}}
 }
}
