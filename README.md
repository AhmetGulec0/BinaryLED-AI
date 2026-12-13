# BinaryLED-AI — Gazebo Harmonic ve TinyStories INT8

## Final Gazebo masaüstü demosu

Projeyi C:/ProjeX/BinaryLED-AI konumuna açın. Hazır Windows .venv-voice ortamını kullanın veya PowerShell'de `py -m venv .venv-voice` ve `./.venv-voice/Scripts/python.exe -m pip install -r voice/requirements.txt` komutlarıyla hazırlayın. Yerel Vosk modeli ses kaynaklarıyla teslim edilir. WSL Ubuntu-24.04 tarafında Gazebo Harmonic, Gazebo Python Transport bindings ve g++ gerekir.

**BinaryLED AI** masaüstü kısayolu veya `Start-BinaryLED-Gazebo.cmd` ile açın. Yazılı 0–255 girdi için **Gönder** kullanılır. Sesli aday gerekirse düzeltilir. **Onayla ve Gazebo’ya gönder** güncel sayıyı tek tıklamayla doğrular, TinyStories INT8 modeline iletir ve LED/OLED sonucunu günceller.

Gazebo bilgisayarda çalışan işlevsel demodur. Fiziksel ADC doğrulaması yapılmadı ve RP2350 emülasyonu kapsam dışıdır. Aşağıdaki USB/Wokwi anlatımı ayrı seçenekleri kapsar.

## Önceki USB ve Wokwi kayıtları

**Türkçe yazılı/sesli USB ve Wokwi demosu.** Bu mod `Start-BinaryLED.cmd` ile açılır. Vosk küçük Türkçe modeli yereldir. Konuşma katmanı yalnızca ondalık sayı üretir. Bu modda binary alanı gerçek firmware USB yanıtıyla dolar.

[Demo komutları](docs/VOICE_DEMO.md) · [Phase 3 raporu](docs/PHASE3_REPORT.md) · [ADC mikrofon hazırlığı](docs/ADC_MICROPHONE.md)

Türkçe sayı çözümleyicisi 0–255 için 256/256 geçti. İlk beş gerçek mikrofon denemesi hedef sayılarla eşleşmedi; bu nedenle sesli giriş doğruluğu başarılı ilan edilmedi. Vosk güven-çıktısı uyumsuzluğu düzeltildi. USB bağlantısı hazır, fiziksel kart/COM bulunmadı. Ücretsiz Wokwi yolu ondalık sayının manuel kopyalanmasıdır. Phase 2 firmware, ağırlıklar ve devre korunur. Akademik teslim durumu **PARTIAL**.

## Phase 2 kaydı

**Phase 2: gerçek RP2350 firmware derlendi ve ücretsiz Wokwi simülasyonunda çalıştırıldı.** İstenen 10 sayı ve dört geçersiz giriş testi geçti. Model doğrudan Cortex-M33 firmware içinde çalışır; PC inference servisi kullanılmaz.

- Teslim: [UF2](delivery/phase2/BinaryLED-AI.uf2), [ELF](delivery/phase2/BinaryLED-AI.elf), [linker map](delivery/phase2/BinaryLED-AI.elf.map).
- Flash: **312.620 bayt**. Statik SRAM: **53.968 bayt**; minimum heap/stack rezervleriyle **58.064 bayt**. Model ağırlıkları flash'tadır.
- Wokwi firmware-saat ölçümü: ortalama **436,159 ms**, aralık **403,695–462,746 ms**. Fiziksel kart ölçümü değildir.
- [Başlatma yönergesi](docs/WOKWI_START.md) · [Phase 2 raporu](docs/PHASE2_REPORT.md) · [Gerçek ekran görüntüsü](results/phase2/wokwi_170.png) · [Test kayıtları](results/phase2/metrics.json).
- Yetkili Wokwi VS Code ortamında `Wokwi: Start Simulator` tek komutu hazır `wokwi.toml` dosyasını kullanır. Doğrulanan ücretsiz tarayıcı yolu, diagram ve UF2'nin manuel yüklenmesidir. Kalıcı tek-tıklamalı paylaşım bağlantısı oluşturulmadı.
- **Karar PARTIAL:** simülasyon kabulü geçti; fiziksel kart, tam 256-girdi gömülü taraması ve kalıcı demo erişimi bekliyor.

