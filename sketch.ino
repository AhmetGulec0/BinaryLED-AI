#include <Arduino.h>
#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>
#include "tiny_runtime.h"
#include "protocol.h"
const uint8_t ledPins[8]={2,3,4,5,6,7,8,9};
Adafruit_SSD1306 oled(128,64,&Wire,-1);
bool oledReady=false;char line[16];unsigned used=0;bool overflowed=false;
void off(){for(auto p:ledPins)digitalWrite(p,LOW);}
void screen(const char* first,const char* second){
 if(!oledReady)return;oled.clearDisplay();oled.setTextSize(1);oled.setTextColor(SSD1306_WHITE);oled.setCursor(0,0);oled.println(first);oled.setTextSize(2);oled.println(second);oled.display();
}
void consume(){
 off();line[used]=0;unsigned n=0;bool valid=!overflowed && parseDecimal(line,used,n);
 if(!valid||n>255){Serial.println("ERR input 0..255; LEDs OFF");screen("INVALID INPUT","OFF");}
 else {
  screen("ON-DEVICE LLM","WAIT");char bits[9];unsigned long start=millis();
  bool ok=inferBinary(n,bits);if(ok)ok=validBits(bits);
  if(ok){for(int i=0;i<8;i++)digitalWrite(ledPins[i],bits[i]=='1'?HIGH:LOW);Serial.print(n);Serial.print(" -> ");Serial.print(bits);Serial.print(" ms=");Serial.println(millis()-start);screen("LLM bits 128 -> 1",bits);}
  else{off();Serial.println("ERR model output; LEDs OFF");screen("INVALID MODEL","OFF");}
 }
 used=0;overflowed=false;
}
void setup(){
 for(auto p:ledPins){pinMode(p,OUTPUT);digitalWrite(p,LOW);}Serial.begin(115200);
 Wire.setSDA(20);Wire.setSCL(21);Wire.begin();oledReady=oled.begin(SSD1306_SWITCHCAPVCC,0x3c);
 screen("TinyStories INT8","0..255");while(!Serial)delay(10);Serial.println("BinaryLED: TinyStories on-device inference source; enter 0..255");
}
void loop(){while(Serial.available()){char c=Serial.read();if(c=='\r')continue;if(c=='\n')consume();else if(used<sizeof(line)-1)line[used++]=c;else{overflowed=true;off();}}}
