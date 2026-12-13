## 12 Aralık 2026 — Dahili Realtek mikrofonuna geçiş

**Sonuç: PARTIAL.** İlk “on beş” testi başarılı oldu; ardından 5, 42, 128 ve 255 birer kez gerçek mikrofonla denendi. Ham sayı eşleşmesi **3/5 (%60)**, güven filtresinden geçen doğru sonuç **2/5 (%40)**. Hatalar saklandı; başarı oranını artırmak için tekrar veya hedefe göre decoder ayarı yapılmadı.

### Kalıcı giriş ve ses yolu

Dahili `Mikrofon Dizisi (Realtek(R) Audio)` / `Windows WASAPI` tespit edildi (bu oturumda cihaz 21). Seçim cihaz numarasını sabitlemek yerine ad + WASAPI üzerinden yapılır. Uygulamanın varsayılanı Realtek'tir; HyperX kullanımı yakalama katmanında engellenir. `voice/microphone_profile.json` kalıcı seçimi ve kısmi doğrulama durumunu kaydeder. Windows'un sistem varsayılanı değiştirilmedi. Değişikliği yüklemek için açık eski demo pencereleri kapatılıp masaüstü kısayoluyla yeniden açılmalıdır.

Doğal giriş **48000 Hz, iki kanal, float32**. Her iki kanalın RMS/tepe/kırpılma değerleri kaydedilir; daha güçlü kanal mono kaynak seçilir. Kanal RMS'i sinyal gücünü gösterir, tek başına anlaşılabilirlik/SNR garantisi değildir. FIR alçak geçiren dönüşümden sonra Vosk'a **16000 Hz mono signed PCM16 little-endian** gönderilir. Decoder tüm 0–255 Türkçe ifadeler için aynı sözlüğü kullanır; beklenen sayı yalnızca sonradan test değerlendirmesine girer.

Gerektiğinde sınırlandırılmış kazanç kullanılır: RMS 0,001–0,02 aralığındaysa en çok 4×, hedef RMS 0,05 ve tepe en çok 0,90. Çok düşük seviye/sessizlik yükseltilmez. Ham doğal-hız WAV'a kazanç uygulanmaz. Bu beş kayıtta Vosk PCM'sinde **0 kırpılan örnek**, **0 akış hatası** ölçüldü. Kazanç verilen kayıtlar tabloda açıkça belirtilir; bu normalizasyonun başarıya tek başına neden olduğu ileri sürülmez.

### Gerçek test sonuçları

|Beklenen|Gerçek tanınan metin|Çözümlenen|Kabul edilen|PCM RMS dBFS|Kazanç|Sonuç|
|---:|---|---:|---:|---:|---:|---|
|15|on beş|15|15|-28.54|1.000|PASS|
|5|beş|5|5|-27.42|3.946|PASS|
|42|beş üç iki|None|None|-24.91|1.000|FAIL|
|128|yüz yirmi sekiz|128|None|-26.02|3.461|FAIL|
|255|yüz elli beş|155|None|-26.02|2.741|FAIL|

128 doğru metin olarak çözümlendi ancak yakın bir alternatif sayı yüzünden mevcut güven filtresi tarafından reddedildi. 255 için “yüz elli beş” = 155 çıktı ve belirsizlik nedeniyle reddedildi. 42 için “beş üç iki” geçersiz ifade çıktı. Bu hataları gizlemek için beklenen değer yerleştirilmedi; güven eşiği test sonucuna göre düşürülmedi.

### Kayıtlar ve sınırlılıklar

`results/phase3/realtek/live_results.json`: tüm ham Vosk çıktıları, kanal ölçümleri, süreler, biçim ve kazanç. `summary.json`: başarı oranları. Her sayı için `15_native_stereo.wav` gibi doğal-hız ham WAV ve `15.wav` gibi Vosk PCM WAV'ları vardır. Dosyalar yerel oynatıcıda dinlenebilir. Yeni model indirilmedi, eğitim yapılmadı; TinyStories/firmware hash bütünlüğü **korundu**. Wokwi devresinde değişiklik yok.