Güncel firmware giriş noktası `firmware/pico_main.cpp`; derleme `scripts/build_pico.sh` ile `PICO_BOARD=pico2` hedefindedir. Kök `sketch.ino` ve Arduino dosyaları Phase 1 arşividir; Phase 2 UF2'sini yeniden üretmez. Aşağıdaki bölüm tarihsel Phase 1 açıklamasıdır.

## Phase 1 kaydı

Orijinal TinyStories 260K dil modeli, ondalık bir sayıya karşılık sekiz bit üretmek üzere ayrı fine-tuning işleminden geçirildi. Proje C:\ProjeX\BinaryLED-AI içindedir; MazeDroneAI veya V5 ağırlıkları düzenlenmez.

**Durum: PARTIAL.** Gerçek PyTorch ve yerel C++ inference sonuçları `results/` altındadır. Pico 2 için INT8 model ve firmware kaynakları mevcuttur; ARM derleme, Wokwi simülasyonu ve fiziksel Pico üzerinde çalıştırma henüz doğrulanmamıştır. Bilgisayar ölçümleri Pico ölçümü değildir. Ayrıntılı sayısal sonuçlar: [Phase 1 raporu](docs/PHASE1_REPORT.md).

## Protokol ve deneyler

- Kullanıcı: `0`–`255`, ASCII ondalık; baş/son boşluk ve üç basamağa kadar sıfır dolgusu kabul edilir. Enter ile gönderilir.
- Model: BOS + `D173=`; hedef `10101101` + EOS. `D007=` ve `D 7 =` gibi biçimler veri setindedir. Firmware yalnızca kanonik `D7=` protokolünü kullanır.
- Sayı bazında 192 eğitim / 32 doğrulama / 32 test. Aynı sayının farklı biçimleri farklı kümelere dağıtılmaz. Veri üretimi ve bağımsız ölçüm dışında klasik binary dönüşümü kullanılmaz.
- Genelleme modeli `models/generalization.pt`; ayrı olarak orijinal checkpoint'ten başlatılan tüm-256-değer modeli `models/deployment.pt`. İkinci modelin eğitimde gördüğü sayılar üzerindeki başarısı genelleme değildir.
- Greedy autoregressive üretim, 512 tokenın tamamında argmax; doğru cevaba göre token maskeleme veya cevap tablosu yoktur. Geçerli çıktı tam sekiz bit ve EOS gerektirir.

## Wokwi ve bağlantılar

