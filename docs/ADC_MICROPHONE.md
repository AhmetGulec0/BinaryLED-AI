# Pico 2 analog mikrofon hazırlığı — doğrulanmamış tasarım

Mevcut devrede LED'ler GP2–GP9, OLED GP20/GP21 kullanır. **GP26 / ADC0 (fiziksel pin 31)** boş ve uygun adaydır. Bu aşamada firmware veya diagram.json değiştirilmedi.

3,3 V ile çalışabilen **analog çıkışlı, ön yükselteçli** mikrofon modülü kullanın: VCC → 3V3(OUT), GND → ortak GND/AGND, analog OUT → uygun koruma/filtre üzerinden GP26. Dijital DO, I2S mikrofon veya çıplak elektret kapsül doğrudan bu bağlantıyla kullanılmaz. Modülün veri sayfasını ve çıkışını ölçmeden bağlamayın.

ADC girişini **0–3,3 V** içinde tutun; 5 V, negatif ses salınımı veya güç kapalıyken sürülen sinyal uygulamayın. Ses yaklaşık 1,65 V DC bias çevresinde, tepe değerleri raylardan uzak olacak şekilde yükseltilmelidir. Modül buna sahip değilse AC kuplaj + bias ağı ve uygun tampon gerekir. Besleme bypass kondansatörleri, ortak toprak, kısa hatlar ve 8 kHz altında analog anti-alias alçak geçiren filtre tasarlayın. Seri direnç tek başına 5 V uyumluluk sağlamaz.

Önerilen yakalama: 16 kHz mono, ADC'nin 12-bit örnekleri FIFO + DMA ile iki tamponda (ör. 2 × 512 uint16 örnek ≈ 2 KB). `adc_gpio_init(26)`, `adc_select_input(0)`, FIFO/DREQ ve clock divider ayarlanır; gerçek örnekleme frekansı ölçülür. DC bias çıkarılır, saturasyon kontrol edilir ve PCM16'ya ölçeklenir. DMA kullanımı inference bloklaması sırasında örnek kaybını azaltır; zamanlama ve bellek testleri ayrıca gereklidir.

Vosk modeli **bilgisayarda** çalışır. Yaklaşık 35 MB indirme boyutu ve çalışma zamanı gereksinimleri Pico 2'nin 520 KB SRAM/4 MB flash kapasitesini aşar. İleride ADC PCM'si bilgisayara aktarılabilir; konuşma tanıma bilgisayarda, ondalık→binary TinyStories inference Pico'da kalır. Kart üzerinde Vosk veya ADC ses yakalama bu aşamada denenmedi.

Kaynak: [Raspberry Pi SDK ADC API](https://www.raspberrypi.com/documentation/pico-sdk/hardware.html), [Vosk modelleri](https://alphacephei.com/vosk/models).
