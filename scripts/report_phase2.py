import json,re,hashlib
from pathlib import Path
r=Path(__file__).resolve().parents[1];out=r/'results/phase2'
logs=(out/'serial_15.txt').read_text()+'\n'+(out/'serial_acceptance.txt').read_text()
pattern=r'OK number=(\d+) model=([01]{8}) inference_us=(\d+) LED=([01]{8}) OLED=SAYI: (\d+)\|BIN: ([01]{8}) OLED_I2C=(\w+)'
tests=[]
for n,b,t,led,oled_n,oled_b,ack in re.findall(pattern,logs):
 expected=format(int(n),'08b') # Independent test oracle only.
 tests.append(dict(number=int(n),model=b,led_gpio_readback=led,oled_text=f'SAYI: {oled_n} | BIN: {oled_b}',oled_ack=ack,inference_us=int(t),passed=b==led==oled_b==expected and n==oled_n and ack=='ACK'))
assert len(tests)==10 and all(x['passed'] for x in tests)
errors=logs.count('ERR input=invalid expected=0..255 LED=00000000');assert errors==4
flash=int('1004c52c',16)-0x10000000;static=int('2000d2d0',16)-0x20000000
symbols=(r/'delivery/phase2/symbols.txt').read_text().splitlines()
weights=[line for line in symbols if re.search(r'_weight(?:_q|_s)?$',line)]
assert weights and all(line.split()[0].startswith('100') and line.split()[2].lower()=='r' for line in weights)
result={'target':'RP2350 ARM Cortex-M33 / PICO_BOARD=pico2','sdk':'2.3.1','flash_bytes':flash,'static_sram_bytes_including_padding':static,'minimum_heap_bytes':2048,'core0_stack_reserved_bytes':2048,'static_plus_min_heap_stack_bytes':static+4096,'model_weight_symbols_in_flash':len(weights),'acceptance':tests,'invalid_inputs':['-1','256','','abc'],'invalid_passed':errors,'inference_mean_ms':sum(x['inference_us'] for x in tests)/10000,'inference_min_ms':min(x['inference_us'] for x in tests)/1000,'inference_max_ms':max(x['inference_us'] for x in tests)/1000,'timing_environment':'Wokwi RP2350 emulated firmware clock; NOT physical board or host CPU benchmark','exhaustive_256_run':False,'physical_board_tested':False}
(out/'metrics.json').write_text(json.dumps(result,indent=2))
files=['BinaryLED-AI.uf2','BinaryLED-AI.elf','BinaryLED-AI.elf.map']
(r/'delivery/phase2/SHA256SUMS.txt').write_text('\n'.join(hashlib.sha256((r/'delivery/phase2'/f).read_bytes()).hexdigest()+'  '+f for f in files)+'\n')
rows='\n'.join(f"|{t['number']}|{t['model']}|{t['led_gpio_readback']}|{t['inference_us']/1000:.3f}|PASS|" for t in sorted(tests,key=lambda t:t['number']))
(r/'docs/PHASE2_REPORT.md').write_text(f'''# BinaryLED-AI — Phase 2

11 Aralık 2026. **Karar: PARTIAL.** Gerçek ARM firmware derlendi ve Wokwi kabul testleri geçti. Fiziksel Pico testi, kalıcı tek bağlantılı demo ve tam 256-girdi gömülü taraması tamamlanmadı.

## Derleme

Pico SDK 2.3.1, `PICO_BOARD=pico2`, RP2350 ARM Cortex-M33. Mevcut ortamda ARM derleyicisi/SDK yoktu. Yalnızca GCC ARM, newlib ve C++ başlıkları kuruldu; SDK ve TinyUSB ayrı `/home/mazedrone/BinaryLED-tools` altında tutuldu. SDK'nın picotool UF2 aracı otomatik derlendi. MazeDroneAI kaynakları ve model ağırlıkları değiştirilmedi, yeni eğitim yapılmadı.

`scripts/build_pico.sh` üretim komutudur. `delivery/phase2/` altında gerçek `BinaryLED-AI.uf2`, `BinaryLED-AI.elf`, `BinaryLED-AI.elf.map`, bölüm boyutları, sembol listesi ve SHA256 özetleri bulunur. ELF ARMv8-M mainline/Thumb/FPU mimarisiyle doğrulandı. UF2 dosya boyutu flash tüketimi değildir.

## Gerçek bellek kullanımı

|Ölçüm|Bayt|
|---|---:|
|Flash image: __flash_binary_end - 0x10000000|{flash}|
|Statik SRAM: vectors + data + bss + alignment|{static}|
|Minimum heap rezervi|2048|
|Core 0 stack rezervi|2048|
|Statik + minimum heap + stack|{static+4096}|
|INT8 çekirdek çalışma alanı (statik SRAM'e dahil)|46048|

Flash {flash/4194304*100:.2f}% / 4 MiB; statik SRAM {static/532480*100:.2f}% / 520 KiB. `.rodata` 278404 bayt, `.data` 5276 bayt, `.bss` 48416 bayt, vector table 272 bayt. Modelin {len(weights)} ağırlık/ölçek/norm sembolü `0x100...` flash adreslerinde salt-okunur bölümde doğrulandı. Ağırlıkların topluca SRAM'e kopyası yoktur. Float aktivasyon ve INT8 ağırlıklarla gerçek transformer hesaplanır. Heap/stack yüksek su seviyesi fiziksel cihazda ölçülmedi; linker rezervi çalışma zamanı tepe ölçümü değildir.

## Firmware

`firmware/pico_main.cpp` Pico SDK USB CDC, I2C SSD1306 ve GP2–GP9 LED sürüşünü içerir; `tiny_runtime.cpp` Phase 1 gerçek INT8 modelini kullanır. Çıktı değiştirilmeden LED'lere aktarılır. Klasik binary dönüşümü yalnızca bağımsız rapor/test oracle'ında vardır. İnference için Python, servis, internet veya API bağlantısı yoktur. Wokwi web arayüzünün internet gereksinimi modelin internet kullandığı anlamına gelmez.

OLED `SAYI: n` / `BIN: bbbbbbbb` gösterir. Seri kayıt sayı, model çıktısı, mikro-saniye, GPIO çıkış latch okuması, OLED metni ve I2C ACK içerir. Geçersiz girişte LED'ler kapanır. Geçersiz model sonucu için aynı güvenli kapatma yolu vardır; bu aşamada model-çıktısı fault injection yapılmadı.

## Wokwi kabul testleri

Derlenmiş UF2, ücretsiz Wokwi web arayüzündeki **Upload Firmware and Start Simulation** ile doğrudan çalıştırıldı. Lisans satın alınmadı. Mevcut diagram.json korunarak yüklendi. RP2350 firmware açılışı ve OLED ACK görüldü.

|Girdi|Model|GPIO LED 128→1|Inference ms|Sonuç|
|---:|---|---|---:|---|
{rows}

`-1`, `256`, boş satır ve `abc`: dört hata yanıtı, LED=00000000. Sıra ve ekran görüntüleri `results/phase2/` içindedir. Geçersiz giriş öncesi 255 ile tüm LED'ler yanıyordu; sonra kapandıkları ekranda gözlendi. 170 ve 255 ekran görüntülerinde gerçek LED deseni ve OLED yazısı görsel olarak kontrol edildi; diğer örneklerde GPIO readback ve OLED metin/ACK kayıtları ile ekran görüntüleri saklandı. 15 testinin seri kanıtı ayrı dosyadadır; onun ilk ekran görüntüsü dosyaya kaydedilmedi.

Ortalama **{result['inference_mean_ms']:.3f} ms**, aralık **{result['inference_min_ms']:.3f}–{result['inference_max_ms']:.3f} ms**. Bu Wokwi'de firmware saatinden ölçülen emüle süre; fiziksel kart performansı değildir. Simülatör yaklaşık %35 gerçek zaman hızında çalıştığından 256 örneklik ek tarama başlatılmadı. Phase 1'in 256/256 CPU sonucu burada cihaz sonucu olarak tekrar sunulmadı.

## Demo başlatma

Çalışan geçici Wokwi sekmesi açık bırakıldı; kalıcı paylaşım URL'si oluşturulmadı. Açık demoda Serial Monitor'a sayı yazıp Enter'a basmak yeterlidir. Oturum kaybolursa ücretsiz yeniden yükleme adımları `docs/WOKWI_START.md` içindedir.

Yerel `wokwi.toml` hazırdır. Wokwi eklentisi ve geçerli erişimi bulunan VS Code ortamında **Wokwi: Start Simulator** tek komutuyla teslim UF2'si başlar. Bu makinede VS Code lisans/eklenti akışı doğrulanmadığından koşulsuz tek-tıklama iddiası yoktur. Tarayıcıdaki varsayılan sketch'i Compile ile çalıştırmak yerine mutlaka teslim UF2'sini yükleyin.

## Kalanlar

- Gerçek Pico 2 üzerinde aynı kabul testleri, güç/akım, gerçek gecikme ve stack/heap ölçümleri.
- Gömülü 256 değer taraması ve geçersiz model çıktısı fault injection.
- Kalıcı, yeniden açılabilir tek-adımlı demo erişimi; mevcut ücretsiz yükleme yöntemi birkaç manuel adım içerir.
- Phase 1'de görülmemiş sayılarda zayıf genelleme bulgusu değişmedi; dağıtım başarısı eğitimde görülen 256 değer içindir.

Kaynaklar: [Wokwi proje yapılandırması](https://docs.wokwi.com/vscode/project-config), [Pico 2 desteği](https://docs.wokwi.com/parts/board-pi-pico-2), [Pico SDK](https://github.com/raspberrypi/pico-sdk/releases/tag/2.3.1).
''',encoding='utf8')
print(json.dumps(result,indent=2))