Güncel [Pico 2 bileşeni](https://docs.wokwi.com/parts/board-pi-pico-2): `board-pi-pico-2` (RP2350 Cortex-M33). `diagram.json` Pico 2, sekiz sarı LED, sekiz ayrı 330 ohm direnç ve SSD1306 içerir. Serial Monitor USB CDC üzerinden `Serial`, 115200 baud kullanır; UART kablosu gerekmez.

| Soldan sağa bit ağırlığı | GPIO |
|---|---|
|128, 64, 32, 16, 8, 4, 2, 1|GP2, GP3, GP4, GP5, GP6, GP7, GP8, GP9|

Her GPIO → kendi 330Ω direnci → LED anodu; katotlar ortak GND. OLED SDA=GP20, SCL=GP21, VCC=3V3, GND=GND; I2C adresi 0x3C. Modelin ilk biti soldaki LED'i sürer.

Wokwi'de Pico 2 Arduino projesi açın. Kök dizindeki `diagram.json`, `sketch.ino`, `tiny_runtime.cpp`, `tiny_runtime.h`, `protocol.h`, `model_data.h`, `libraries.txt` dosyalarını aynı projeye ekleyin. Başlatıp Serial Monitor'a sayı yazın. Adafruit GFX/SSD1306 kütüphaneleri `libraries.txt` içindedir. Yerel firmware kaynaklarının aslı `firmware/` dizinindedir; `scripts/package_wokwi.py` kökteki kopyaları yeniler.

Hedef firmware PC bağlantılı inference kullanmaz: C++ çekirdeği gerçek modelin INT8 ağırlıklarını okur, float aktivasyonlarla attention/MLP hesaplar, KV cache tutar ve token üretir. Donanımda çalıştığı iddiası, derleme ve cihaz testi tamamlanıncaya kadar yapılmamalıdır. `.pt` dosyası mikrodenetleyiciye doğrudan yüklenmez.

Geçersiz girişte, taşan seri satırda veya geçersiz model çıktısında LED'ler kapatılır. Biçimce geçerli ama matematiksel olarak yanlış model çıktısı sessizce düzeltilmez; LED'lerde model çıktısı gösterilir. Sistem güvenlik kritik kullanım için tasarlanmamıştır.

## Tekrar çalıştırma

Mevcut WSL Ubuntu-24.04 ortamı kullanılır, yeni paket veya ücretli servis kurulmaz. PowerShell:

```powershell
wsl -d Ubuntu-24.04 -- bash -lc 'cd /mnt/c/ProjeX/BinaryLED-AI && bash scripts/run_training.sh'
wsl -d Ubuntu-24.04 -- bash -lc 'cd /mnt/c/ProjeX/BinaryLED-AI && PYTHONDONTWRITEBYTECODE=1 ~/MazeDroneAI/training-venv/bin/python scripts/infer.py 173'
```

`run_training.sh` genelleme eğitimi için en çok 140 saniye, dağıtım için en çok 180 saniye veya deney başına 4000 adım kullanır. Yeniden çalıştırma bu projenin deney çıktılarını yeniler. Rastgele seed sabittir; zamanla sınırlı adım sayısı makine yüküne göre değişebilir. Bağımlılıklar `requirements-training.lock`; kullanılan PyTorch 2.7.1 CPU. Ortam dizini yeniden kullanılır, içine kurulum yapılmaz.

## Dosyalar

- `data/`: JSONL eğitim/doğrulama/test, tüm-256 dağıtım verisi, sızıntı manifesti.
- `models/original/`: değişmemiş başlangıç checkpoint/tokenizer ve kaynak açıklaması.
- `models/`: iki eğitilmiş checkpoint, INT8 binary ve tensor yerleşim manifesti.
- `scripts/`: eğitim, PC inference, quantization/export, devre üretimi, test ve paketleme.
- `firmware/`: LED/OLED/seri giriş ve gerçek autoregressive C++ inference.
- `results/`: ölçümler, örnek bazında ham token çıktıları, eğitim geçmişi, test kayıtları ve kaynak bütünlük kayıtları.
- `vendor/llama2c/`: yeniden kullanılan orijinal mimari ve MIT lisansı.

Kaynak model: [karpathy/tinyllamas — stories260K](https://huggingface.co/karpathy/tinyllamas/tree/main/stories260K). Mikrofon, web paneli ve sunum kapsam dışıdır.


## Final teslim düzenlemesi - 12 Aralık 2026

Realtek/WASAPI varsayılanı ve güven filtresi korundu. Tanınan ondalık sayı gösterilir. Belirsiz çözümlenebilir aday onaylanmadı etiketi taşır; yeniden kayıt veya manuel düzeltme mümkündür. Düzeltme onayı tek başına seri gönderim yapmaz. Firmware aktarımı yalnız açık gönderme düğmesiyle yapılır. Yeni mikrofon deneyi veya model eğitimi yapılmadı. Önceki Realtek sonuçları ham 3/5, kabul edilen doğru 2/5 olarak korunur. Final paket masaüstünde BinaryLED-AI-TESLIM klasöründedir.
