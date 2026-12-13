# Simülasyonu başlatma

## Açık demo

Bu çalışmada açılan Wokwi sekmesinin Serial Monitor alanına `15` yazıp Enter'a basın. Ekran `SAYI: 15` ve `BIN: 00001111` gösterir. Sekme geçicidir; kalıcı proje bağlantısı kaydedilmemiştir.

## Yerel tek komut (kurulu/yetkili Wokwi VS Code erişimi varsa)

Bu proje klasörünü VS Code'da açıp komut paletinden **Wokwi: Start Simulator** çalıştırın. `wokwi.toml` hazır derlenmiş `delivery/phase2/BinaryLED-AI.uf2` ve ELF'yi kullanır. Yeniden derleme gerekmez. Bu yol için Wokwi eklentisi ve geçerli erişim gerekir; bu makinede doğrulanmadı. Ücretli lisans alınmadı.

## Ücretsiz tarayıcı yolu — doğrulanan yöntem

1. https://wokwi.com/projects/new/pi-pico-2 adresini açın.
2. `diagram.json` sekmesinin tüm içeriğini bu projedeki aynı adlı dosyayla değiştirin.
3. Kod editöründe F1 → **Upload Firmware and Start Simulation…** seçin.
4. `C:\ProjeX\BinaryLED-AI\delivery\phase2\BinaryLED-AI.uf2` dosyasını seçin.
5. Seri monitörde `READY TinyStories INT8 RP2350` ve `OLED_I2C=ACK` görünce sayı girin.

Devre sığmıyorsa simülasyonun görünüm menüsünden Fit (F) kullanın. Varsayılan web sketch'ini derlemeyin: teslim edilen firmware Pico SDK projesidir. Oturum yeniden açıldığında UF2'yi tekrar yüklemek gerekebilir. İnference gerçek ARM firmware içindedir; PC inference servisi başlatmayın.

Fiziksel karta yükleme: Pico 2'yi BOOTSEL basılı USB'ye bağlayın ve teslim UF2'sini açılan sürücüye kopyalayın. Bu çalışmada fiziksel kart yüklemesi yapılmadı.