Realtek ses yakalama çalışıyor ve iki sayı güven filtresiyle kabul edildi; sistem henüz tüm testleri güvenilir biçimde geçmiyor. Bu beş örnek genel Türkçe tanıma doğruluğu ölçüsü değildir. İlk iki testten sonra kullanıcı “devam et” diyene kadar beklenmiş, kalanlar devam mesajı sonrasında yapılmıştır; bekleme süresi aktif geliştirme süresi değildir.

---

## 12 Aralık 2026 — Python ses yakalama / doğal örnekleme incelemesi

Windows izinleri ve fiziksel mikrofon kullanıcı tarafından başka uygulamalarda doğrulandı. Bu inceleme yalnızca Python yakalama/PCM yolundadır.

### Son kaydın yorumu

HyperX WASAPI cihaz 20 ile gerçek kayıt alındı: doğal 48000 Hz, float32, iki kanal, 6,3 saniye. İki kanal RMS değerleri −42,2656 dBFS ile pratik olarak aynı; bu kayıtta yanlış/boş kanal seçimi kanıtı yok. Vosk PCM16 RMS −42,2783 dBFS, değişim yaklaşık −0,013 dB; dönüşüm kaynaklı büyük zayıflama veya iki kez ölçeklendirme yok. Akış hatası ve clipping yok. Gerçek metin `yetmiş on beş sekiz`; parser ve güven filtresi sonucu reddetti. Tek gerçek test 0/1; diğer dört sayıya geçilmedi. Eski −78,5 dBFS kayıtla yeni −42,3 dBFS kayıt farklı konuşmalardır; seviye artışı tek başına sürücü değişikliğinin nedensel başarısı olarak sunulamaz. Kalan sorun ek sözcükler/ASR ayrımıdır; kaydın kullanıcı tarafından dinlenmesi gerekir.

Dinlenebilir gerçek dosyalar: [Doğal hız ham stereo WAV](../results/phase3/capture_native_wasapi/test_1_native_stereo.wav) ve [Vosk PCM16 WAV](../results/phase3/capture_native_wasapi/test_1.wav).
### Bulgular

Tüm PortAudio cihazları `results/phase3/capture_native/devices.json` içinde saklandı. HyperX girişleri: MME **1**, DirectSound **9**, WASAPI **20**, WDM-KS **32**; her biri iki giriş kanalı bildiriyor. MME/DirectSound varsayılan 44100 Hz, WASAPI 48000 Hz. Realtek girişleri ve API eşleştirmeleri de listede. Önceki kod MME 1 üzerinde sürücüye 16 kHz/tek kanal istiyordu; bu seçim doğal biçim ve diğer giriş kanalını ölçmeden varsayıyordu.

Eski kodda **iki kez normalizasyon saptanmadı**: RawInputStream int16 baytları doğrudan Vosk'a gidiyordu; /32768 yalnızca RMS ölçümündeydi. Önceki gerçek WAV'ın başlığı 16 kHz, mono, 16-bit PCM, 96000 frame (6 s); dosyadan yeniden ölçülen RMS −78,496 dBFS. Dolayısıyla düşük seviye sadece arayüzün yanlış RMS hesabı değildi; WAV örnekleri de düşüktü. Bu, tek başına sürücünün veya fiziksel mikrofonun kök neden olduğunu kanıtlamaz.

Bu oturumdaki ilk açılış girişimi **Windows WDM-KS / PaErrorCode −9999 / DeviceIoControl 0x490** ile kayıt başlamadan başarısız oldu (`results/phase3/capture_native/live_results.json`). Bu ses tanıma denemesi değil, sürücü açılış hatasıdır. Sonraki test penceresi açıkça yalnızca HyperX **Windows WASAPI** girişini sunar. Aynı isimli sürücü kopyalarını ayırt etmek için ana arayüz cihaz adlarına API adı eklendi.

### Yapılan düzeltme

