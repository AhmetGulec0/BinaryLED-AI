# Donanım listesi ve GPIO

| Parça | Adet | Bağlantı |
|---|---:|---|
| Raspberry Pi Pico 2 (RP2350) | 1 | USB veri kablosu ile güç ve CDC |
| Sarı LED | 8 | Anotlar ayrı dirençlerden, katotlar ortak GND |
| 330 ohm direnç | 8 | Her LED için ayrı seri direnç |
| SSD1306 OLED 128x64 I2C | 1 | 3V3, GND, GP20 SDA, GP21 SCL; 0x3C |
| Breadboard ve jumper | 1 takım | Ortak GND |
| USB veri kablosu | 1 | Yalnız şarj kablosu kullanmayın |

| LED ağırlığı (soldan sağa) | GPIO | Fiziksel pin |
|---:|---|---:|
|128|GP2|4|
|64|GP3|5|
|32|GP4|6|
|16|GP5|7|
|8|GP6|9|
|4|GP7|10|
|2|GP8|11|
|1|GP9|12|

OLED GP20 pin 26, GP21 pin 27, 3V3 pin 36, GND pin 38.
ADC hazırlığı: GP26/ADC0 pin 31 boş. Yalnız 3,3 V uyumlu analog mikrofon modülü kullanın. ADC sinyali 0–3,3 V aralığında, orta seviyeye bias verilmiş olmalı; negatif veya 5 V sinyal uygulamayın. Ortak analog GND kullanın. Zamanlayıcı/DMA ile 16 kHz örnekleme ileride değerlendirilebilir. Bu bağlantı mevcut devrede kurulmamış ve ADC kaydı doğrulanmamıştır. Vosk bilgisayarda kalır.

Fiziksel Pico 2 testi yapılmadı. Fiyat/tedarik araştırması bu teslim kapsamına dahil değildir.
