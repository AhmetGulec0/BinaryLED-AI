# BinaryLED-AI — Phase 2

11 Aralık 2026. **Karar: PARTIAL.** Gerçek ARM firmware derlendi ve Wokwi kabul testleri geçti. Fiziksel Pico testi, kalıcı tek bağlantılı demo ve tam 256-girdi gömülü taraması tamamlanmadı.

## Derleme

Pico SDK 2.3.1, `PICO_BOARD=pico2`, RP2350 ARM Cortex-M33. Mevcut ortamda ARM derleyicisi/SDK yoktu. Yalnızca GCC ARM, newlib ve C++ başlıkları kuruldu; SDK ve TinyUSB ayrı `/home/mazedrone/BinaryLED-tools` altında tutuldu. SDK'nın picotool UF2 aracı otomatik derlendi. MazeDroneAI kaynakları ve model ağırlıkları değiştirilmedi, yeni eğitim yapılmadı.

`scripts/build_pico.sh` üretim komutudur. `delivery/phase2/` altında gerçek `BinaryLED-AI.uf2`, `BinaryLED-AI.elf`, `BinaryLED-AI.elf.map`, bölüm boyutları, sembol listesi ve SHA256 özetleri bulunur. ELF ARMv8-M mainline/Thumb/FPU mimarisiyle doğrulandı. UF2 dosya boyutu flash tüketimi değildir.

## Gerçek bellek kullanımı

|Ölçüm|Bayt|
|---|---:|
|Flash image: __flash_binary_end - 0x10000000|312620|
|Statik SRAM: vectors + data + bss + alignment|53968|
|Minimum heap rezervi|2048|
|Core 0 stack rezervi|2048|
|Statik + minimum heap + stack|58064|
|INT8 çekirdek çalışma alanı (statik SRAM'e dahil)|46048|

Flash 7.45% / 4 MiB; statik SRAM 10.14% / 520 KiB. `.rodata` 278404 bayt, `.data` 5276 bayt, `.bss` 48416 bayt, vector table 272 bayt. Modelin 84 ağırlık/ölçek/norm sembolü `0x100...` flash adreslerinde salt-okunur bölümde doğrulandı. Ağırlıkların topluca SRAM'e kopyası yoktur. Float aktivasyon ve INT8 ağırlıklarla gerçek transformer hesaplanır. Heap/stack yüksek su seviyesi fiziksel cihazda ölçülmedi; linker rezervi çalışma zamanı tepe ölçümü değildir.

## Firmware

`firmware/pico_main.cpp` Pico SDK USB CDC, I2C SSD1306 ve GP2–GP9 LED sürüşünü içerir; `tiny_runtime.cpp` Phase 1 gerçek INT8 modelini kullanır. Çıktı değiştirilmeden LED'lere aktarılır. Klasik binary dönüşümü yalnızca bağımsız rapor/test oracle'ında vardır. İnference için Python, servis, internet veya API bağlantısı yoktur. Wokwi web arayüzünün internet gereksinimi modelin internet kullandığı anlamına gelmez.

OLED `SAYI: n` / `BIN: bbbbbbbb` gösterir. Seri kayıt sayı, model çıktısı, mikro-saniye, GPIO çıkış latch okuması, OLED metni ve I2C ACK içerir. Geçersiz girişte LED'ler kapanır. Geçersiz model sonucu için aynı güvenli kapatma yolu vardır; bu aşamada model-çıktısı fault injection yapılmadı.

## Wokwi kabul testleri

Derlenmiş UF2, ücretsiz Wokwi web arayüzündeki **Upload Firmware and Start Simulation** ile doğrudan çalıştırıldı. Lisans satın alınmadı. Mevcut diagram.json korunarak yüklendi. RP2350 firmware açılışı ve OLED ACK görüldü.

|Girdi|Model|GPIO LED 128→1|Inference ms|Sonuç|
|---:|---|---|---:|---|
|0|00000000|00000000|403.695|PASS|
|1|00000001|00000001|403.696|PASS|
|5|00000101|00000101|403.696|PASS|
|10|00001010|00001010|433.178|PASS|
|15|00001111|00001111|433.176|PASS|
|42|00101010|00101010|433.183|PASS|
|127|01111111|01111111|462.744|PASS|
|128|10000000|10000000|462.737|PASS|
|170|10101010|10101010|462.746|PASS|
|255|11111111|11111111|462.741|PASS|

`-1`, `256`, boş satır ve `abc`: dört hata yanıtı, LED=00000000. Sıra ve ekran görüntüleri `results/phase2/` içindedir. Geçersiz giriş öncesi 255 ile tüm LED'ler yanıyordu; sonra kapandıkları ekranda gözlendi. 170 ve 255 ekran görüntülerinde gerçek LED deseni ve OLED yazısı görsel olarak kontrol edildi; diğer örneklerde GPIO readback ve OLED metin/ACK kayıtları ile ekran görüntüleri saklandı. 15 testinin seri kanıtı ayrı dosyadadır; onun ilk ekran görüntüsü dosyaya kaydedilmedi.

Ortalama **436.159 ms**, aralık **403.695–462.746 ms**. Bu Wokwi'de firmware saatinden ölçülen emüle süre; fiziksel kart performansı değildir. Simülatör yaklaşık %35 gerçek zaman hızında çalıştığından 256 örneklik ek tarama başlatılmadı. Phase 1'in 256/256 CPU sonucu burada cihaz sonucu olarak tekrar sunulmadı.

## Demo başlatma

Çalışan geçici Wokwi sekmesi açık bırakıldı; kalıcı paylaşım URL'si oluşturulmadı. Açık demoda Serial Monitor'a sayı yazıp Enter'a basmak yeterlidir. Oturum kaybolursa ücretsiz yeniden yükleme adımları `docs/WOKWI_START.md` içindedir.

Yerel `wokwi.toml` hazırdır. Wokwi eklentisi ve geçerli erişimi bulunan VS Code ortamında **Wokwi: Start Simulator** tek komutuyla teslim UF2'si başlar. Bu makinede VS Code lisans/eklenti akışı doğrulanmadığından koşulsuz tek-tıklama iddiası yoktur. Tarayıcıdaki varsayılan sketch'i Compile ile çalıştırmak yerine mutlaka teslim UF2'sini yükleyin.

## Kalanlar

- Gerçek Pico 2 üzerinde aynı kabul testleri, güç/akım, gerçek gecikme ve stack/heap ölçümleri.
- Gömülü 256 değer taraması ve geçersiz model çıktısı fault injection.
- Kalıcı, yeniden açılabilir tek-adımlı demo erişimi; mevcut ücretsiz yükleme yöntemi birkaç manuel adım içerir.
- Phase 1'de görülmemiş sayılarda zayıf genelleme bulgusu değişmedi; dağıtım başarısı eğitimde görülen 256 değer içindir.

Kaynaklar: [Wokwi proje yapılandırması](https://docs.wokwi.com/vscode/project-config), [Pico 2 desteği](https://docs.wokwi.com/parts/board-pi-pico-2), [Pico SDK](https://github.com/raspberrypi/pico-sdk/releases/tag/2.3.1).
