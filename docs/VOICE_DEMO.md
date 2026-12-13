# Türkçe yazılı/sesli demo

Masaüstündeki **BinaryLED AI** kısayolu veya `C:\ProjeX\BinaryLED-AI\Start-BinaryLED.cmd` arayüzü açar. Uygulama yereldir; web paneli veya ücretli API yoktur.

1. Yazı alanına `on beş`, `kırk iki`, `iki yüz elli beş` veya `15` yazın; **Yazılı girişi çözümle** seçin.
2. Ses için uygun mikrofonu seçin, **Mikrofonla dinle (6 sn)** düğmesine basın. “DİNLENİYOR” görünce bir sayı söyleyin. Konuşma ve ondalık değeri kontrol edin.
3. Kart varsa COM portunu seçip **USB bağlan**, ardından **Sayıyı gönder** seçin. USB'ye yalnızca ör. `15\n` gönderilir. Mevcut Phase 2 firmware'i model çıktısını üretir.
4. Kart yoksa **Wokwi için ondalık sayıyı kopyala** seçin; çalışan Wokwi Serial Monitor'a yapıştırıp Enter basın. Binary sonuç Wokwi OLED/Serial Monitor'da kalır. Masaüstü uygulaması bu manuel yoldan binary geri almaz ve alanı doldurmaz.

Bağlantı kurulması gerçek firmware doğrulaması değildir; binary alanı yalnızca beklenen sayıya ait biçimce geçerli USB firmware yanıtı geldiğinde dolar. Timeout/hata durumunda sonuç gösterilmez. Geçerli biçimli fakat modelin yanlış ürettiği binary matematiksel olarak düzeltilmez.

PowerShell komutları:

```powershell
# Masaüstü demo
& C:\ProjeX\BinaryLED-AI\.venv-voice\Scripts\python.exe C:\ProjeX\BinaryLED-AI\voice\demo.py
# Yazılı çözümleme: yalnızca ondalık sayı basar
& C:\ProjeX\BinaryLED-AI\.venv-voice\Scripts\python.exe C:\ProjeX\BinaryLED-AI\voice\demo.py --text 'iki yüz elli beş'
# Altı saniye gerçek mikrofon; DİNLENİYOR/başlama mesajını bekleyin
& C:\ProjeX\BinaryLED-AI\.venv-voice\Scripts\python.exe C:\ProjeX\BinaryLED-AI\voice\demo.py --listen
# Var olan mono PCM16 WAV dosyası
& C:\ProjeX\BinaryLED-AI\.venv-voice\Scripts\python.exe C:\ProjeX\BinaryLED-AI\voice\demo.py --wav C:\kayitlar\sayi.wav
```

Model `voice/vosk-model-small-tr-0.3` altında yereldir; ilk indirme/kurulumdan sonra tanıma internet kullanmaz. Model bilgisayarda çalışır, Pico üzerinde değil. Ham ses varsayılan olarak diske yazılmaz. İlk model yüklemesi gecikebilir.

Belirsizlik filtresi: yalnızca kanonik Türkçe sayı grameri kabul edilir. Her kelimenin Vosk güven puanı en az 0,80 olmalı; yakın skorlu farklı sayı alternatifleri reddedilir. Vosk güveni kalibre edilmiş hata olasılığı değildir; yanlış kabul tamamen önlenemez. Kullanıcı gönderme öncesi tanınan sayıyı kontrol etmelidir. “bir iki”, “on veya yirmi”, negatif, kesirli ve aralık dışı ifadeler reddedilir.

Ücretsiz Wokwi web arayüzünden masaüstüne otomatik seri köprü bu aşamada kurulmadı. RFC2217 desteği belgelerde VS Code ortamı için tanımlıdır; mevcut çalışan yapılandırma değiştirilmedi, lisans veya uzantı satın alınmadı. [Wokwi seri yapılandırma kaynağı](https://docs.wokwi.com/vscode/project-config).