`capture_native.py`: doğal frekansta float32, mevcut en çok iki giriş kanalı. Kanallar ayrı ölçülür; karşıt fazlı kanalların ortalamasında oluşabilecek iptali önlemek için daha yüksek RMS'li kanal seçilir. Seçim konuşmanın hedefinden bağımsızdır; daha yüksek RMS her koşulda daha iyi konuşma demek değildir, kanal ölçümleri bu nedenle saklanır.

Mono float sinyal 64-tap Hamming pencereli sinc alçak geçiren FIR/polyphase ile 16 kHz'e dönüştürülür. Kazanç/tepe normalizasyonu veya otomatik yükseltme yoktur. Son adımda yalnızca bir kez ×32768, yuvarlama ve int16 aralığına kırpma yapılır. Vosk'a **başlıksız signed PCM16 little-endian, 16000 Hz, tek kanal** verilir. Ham doğal-hız stereo WAV, dönüştürülmüş PCM WAV, kanal RMS/tepe, seçili kanal, akış hatası, süre ve nicemleme hatası saklanır.

Sayısal dönüşüm kontrolleri: 44,1/48 kHz'den 16 kHz'e 0,2 s girdide 3200 örnek; 1 kHz genliği yaklaşık %0,22 içinde korundu; 12 kHz bileşeni bastırıldı; nicemleme hatası en fazla yarım int16 LSB düzeyinde. Bunlar sentetik **DSP birim kontrolleridir**, gerçek konuşma başarısı değildir. Kayıtların PCM dosyaları test penceresindeki “Ham kaydı dinle” / “Vosk PCM kaydını dinle” düğmeleriyle kullanıcı tarafından dinlenebilir.

### Gerçek test sonucu

Tamamlanan gerçek WASAPI test sayısı: **1**. Başarılı hedef eşleşmesi: **0/1**. İlk on beş testi başarılı doğrulanmadı; diğer dört sayı testine geçilmedi.

|Beklenen|Gerçek metin|Çözümlenen|Kabul edilen|Kanal RMS dBFS|Seçili kanal|Süre sn|Sonuç|
|---:|---|---:|---:|---|---:|---:|---|
|15|yetmiş on beş sekiz|None|None|-42.3 / -42.3|2|6.3|FAIL|

Ham çıktı, hata ve ses biçimi bilgileri `results/phase3/capture_native_wasapi/live_results.json` dosyasındadır (yalnızca gerçekleşen kayıtlar). Beklenen sayı decoder'a verilmez; tüm testler aynı 0–255 dilbilgisini kullanır. İlk ses testi başarısızsa uygulama diğer dört kayıt düğmesini açmaz. İlk kayıt gerçekleşmediyse başarı oranı ölçülmüş değildir.

### Sonuç ve sınırlar

Doğrulanan teknik bulgu sürücü açılış hatası ve eski kayıttaki düşük PCM seviyesidir; eski mono kanalı/sürücü dönüşümünün düşük seviyeye **neden olduğu henüz kesin kanıtlanmış değildir**. Yeni yol bu belirsizlikleri ayrı ayrı ölçer. Nihai akustik neden gerçek kanal ölçümleri ve kullanıcının WAV'ı dinlemesiyle değerlendirilmelidir. Firmware ve model dosyaları hash kontrolünde **değişmedi**; TinyStories eğitimi veya model indirmesi yapılmadı. Wokwi devresi değiştirilmedi.

---

## 12 Aralık 2026 — Ses tanıma sorununa tek düzeltme turu

### Önceki kayıtların incelenmesi

Önceki beş denemenin **WAV/PCM verisi saklanmamıştı**; yalnızca `microphone_tests.json` ham Vosk çıktıları var. Bu nedenle önceki sesleri yeniden oynatma, yeni decoder ile yeniden tanıma, RMS/tepe/kırpılma veya gerçek kayıt süresini geriye dönük ölçme mümkün değil. Kod 16 kHz mono PCM16, 6 saniye istiyordu; HyperX aygıtının varsayılan frekansı 44,1 kHz idi. Bunların farklı olması tek başına örnekleme hatası kanıtı değildir; ses sürücüsü örnekleme dönüşümü yapabilir.

