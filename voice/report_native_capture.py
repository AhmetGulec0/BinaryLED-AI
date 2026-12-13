import json,hashlib
from pathlib import Path
r=Path(__file__).resolve().parents[1];out=r/'results/phase3/capture_native_wasapi';out.mkdir(parents=True,exist_ok=True)
p=out/'live_results.json';tests=json.loads(p.read_text(encoding='utf8'))['tests'] if p.exists() else []
rows=[]
for t in tests:
 a=t['raw'].get('audio_diagnostics',{});levels=a.get('channel_stats',[])
 rows.append(f"|{t['expected']}|{t['recognized_text'] or '(boş)'}|{t['parsed_decimal']}|{t['accepted_decimal']}|{' / '.join(str(round(c['rms_dbfs'],1)) for c in levels)}|{a.get('selected_channel_1based','—')}|{a.get('duration_seconds','—')}|{'PASS' if t['passed'] else 'FAIL'}|")
before=json.loads((r/'results/phase3/protected_before.json').read_text(encoding='utf-8-sig'))
intact=all(hashlib.sha256(Path(x['Path']).read_bytes()).hexdigest().upper()==x['Hash'] for x in before)
summary={'protected_unchanged':intact,'completed':len(tests),'passed':sum(x['passed'] for x in tests),'first_onbes_pass':bool(tests and tests[0]['passed']),'other_tests_allowed':bool(tests and tests[0]['passed'])}
(out/'summary.json').write_text(json.dumps(summary,indent=2))
section=f'''## 12 Aralık 2026 — Python ses yakalama / doğal örnekleme incelemesi

Windows izinleri ve fiziksel mikrofon kullanıcı tarafından başka uygulamalarda doğrulandı. Bu inceleme yalnızca Python yakalama/PCM yolundadır.

### Bulgular

Tüm PortAudio cihazları `results/phase3/capture_native/devices.json` içinde saklandı. HyperX girişleri: MME **1**, DirectSound **9**, WASAPI **20**, WDM-KS **32**; her biri iki giriş kanalı bildiriyor. MME/DirectSound varsayılan 44100 Hz, WASAPI 48000 Hz. Realtek girişleri ve API eşleştirmeleri de listede. Önceki kod MME 1 üzerinde sürücüye 16 kHz/tek kanal istiyordu; bu seçim doğal biçim ve diğer giriş kanalını ölçmeden varsayıyordu.

Eski kodda **iki kez normalizasyon saptanmadı**: RawInputStream int16 baytları doğrudan Vosk'a gidiyordu; /32768 yalnızca RMS ölçümündeydi. Önceki gerçek WAV'ın başlığı 16 kHz, mono, 16-bit PCM, 96000 frame (6 s); dosyadan yeniden ölçülen RMS −78,496 dBFS. Dolayısıyla düşük seviye sadece arayüzün yanlış RMS hesabı değildi; WAV örnekleri de düşüktü. Bu, tek başına sürücünün veya fiziksel mikrofonun kök neden olduğunu kanıtlamaz.

Bu oturumdaki ilk açılış girişimi **Windows WDM-KS / PaErrorCode −9999 / DeviceIoControl 0x490** ile kayıt başlamadan başarısız oldu (`results/phase3/capture_native/live_results.json`). Bu ses tanıma denemesi değil, sürücü açılış hatasıdır. Sonraki test penceresi açıkça yalnızca HyperX **Windows WASAPI** girişini sunar. Aynı isimli sürücü kopyalarını ayırt etmek için ana arayüz cihaz adlarına API adı eklendi.

### Yapılan düzeltme

`capture_native.py`: doğal frekansta float32, mevcut en çok iki giriş kanalı. Kanallar ayrı ölçülür; karşıt fazlı kanalların ortalamasında oluşabilecek iptali önlemek için daha yüksek RMS'li kanal seçilir. Seçim konuşmanın hedefinden bağımsızdır; daha yüksek RMS her koşulda daha iyi konuşma demek değildir, kanal ölçümleri bu nedenle saklanır.

Mono float sinyal 64-tap Hamming pencereli sinc alçak geçiren FIR/polyphase ile 16 kHz'e dönüştürülür. Kazanç/tepe normalizasyonu veya otomatik yükseltme yoktur. Son adımda yalnızca bir kez ×32768, yuvarlama ve int16 aralığına kırpma yapılır. Vosk'a **başlıksız signed PCM16 little-endian, 16000 Hz, tek kanal** verilir. Ham doğal-hız stereo WAV, dönüştürülmüş PCM WAV, kanal RMS/tepe, seçili kanal, akış hatası, süre ve nicemleme hatası saklanır.

Sayısal dönüşüm kontrolleri: 44,1/48 kHz'den 16 kHz'e 0,2 s girdide 3200 örnek; 1 kHz genliği yaklaşık %0,22 içinde korundu; 12 kHz bileşeni bastırıldı; nicemleme hatası en fazla yarım int16 LSB düzeyinde. Bunlar sentetik **DSP birim kontrolleridir**, gerçek konuşma başarısı değildir. Kayıtların PCM dosyaları test penceresindeki “Ham kaydı dinle” / “Vosk PCM kaydını dinle” düğmeleriyle kullanıcı tarafından dinlenebilir.

### Gerçek test sonucu

Tamamlanan gerçek WASAPI test sayısı: **{len(tests)}**. Başarılı hedef eşleşmesi: **{sum(t['passed'] for t in tests)}/{len(tests)}**. {'İlk on beş testi başarılı; diğer dört sayı açıldı.' if summary['first_onbes_pass'] else 'İlk on beş testi başarılı doğrulanmadı; diğer dört sayı testine geçilmedi.'}

|Beklenen|Gerçek metin|Çözümlenen|Kabul edilen|Kanal RMS dBFS|Seçili kanal|Süre sn|Sonuç|
|---:|---|---:|---:|---|---:|---:|---|
{chr(10).join(rows)}

Ham çıktı, hata ve ses biçimi bilgileri `results/phase3/capture_native_wasapi/live_results.json` dosyasındadır (yalnızca gerçekleşen kayıtlar). Beklenen sayı decoder'a verilmez; tüm testler aynı 0–255 dilbilgisini kullanır. İlk ses testi başarısızsa uygulama diğer dört kayıt düğmesini açmaz. İlk kayıt gerçekleşmediyse başarı oranı ölçülmüş değildir.

### Sonuç ve sınırlar

Doğrulanan teknik bulgu sürücü açılış hatası ve eski kayıttaki düşük PCM seviyesidir; eski mono kanalı/sürücü dönüşümünün düşük seviyeye **neden olduğu henüz kesin kanıtlanmış değildir**. Yeni yol bu belirsizlikleri ayrı ayrı ölçer. Nihai akustik neden gerçek kanal ölçümleri ve kullanıcının WAV'ı dinlemesiyle değerlendirilmelidir. Firmware ve model dosyaları hash kontrolünde **{'değişmedi' if intact else 'UYUŞMAZLIK'}**; TinyStories eğitimi veya model indirmesi yapılmadı. Wokwi devresi değiştirilmedi.

---

'''
report=r/'docs/PHASE3_REPORT.md';old=report.read_text(encoding='utf8');marker='## 12 Aralık 2026 — Python ses yakalama / doğal örnekleme incelemesi'
if old.startswith(marker):old=old.split('---\n\n',1)[1]
report.write_text(section+old,encoding='utf8');print(json.dumps(summary))
