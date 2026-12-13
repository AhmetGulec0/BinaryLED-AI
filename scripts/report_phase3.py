import json,hashlib
from pathlib import Path
r=Path(__file__).resolve().parents[1];out=r/'results/phase3'
before=json.loads((out/'protected_before.json').read_text(encoding='utf-8-sig'))
checks=[{'path':p['Path'],'unchanged':hashlib.sha256(Path(p['Path']).read_bytes()).hexdigest().upper()==p['Hash']} for p in before]
assert all(x['unchanged'] for x in checks)
(out/'protected_integrity.json').write_text(json.dumps(checks,indent=2))
tests=json.loads((out/'microphone_tests.json').read_text(encoding='utf8'))
size=sum(p.stat().st_size for p in (r/'voice/vosk-model-small-tr-0.3').rglob('*') if p.is_file())
microws='\n'.join('|'+str(t['expected'])+'|'+t.get('raw',{}).get('alternatives',[{}])[0].get('text','')+'|Başarısız / reddedildi|' for t in tests['tests'])
(r/'docs/PHASE3_REPORT.md').write_text(f'''# Phase 3 — Türkçe bilgisayar mikrofonu girişi

11 Aralık 2026. **Akademik teslim kararı: PARTIAL.** Çalışan Phase 2 firmware, model ağırlıkları ve devre korunmuştur. Yeni TinyStories eğitimi yapılmadı. Bu aşama yeni masaüstü giriş katmanıdır; Vosk Pico'da çalışmaz.

## Mimari ve teslim

Bilgisayar mikrofonu → yerel Vosk küçük Türkçe model → katı Türkçe sayı çözümleyicisi → kullanıcı onayı → yalnızca ASCII ondalık sayı + satır sonu → USB CDC → mevcut Pico 2 TinyStories → firmware binary yanıtı. Bilgisayarda binary dönüşümü yoktur. Bağlantı yokken GUI binary alanı boş kalır. Seri yanıt numarası ve bit biçimi kontrol edilir, yanlış biçim/timeout hata gösterir; matematiksel binary cevabı bilgisayarda hesaplanıp değiştirilmez.

`voice/demo.py` Tkinter arayüzü; `numbers_tr.py` çözümleyici; `audio_input.py` yerel ses tanıma; `requirements-lock.txt` kurulum kaydı. Masaüstünde BinaryLED AI kısayolu ve kökte Start-BinaryLED.cmd oluşturuldu. `docs/VOICE_DEMO.md` yazılı, mikrofon ve WAV komutlarını içerir.

## Vosk değerlendirmesi

Resmî `vosk-model-small-tr-0.3` indirildi (yaklaşık 35 MB ZIP; açılmış dosyalar {size:,} bayt). Vosk 0.3.45, sounddevice 0.5.3 ve pyserial 3.5 ayrı `.venv-voice` ortamındadır. Model yüklendi ve gerçek ses akışını işledi. Kurulum/indirme haricinde tanıma ağ isteği kullanmaz. Türkçe modelin yayımlanmış WER metriği olmadığından doğruluk yüzdesi varsayılmadı. Ses verisi diske kaydedilmedi; yalnızca tanınan metin/test sonuçları yerelde saklandı.

Güven filtresi her kelime için en az 0,80 Vosk güven puanı ve yakın alternatif sayılarda reddetme uygular. Bunlar kalibre edilmiş olasılıklar değildir; kullanıcı gönderme öncesi sayıyı doğrular. İlk sürümde `SetMaxAlternatives` ile dönen kelimelerde güven alanının bulunmaması hatalı düşük-güven reddine yol açtı. Düzeltme: aynı PCM üzerinde birincil decoder'dan kelime güvenleri, ikinci decoder'dan alternatifler alınır. Şema regresyon birim testi eklendi. Düzeltme sonrası beş hedefli gerçek ses başarı testi tamamlanmadı; ilk başarısız kayıtlar saklandı.

## Testler

Türkçe kanonik ifadeler **256/256**, rakamla giriş **256/256**, boşluk varyantları **256/256** geçti. 23 geçersiz ifade ve iki güven/belirsizlik durumu reddedildi. Bunlar **metin/birim testidir; konuşma tanıma doğruluğu değildir**. `on beş`→15, `kırk iki`→42 ve `iki yüz elli beş`→255 dahil tüm değerler test edildi.

Kullanıcı hazır olduğunu belirttikten sonra varsayılan HyperX mikrofonunda beş altı-saniyelik kayıt açıldı. Sonuçlar:

|Beklenen|Vosk ham metin|Sonuç|
|---:|---|---|
{microws}

Bu 0/5 hedef eşleşmesi modelin genel Türkçe doğruluk ölçüsü değildir: ilk üç pencerede metin çıkmadı, son iki pencerede hedef dışı sözler alındı; kayıt zamanlaması/kullanıcı katılımı kontrollü bir veri seti oluşturmadı. Yine de gerçek mikrofon erişimi ve Vosk'un gerçek ses işlediği gözlendi. Yapay ses kullanılmadı; hiçbir metin testi mikrofon testi olarak sunulmadı. Ekran görüntüsünde görülen “beş” reddinin güven-şeması nedeni ayrıca düzeltildi.

## Bağlantılar

Fiziksel kart yok; COM port taraması boş döndü. USB Serial gönderme/alma katmanı hazır ancak gerçek kartta uçtan uca doğrulanmadı. Firmware dosyaları değiştirilmedi.

Ücretsiz Wokwi tarayıcı ortamı için masaüstü uygulamasına otomatik seri köprü kurulmadı. Açık Wokwi sekmesi bulunmadı; yerel COM portu da yok. Resmî RFC2217 özelliği VS Code ortamı içindir; bunun için lisans/kurulum veya mevcut wokwi.toml değişikliği yapılmadı. Hazır manuel demo: GUI sayıyı çözer, yalnızca ondalık değeri panoya kopyalar; kullanıcı mevcut Phase 2 Wokwi Serial Monitor'a yapıştırır. Binary/LED sonucu Wokwi'de gerçek firmware tarafından üretilir; masaüstüne sahte geri dönüş yapılmaz. Phase 3 sırasında yeni Wokwi uçtan uca ses testi yapılmadı.

## ADC hazırlığı

GP26/ADC0 boş pin olarak belirlendi. `docs/ADC_MICROPHONE.md` analog ön yükselteç, 0–3,3 V güvenli aralık, bias, filtre ve 16 kHz FIFO/DMA önerisini içerir. Fiziksel ADC yakalama ve Pico'da konuşma tanıma doğrulanmadı. Vosk'un boyutu Pico belleğini aşar; Vosk bilgisayarda kalır.

## Kalan sınırlılıklar

Kontrollü beş gerçek sayı kaydıyla düzeltilmiş güven filtresinin doğrulanması; gerçek USB kart bağlantısı; manuel Wokwi ses demosu; ADC donanım prototipi. Karar PARTIAL: tekrarlanabilir yazılı demo ve ses giriş altyapısı hazır, konuşma doğruluğu/cihaz uçtan uca başarı iddiası için yeterli kanıt yok.

Kaynaklar: [Vosk modelleri](https://alphacephei.com/vosk/models), [Wokwi seri erişimi](https://docs.wokwi.com/vscode/project-config), [Pico ADC API](https://www.raspberrypi.com/documentation/pico-sdk/hardware.html).
''',encoding='utf8')
print('Phase 3 report saved; protected files unchanged:',len(checks))