Eski ham metinler sırasıyla boş, boş, boş, `alo alo`, `beş`. Aynı parser ile yeniden değerlendirildiğinde yalnızca son metin 5 olarak çözülebilir; son testin hedefi 255 olduğundan eski beşli hedef eşleşmesi yine **0/5**. Eski alternatifli çıktılarda kelime güven alanı bulunmadığı için yeni güven filtresi geriye dönük güvenilir biçimde uygulanamaz. `confidence=340...` gibi alternatif skorları kelime olasılığı gibi kullanmadık.

### Kök neden ve yapılan düzeltme

Kanıtlanan yazılım hatası: alternatifli Vosk JSON'unda kelime `conf` alanı bulunmadığı hâlde eski filtre eksik alanı sıfır sayıyordu. Önceki düzeltmedeki iki decoder yaklaşımı korundu: birincil decoder gerçek kelime güvenlerini, ikincisi alternatifleri verir. İlk 0/5'in tamamı bu hatayla açıklanamaz; boş/hedef dışı konuşmalar ve otomatik zamanlanan pencereler ayrıca sorun oluşturmuştur. Eski ses seviyeleri bilinmediğinden “mikrofon kısıktı/bozuktu” kesin nedeni ileri sürülmez.

Bu turda bütün testler için **aynı 0–255 Türkçe ifade sözlüğü ve `[unk]`** kullanıldı. Hedef sayı yalnızca test penceresinde gösterilir ve sonradan kıyaslanır; `listen`/decoder'a hedef parametresi verilmez. Yeni model veya eğitim yok. Sınırlı sözlük sayı dışı konuşmayı yanlış sayıya zorlayabilir; `[unk]`, katı dilbilgisi, kelime güveni ve alternatif reddi bu riski azaltır, tamamen ortadan kaldırmaz.

Mevcut mikrofon seçim kutusu korundu; kayıt sırasında RMS dBFS seviye çubuğu eklendi. Yeni testler kullanıcı başlatmalı ayrı pencerede yürütülür; “DİNLENİYOR” durumu görünür. Her kayıt için cihaz adı, varsayılan/gerçek frekans, PCM formatı, frame sayısı, ölçülen süre, RMS, dBFS, tepe, kırpılma ve PortAudio hata durumu saklanır. Yeniden değerlendirme için gerçek WAV'lar yerelde saklanır.

### Yeni gerçek mikrofon sonuçları

Tamamlanan: **1/5**. Kabul edilen doğru hedef: **0/1** (%0.0). Beş test tamamlanmadı; eksik testler başarılı sayılmadı.

|Beklenen|Gerçek Vosk metni|Çözümlenen sayı|Filtrenin kabulü|RMS dBFS|Hz|Süre sn|Sonuç|
|---:|---|---:|---:|---:|---:|---:|---|
|5|(boş)|None|None|-78.5|16000.0|6.00|FAIL|

Tam ham çıktılar ve tanılama: `results/phase3/voice_fix/live_results.json`; WAV: `test_1.wav` ... `test_5.wav` (yalnızca tamamlananlar). Eski audit: `prior_audit.json`. Beklenen sonuç decoder sözlüğünü testten teste değiştirmez. Yapay ses veya metin fixture'ı gerçek mikrofon başarısı olarak raporlanmadı. Sessiz PCM ile yalnızca decoder'ın sayı uydurmadığı kontrol edildi; bu bir ses tanıma doğruluk testi değildir.

Yeni ölçümlerde 1 kayıt −50 dBFS altında kaldı. İlk yeni kayıtta RMS −78,5 dBFS, tepe 0,00235 tam ölçek, 16 kHz/6,00 saniye ve sıfır akış hatası ölçüldü. Bu, decoder'a ulaşan sesin çok düşük olduğunu gösterir; mute, uzak mikrofon veya konuşmanın pencere dışında kalması olasılıkları fiziksel olarak ayrı ayrı doğrulanmadı. Yazılımda bunu gizlemek için güven eşiği düşürülmedi veya beklenen cevap enjekte edilmedi.

