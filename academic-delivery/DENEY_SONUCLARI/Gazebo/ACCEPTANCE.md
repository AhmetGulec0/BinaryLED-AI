# BinaryLED AI Gazebo kabul kaydı

12 Aralık 2026. Gazebo Harmonic 8.16.0, Ubuntu-24.04 WSL. WSL üzerinde derlenen küçük başlatıcı projedeki mevcut C++ INT8 `inferBinary` işlevini ve değişmemiş model ağırlıklarını kullandı. Her giriş için modelin ürettiği karakterler LED ve OLED modellerine aktarıldı. Gazebo Transport üzerinden sekiz LED ve 77 OLED segmentinin konumu geri okundu.

| Ondalık | Model çıktısı | Gazebo LED geri okuması | OLED | Host inference |
|---:|---|---|---|---:|
| 0 | `00000000` | `00000000` | Onaylandı | 2.889 µs |
| 15 | `00001111` | `00001111` | Onaylandı | 3.287 µs |
| 170 | `10101010` | `10101010` | Onaylandı | 4.881 µs |
| 255 | `11111111` | `11111111` | Onaylandı | 2.750 µs |

[Ham kayıt](acceptance.jsonl) ve [255 sonucu için gerçek Gazebo ekran görüntüsü](workbench-255.jpg).

Başlatmak için proje kökündeki `Start-BinaryLED-Gazebo.cmd` dosyasına çift tıklayın. Masaüstü girişinde sayı yazılabilir veya mevcut Windows Realtek/WASAPI + Vosk işlemiyle tanınabilir. `Onayla ve Gazebo’ya gönder` düğmesiyle model çalışır. Gazebo modu, masaüstü giriş penceresi kapanınca sahip olduğu simülasyonu durdurur.

Bu işlevsel host demosunun Pico 2, LED'ler, 330 Ω dirençler ve OLED'i görsel modellerdir. RP2350 veya elektrik devresi emülasyonu ve ADC ölçümü kapsam dışındadır. Bu kabul turunda yeni mikrofon ölçümü yapılmadı. Wokwi ve firmware dosyaları mevcut halleriyle kullanılmaya devam eder.

Tek tıklamalı başlatıcıyla hem Windows giriş penceresinin hem Gazebo'nun açılması, giriş penceresi kapatıldığında da iki pencerenin kapanması doğrulandı. Bu kontrolde yeni sayı gönderilmedi.
