import json,hashlib
from pathlib import Path
from numbers_tr import parse_number
r=Path(__file__).resolve().parents[1];out=r/'results/phase3/voice_fix';out.mkdir(parents=True,exist_ok=True)
old=json.loads((r/'results/phase3/microphone_tests.json').read_text(encoding='utf8'))
audit=[]
for x in old['tests']:
    raw=x['raw'];alt=raw.get('alternatives',[{}])[0];text=alt.get('text','')
    try:n=parse_number(text)
    except ValueError:n=None
    audit.append({'expected':x['expected'],'raw_text':text,'parsed_decimal':n,'target_match_from_text':n==x['expected'],'word_confidence_present':all('conf' in w for w in alt.get('result',[])) if alt.get('result') else False,'pcm_available':False,'rms':None,'actual_duration':None,'sample_rate_requested_in_old_code':16000,'device_default_rate':44100})
(out/'prior_audit.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2),encoding='utf8')
livepath=out/'live_results.json';live=json.loads(livepath.read_text(encoding='utf8')) if livepath.exists() else {'tests':[]}
new=live['tests'];passed=sum(t['passed'] for t in new)
low=[t for t in new if t['raw'].get('audio_diagnostics',{}).get('rms_dbfs',0)<-50]
rows=[]
for t in new:
    a=t['raw'].get('audio_diagnostics',{})
    rows.append(f"|{t['expected']}|{t['recognized_text'] or '(boş)'}|{t['parsed_decimal']}|{t['accepted_decimal']}|{a.get('rms_dbfs',0):.1f}|{a.get('actual_rate','—')}|{a.get('duration_seconds',0):.2f}|{'PASS' if t['passed'] else 'FAIL'}|")
before=json.loads((r/'results/phase3/protected_before.json').read_text(encoding='utf-8-sig'))
unchanged=all(hashlib.sha256(Path(x['Path']).read_bytes()).hexdigest().upper()==x['Hash'] for x in before)
summary={'completed':len(new),'planned':5,'passed':passed,'success_rate_completed':passed/len(new) if new else None,'all_five_completed':len(new)==5,'protected_files_unchanged':unchanged,'correction_rounds':1,'previous_pcm_available':False}
(out/'summary.json').write_text(json.dumps(summary,indent=2))
section=f'''## 12 Aralık 2026 — Ses tanıma sorununa tek düzeltme turu

### Önceki kayıtların incelenmesi

Önceki beş denemenin **WAV/PCM verisi saklanmamıştı**; yalnızca `microphone_tests.json` ham Vosk çıktıları var. Bu nedenle önceki sesleri yeniden oynatma, yeni decoder ile yeniden tanıma, RMS/tepe/kırpılma veya gerçek kayıt süresini geriye dönük ölçme mümkün değil. Kod 16 kHz mono PCM16, 6 saniye istiyordu; HyperX aygıtının varsayılan frekansı 44,1 kHz idi. Bunların farklı olması tek başına örnekleme hatası kanıtı değildir; ses sürücüsü örnekleme dönüşümü yapabilir.

Eski ham metinler sırasıyla boş, boş, boş, `alo alo`, `beş`. Aynı parser ile yeniden değerlendirildiğinde yalnızca son metin 5 olarak çözülebilir; son testin hedefi 255 olduğundan eski beşli hedef eşleşmesi yine **0/5**. Eski alternatifli çıktılarda kelime güven alanı bulunmadığı için yeni güven filtresi geriye dönük güvenilir biçimde uygulanamaz. `confidence=340...` gibi alternatif skorları kelime olasılığı gibi kullanmadık.

### Kök neden ve yapılan düzeltme

Kanıtlanan yazılım hatası: alternatifli Vosk JSON'unda kelime `conf` alanı bulunmadığı hâlde eski filtre eksik alanı sıfır sayıyordu. Önceki düzeltmedeki iki decoder yaklaşımı korundu: birincil decoder gerçek kelime güvenlerini, ikincisi alternatifleri verir. İlk 0/5'in tamamı bu hatayla açıklanamaz; boş/hedef dışı konuşmalar ve otomatik zamanlanan pencereler ayrıca sorun oluşturmuştur. Eski ses seviyeleri bilinmediğinden “mikrofon kısıktı/bozuktu” kesin nedeni ileri sürülmez.

Bu turda bütün testler için **aynı 0–255 Türkçe ifade sözlüğü ve `[unk]`** kullanıldı. Hedef sayı yalnızca test penceresinde gösterilir ve sonradan kıyaslanır; `listen`/decoder'a hedef parametresi verilmez. Yeni model veya eğitim yok. Sınırlı sözlük sayı dışı konuşmayı yanlış sayıya zorlayabilir; `[unk]`, katı dilbilgisi, kelime güveni ve alternatif reddi bu riski azaltır, tamamen ortadan kaldırmaz.

Mevcut mikrofon seçim kutusu korundu; kayıt sırasında RMS dBFS seviye çubuğu eklendi. Yeni testler kullanıcı başlatmalı ayrı pencerede yürütülür; “DİNLENİYOR” durumu görünür. Her kayıt için cihaz adı, varsayılan/gerçek frekans, PCM formatı, frame sayısı, ölçülen süre, RMS, dBFS, tepe, kırpılma ve PortAudio hata durumu saklanır. Yeniden değerlendirme için gerçek WAV'lar yerelde saklanır.

### Yeni gerçek mikrofon sonuçları

Tamamlanan: **{len(new)}/5**. Kabul edilen doğru hedef: **{passed}/{len(new)}**{f' (%{passed/len(new)*100:.1f})' if new else ''}. {'Beş test tamamlandı.' if len(new)==5 else 'Beş test tamamlanmadı; eksik testler başarılı sayılmadı.'}

|Beklenen|Gerçek Vosk metni|Çözümlenen sayı|Filtrenin kabulü|RMS dBFS|Hz|Süre sn|Sonuç|
|---:|---|---:|---:|---:|---:|---:|---|
{chr(10).join(rows)}

Tam ham çıktılar ve tanılama: `results/phase3/voice_fix/live_results.json`; WAV: `test_1.wav` ... `test_5.wav` (yalnızca tamamlananlar). Eski audit: `prior_audit.json`. Beklenen sonuç decoder sözlüğünü testten teste değiştirmez. Yapay ses veya metin fixture'ı gerçek mikrofon başarısı olarak raporlanmadı. Sessiz PCM ile yalnızca decoder'ın sayı uydurmadığı kontrol edildi; bu bir ses tanıma doğruluk testi değildir.

Yeni ölçümlerde {len(low)} kayıt −50 dBFS altında kaldı. İlk yeni kayıtta RMS −78,5 dBFS, tepe 0,00235 tam ölçek, 16 kHz/6,00 saniye ve sıfır akış hatası ölçüldü. Bu, decoder'a ulaşan sesin çok düşük olduğunu gösterir; mute, uzak mikrofon veya konuşmanın pencere dışında kalması olasılıkları fiziksel olarak ayrı ayrı doğrulanmadı. Yazılımda bunu gizlemek için güven eşiği düşürülmedi veya beklenen cevap enjekte edilmedi.

### Sınırlar

Tek düzeltme turu uygulandı. Gerçek ses yanlışsa ham sonuç ve ret nedeni kayıtta bırakılır. Mikrofon testi sırasında başka kayıt uygulamalarını kapatmak ve seçilen mikrofonu kontrol etmek gerekir. Firmware/model teslimlerinin hash bütünlüğü: **{'değişmedi' if unchanged else 'UYUŞMAZLIK'}**. Pico firmware, TinyStories ve Wokwi devresi değiştirilmedi. Yeniden demo açılışında yeni seviye göstergesi yüklenir. Bu küçük örneklem genel Türkçe ASR doğruluğu kanıtı değildir.

---

'''
p=r/'docs/PHASE3_REPORT.md';oldreport=p.read_text(encoding='utf8')
marker='## 12 Aralık 2026 — Ses tanıma sorununa tek düzeltme turu'
if marker in oldreport:oldreport=oldreport.split('---\n\n',1)[1]
p.write_text(section+oldreport,encoding='utf8')
print(json.dumps(summary))
