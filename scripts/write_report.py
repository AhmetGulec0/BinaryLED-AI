import json,hashlib
from pathlib import Path
from train import ROOT,save_json
def read(p):return json.loads((ROOT/p).read_text())
m=read('results/metrics.json');q=read('results/int8_dequantized_metrics.json');native=read('results/native_metrics.json')
manifest=read('data/manifest.json');tok=read('results/tokenizer.json');layout=read('models/deployment_int8_layout.json')
workspace=int((ROOT/'results/native_workspace.txt').read_text().strip().split('=')[1])
def pct(x):return f'{100*x:.2f}%'
rows=[]
for label,v in [('Önce: görülmemiş test',m['before']),('Sonra: görülmemiş test',m['after_unseen_test']),('Dağıtım FP32: eğitimde görülen tüm değerler',m['deployment_seen_all256']),('Dağıtım INT8 dequantize PyTorch',q),('Dağıtım INT8 C++: kanonik 256 giriş',native)]:
    rows.append(f"|{label}|{v['samples']}|{pct(v['exact_accuracy'])}|{pct(v['bit_accuracy_invalid_as_zero'])}|{pct(v['invalid_rate'])}|")
hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in (ROOT/'models').rglob('*') if p.is_file()}
save_json(ROOT/'results/artifact_hashes.json',hashes)
report=f'''# Phase 1 — BinaryLED-AI

Tarih: 11 Aralık 2026, Europe/Istanbul. Karar: **PARTIAL**.

## Gerçekleştirilen çalışma ve sınırlar

Orijinal TinyStories 260K checkpoint, SentencePiece tokenizer, llama2.c PyTorch mimarisi ve lisansı MazeDroneAI'den yeni projeye kopyalandı. V5 checkpoint eğitim başlangıcı olarak kullanılmadı. İki deney de orijinal checkpoint'ten ayrı başlatıldı. Kurulu WSL PyTorch ortamı kullanıldı, yeni kurulum veya ücretli servis yapılmadı. Kaynak ağırlık bütünlüğü kayıtları `results/source_weights_hashes.json` ve `results/source_integrity.json` içindedir.

Pico 2 devresi ve gerçek modeli hesaplayan firmware/C++ kaynakları üretildi. **ARM firmware derlemesi, Wokwi'de çalıştırma ve fiziksel Pico 2 testi yapılmadı. UF2/ELF teslim edilmedi.** Mevcut sistemde Arduino/Pico hedef toolchain bulunmadığından süreyi kurulumla tüketmek yerine native CPU doğrulaması yapıldı. Aşağıdaki süreler bilgisayar ölçümüdür.

## Veri ve sızıntı kontrolü

Seed 2026 ile 192/32/32 farklı sayı eğitim/doğrulama/test olarak ayrıldı. Örnek sayıları: {manifest['counts']}. Sayı ve prompt kesişimleri sıfırdır; farklı biçimde yazılmış aynı sayı farklı kümelere geçmez. Aynı bit tokenlarının kümelerde bulunması beklenen sözlük paylaşımıdır. Test sonuçları model seçiminde kullanılmadı. Genelleme checkpoint'i yalnızca doğrulama loss'u ile seçildi.

Eğitim biçimleri `D7=`, `D007=`, `D 7 =`; yinelenen promptlar kaldırıldı. Kullanıcıdan alınan ondalık sayı firmware'de kanonik biçime normalleştirilir. Bu işlem binary cevabı hesaplamaz. BOS ve EOS dahil context 32 token; özgün tokenizer 512 token, protokolde bilinmeyen token yok. C++ yalnızca kanonik protokol için tokenizer uygular; tüm 256 girişte SentencePiece ile eşdeğerliği export sırasında assert ile doğrulanır.

## Eğitim ve gerçek autoregressive ölçümler

260032 parametrenin tamamı AdamW, lr=0.002, weight_decay=0.01, batch=64, seed=42, CPU/4 thread ile fine-tune edildi. Genelleme en çok 140 saniye, dağıtım en çok 180 saniye ve her biri en çok 4000 adımla sınırlandı. Tam geçmiş `results/*_training.json` ve `results/training.log` içindedir. Seçilen ağırlıklar iki ayrı checkpoint'te saklanır; optimizer durumu dahil değildir.

Üretim her adımda 512 tokenlık tüm sözlükte argmax yapar ve kendi önceki tokenlarını kullanır. Teacher-forced doğruluk raporlanmadı. Çıktı 12 yeni tokenla sınırlandırılır. Sekiz karakterin hepsinin 0/1 olması ve EOS zorunludur; geçersiz çıktı bağımsız ölçümde yanlış sayılır. Bit metriğinde geçersiz örneğin sekiz biti de yanlış kabul edilir. Tam doğruluk ile sekiz bitin tamamının doğru olması aynı metriktir.

|Deney|Örnek|Tam / sekiz-bit doğruluk|Bit doğruluğu|Geçersiz çıktı|
|---|---:|---:|---:|---:|
{chr(10).join(rows)}

**Görülmemiş sayı genellemesi zayıftır.** Dağıtım deneyindeki 256 sayının tamamı eğitimde vardır; bu deney başarısı genelleme kanıtı değildir. Bir seed ve bir bölme kullanıldı; çoklu seed veya dış dağılım testi yapılmadı. Test ayrımı yalnızca ayrı genelleme deneyi için geçerlidir; dağıtım modeline geçince önceki test sayıları da eğitim kapsamına girer.

FP32 PyTorch tek istek ortalaması {m['single_request_ms']['mean']:.3f} ms (20 warm CPU örneği; min {m['single_request_ms']['min']:.3f}, max {m['single_request_ms']['max']:.3f}). INT8 C++ tek istek ortalaması {native['single_request_ms']['mean']:.3f} ms (256 örnek; min {native['single_request_ms']['min']:.3f}, max {native['single_request_ms']['max']:.3f}). Bunlar farklı backend ölçümleridir, Pico gecikmesi olarak kullanılmaz. Native ve dequantize PyTorch kanonik çıktı uyumu: {pct(native['pytorch_int8_dequantized_output_agreement'])}.

## Model boyutu ve Pico 2 fizibilitesi

|Kalem|Boyut|
|---|---:|
|Genelleme PyTorch checkpoint|{m['checkpoint_bytes']['generalization']:,} bayt|
|Dağıtım PyTorch checkpoint|{m['checkpoint_bytes']['deployment']:,} bayt|
|Ham FP32 parametreleri|{tok['parameters']*4:,} bayt|
|INT8 matrisler + FP32 satır ölçekleri + FP32 normlar|{layout['bytes']:,} bayt|
|Native çekirdeğin sabit çalışma alanı|{workspace:,} bayt|
|OLED framebuffer|1,024 bayt|

Pico 2 sınırı 520 KiB SRAM (532480 bayt), 4 MiB flash (4194304 bayt). Ham FP32 ağırlıkları SRAM'e kopyalamak sığmaz; flash'a sığar. Önerilen ve kaynak kodunda uygulanan yol: `const` INT8 matrisleri flash/XIP'de tutmak, her satırın ölçeğini çarpımda kullanmak, norm/aktivasyonları float tutmak. Bu, tam integer inference değildir. GQA KV cache 5 katman × 32 context × 32 KV boyutu × 2 × 4 = 40960 bayttır. Toplam çekirdek çalışma alanı yukarıda `sizeof` ile ölçülmüştür. Tokenizer'ın tamamı SRAM'e taşınmaz.

Model payload'u + çalışma alanı bellek açısından elverişlidir; **kesin uygunluk için ARM linker map, static RAM, stack/heap yüksek su seviyesi, Arduino/USB/I2C ve OLED ek yükleri ölçülmelidir.** Flash yerleşimi hedef linker ile henüz doğrulanmadı. Ağırlıkların tamamını RAM'e açan bir PyTorch benzeri runtime hedeflenmiyor. Native binary'nin boyutu hedef firmware boyutu değildir. INT8 export biçimi özel tensor sırası ve satır ölçeklerinden oluşur; genel TFLite dosyası değildir.

## Devre ve firmware

`diagram.json`: `board-pi-pico-2`, sekiz sarı LED, her biri için 330Ω direnç, ortak GND, SSD1306 0x3C. Soldan sağa 128/64/32/16/8/4/2/1 sırasıyla GP2–GP9. OLED SDA GP20, SCL GP21, 3V3/GND. Serial Monitor USB `Serial` üzerinden giriş alır.

Firmware her yeni tamamlanmış satırda önce LED'leri kapatır. 0–255 dışı, bozuk veya taşan satır reddedilir. Model sonucu geçersizse LED'ler kapalı kalır. Doğru biçimli fakat yanlış cevap algoritmayla değiştirilmez. OLED sayı yerine model bitlerini veya OFF/WAIT durumunu gösterir. Native C++ attention, RoPE, RMSNorm, SwiGLU, GQA/KV cache ve gerçek ağırlıklardan tüm-sözlük token seçimi içerir. PC'ye inference isteği gönderen bir köprü içermez.

## Doğrulama kayıtları

- Veri kesişimi ve tokenizer/context assert'leri eğitim başlangıcında çalıştı.
- Ham test çıktı/tokenları `before_predictions.json`, `unseen_predictions.json`, `deployment_predictions.json` içinde saklandı.
- Quantization sonrası ölçümler ve C++ / PyTorch karşılaştırması yapıldı; bağımsız oracle yalnızca test scriptlerinde kullanılır.
- `protocol_test.txt`: negatif, taşan, kesirli, metin ve bozuk bit çıktısı kontrolleri C++ address/undefined sanitizer ile geçti. Bu yardımcı işlev testi fiziksel LED kapanış testi değildir.
- `diagram.json` yapısal kontrolleri geçti; görsel/simülasyon doğrulaması yapılmadı.

## Phase 2 için kalanlar

1. Arduino-Pico RP2350 hedefinde derleme; linker map ile flash/SRAM yerleşimi ve math fonksiyonlarının doğrulanması.
2. Wokwi'de ve gerçek Pico 2'de 0–255 exhaustive test, LED sırası/OLED/seri taşma/geçersiz model fault-injection testleri.
3. Gerçek cihaz gecikmesi, stack/heap, watchdog/seri arayüz yanıt verme davranışı ve enerji ölçümü.
4. Genelleme iddiası isteniyorsa yeni, önceden belirlenmiş deney tasarımı; eğitimde görülmüş 256 değer başarısını ayrı tutma.

## Kaynaklar

- [Orijinal TinyStories 260K](https://huggingface.co/karpathy/tinyllamas/tree/main/stories260K)
- [Wokwi Pico 2 desteği, pinler, USB ve Arduino core](https://docs.wokwi.com/parts/board-pi-pico-2)
- [Wokwi SSD1306](https://docs.wokwi.com/parts/board-ssd1306)
- [Wokwi direnç bileşeni](https://docs.wokwi.com/parts/wokwi-resistor)

Kaynaklar 11 Aralık 2026 tarihinde kontrol edildi. Firmware hedefi gerçek cihazdır; doğrulanan inference ortamı yalnızca WSL CPU'dur.
'''
(ROOT/'docs/PHASE1_REPORT.md').write_text(report,encoding='utf-8')
print('Report saved.')