### Sınırlar

Tek düzeltme turu uygulandı. Gerçek ses yanlışsa ham sonuç ve ret nedeni kayıtta bırakılır. Mikrofon testi sırasında başka kayıt uygulamalarını kapatmak ve seçilen mikrofonu kontrol etmek gerekir. Firmware/model teslimlerinin hash bütünlüğü: **değişmedi**. Pico firmware, TinyStories ve Wokwi devresi değiştirilmedi. Yeniden demo açılışında yeni seviye göstergesi yüklenir. Bu küçük örneklem genel Türkçe ASR doğruluğu kanıtı değildir.

---

# Phase 3 — Türkçe bilgisayar mikrofonu girişi

11 Aralık 2026. **Akademik teslim kararı: PARTIAL.** Çalışan Phase 2 firmware, model ağırlıkları ve devre korunmuştur. Yeni TinyStories eğitimi yapılmadı. Bu aşama yeni masaüstü giriş katmanıdır; Vosk Pico'da çalışmaz.

## Mimari ve teslim

Bilgisayar mikrofonu → yerel Vosk küçük Türkçe model → katı Türkçe sayı çözümleyicisi → kullanıcı onayı → yalnızca ASCII ondalık sayı + satır sonu → USB CDC → mevcut Pico 2 TinyStories → firmware binary yanıtı. Bilgisayarda binary dönüşümü yoktur. Bağlantı yokken GUI binary alanı boş kalır. Seri yanıt numarası ve bit biçimi kontrol edilir, yanlış biçim/timeout hata gösterir; matematiksel binary cevabı bilgisayarda hesaplanıp değiştirilmez.

`voice/demo.py` Tkinter arayüzü; `numbers_tr.py` çözümleyici; `audio_input.py` yerel ses tanıma; `requirements-lock.txt` kurulum kaydı. Masaüstünde BinaryLED AI kısayolu ve kökte Start-BinaryLED.cmd oluşturuldu. `docs/VOICE_DEMO.md` yazılı, mikrofon ve WAV komutlarını içerir.

## Vosk değerlendirmesi

Resmî `vosk-model-small-tr-0.3` indirildi (yaklaşık 35 MB ZIP; açılmış dosyalar 58,767,995 bayt). Vosk 0.3.45, sounddevice 0.5.3 ve pyserial 3.5 ayrı `.venv-voice` ortamındadır. Model yüklendi ve gerçek ses akışını işledi. Kurulum/indirme haricinde tanıma ağ isteği kullanmaz. Türkçe modelin yayımlanmış WER metriği olmadığından doğruluk yüzdesi varsayılmadı. Ses verisi diske kaydedilmedi; yalnızca tanınan metin/test sonuçları yerelde saklandı.

Güven filtresi her kelime için en az 0,80 Vosk güven puanı ve yakın alternatif sayılarda reddetme uygular. Bunlar kalibre edilmiş olasılıklar değildir; kullanıcı gönderme öncesi sayıyı doğrular. İlk sürümde `SetMaxAlternatives` ile dönen kelimelerde güven alanının bulunmaması hatalı düşük-güven reddine yol açtı. Düzeltme: aynı PCM üzerinde birincil decoder'dan kelime güvenleri, ikinci decoder'dan alternatifler alınır. Şema regresyon birim testi eklendi. Düzeltme sonrası beş hedefli gerçek ses başarı testi tamamlanmadı; ilk başarısız kayıtlar saklandı.

## Testler

Türkçe kanonik ifadeler **256/256**, rakamla giriş **256/256**, boşluk varyantları **256/256** geçti. 23 geçersiz ifade ve iki güven/belirsizlik durumu reddedildi. Bunlar **metin/birim testidir; konuşma tanıma doğruluğu değildir**. `on beş`→15, `kırk iki`→42 ve `iki yüz elli beş`→255 dahil tüm değerler test edildi.

Kullanıcı hazır olduğunu belirttikten sonra varsayılan HyperX mikrofonunda beş altı-saniyelik kayıt açıldı. Sonuçlar:

|Beklenen|Vosk ham metin|Sonuç|
|---:|---|---|
|0||Başarısız / reddedildi|
|15||Başarısız / reddedildi|
|42||Başarısız / reddedildi|
|128|alo alo|Başarısız / reddedildi|
|255|beş|Başarısız / reddedildi|

Bu 0/5 hedef eşleşmesi modelin genel Türkçe doğruluk ölçüsü değildir: ilk üç pencerede metin çıkmadı, son iki pencerede hedef dışı sözler alındı; kayıt zamanlaması/kullanıcı katılımı kontrollü bir veri seti oluşturmadı. Yine de gerçek mikrofon erişimi ve Vosk'un gerçek ses işlediği gözlendi. Yapay ses kullanılmadı; hiçbir metin testi mikrofon testi olarak sunulmadı. Ekran görüntüsünde görülen “beş” reddinin güven-şeması nedeni ayrıca düzeltildi.

## Bağlantılar

Fiziksel kart yok; COM port taraması boş döndü. USB Serial gönderme/alma katmanı hazır ancak gerçek kartta uçtan uca doğrulanmadı. Firmware dosyaları değiştirilmedi.

Ücretsiz Wokwi tarayıcı ortamı için masaüstü uygulamasına otomatik seri köprü kurulmadı. Açık Wokwi sekmesi bulunmadı; yerel COM portu da yok. Resmî RFC2217 özelliği VS Code ortamı içindir; bunun için lisans/kurulum veya mevcut wokwi.toml değişikliği yapılmadı. Hazır manuel demo: GUI sayıyı çözer, yalnızca ondalık değeri panoya kopyalar; kullanıcı mevcut Phase 2 Wokwi Serial Monitor'a yapıştırır. Binary/LED sonucu Wokwi'de gerçek firmware tarafından üretilir; masaüstüne sahte geri dönüş yapılmaz. Phase 3 sırasında yeni Wokwi uçtan uca ses testi yapılmadı.

## ADC hazırlığı

GP26/ADC0 boş pin olarak belirlendi. `docs/ADC_MICROPHONE.md` analog ön yükselteç, 0–3,3 V güvenli aralık, bias, filtre ve 16 kHz FIFO/DMA önerisini içerir. Fiziksel ADC yakalama ve Pico'da konuşma tanıma doğrulanmadı. Vosk'un boyutu Pico belleğini aşar; Vosk bilgisayarda kalır.

## Kalan sınırlılıklar

Kontrollü beş gerçek sayı kaydıyla düzeltilmiş güven filtresinin doğrulanması; gerçek USB kart bağlantısı; manuel Wokwi ses demosu; ADC donanım prototipi. Karar PARTIAL: tekrarlanabilir yazılı demo ve ses giriş altyapısı hazır, konuşma doğruluğu/cihaz uçtan uca başarı iddiası için yeterli kanıt yok.

Kaynaklar: [Vosk modelleri](https://alphacephei.com/vosk/models), [Wokwi seri erişimi](https://docs.wokwi.com/vscode/project-config), [Pico ADC API](https://www.raspberrypi.com/documentation/pico-sdk/hardware.html).



## Final teslim düzenlemesi - 12 Aralık 2026

Realtek/WASAPI varsayılanı ve güven filtresi korundu. Tanınan ondalık sayı gösterilir. Belirsiz çözümlenebilir aday onaylanmadı etiketi taşır; yeniden kayıt veya manuel düzeltme mümkündür. Düzeltme onayı tek başına seri gönderim yapmaz. Firmware aktarımı yalnız açık gönderme düğmesiyle yapılır. Yeni mikrofon deneyi veya model eğitimi yapılmadı. Önceki Realtek sonuçları ham 3/5, kabul edilen doğru 2/5 olarak korunur. Final paket masaüstünde BinaryLED-AI-TESLIM klasöründedir.
