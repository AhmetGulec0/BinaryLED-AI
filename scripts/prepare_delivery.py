"""Reproduce the final documents from recorded evidence; never runs model training."""
from pathlib import Path
import json,shutil,zipfile,hashlib,html
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph,Table,TableStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import pypdfium2 as pdfium
from PIL import Image,ImageOps,ImageDraw
ROOT=Path(__file__).resolve().parents[1]
OUT=Path(r'C:\Users\Asus\OneDrive\Masaüstü\BinaryLED-AI-TESLIM')
TMP=ROOT/'tmp/final';TMP.mkdir(parents=True,exist_ok=True);OUT.mkdir(exist_ok=True)
for name in ['DIYAGRAMLAR','DENEY_SONUCLARI']:(OUT/name).mkdir(exist_ok=True)
pdfmetrics.registerFont(TTFont('Arial',r'C:\Windows\Fonts\arial.ttf'))
pdfmetrics.registerFont(TTFont('ArialB',r'C:\Windows\Fonts\arialbd.ttf'))
NAVY=colors.HexColor('#16354a');TEAL=colors.HexColor('#087e8b')
body=ParagraphStyle('body',fontName='Arial',fontSize=11,leading=17,textColor=NAVY,spaceAfter=12)
small=ParagraphStyle('small',parent=body,fontSize=9,leading=13)
def para(c,text,y,size=11):
    s=body if size==11 else small;p=Paragraph(text,s);w,h=p.wrap(491,700);p.drawOn(c,52,y-h);return y-h-13
def head(c,title,page):
    c.setFillColor(NAVY);c.rect(0,780,595,62,fill=1,stroke=0);c.setFillColor(colors.white);c.setFont('ArialB',17);c.drawString(52,804,title)
    c.setFillColor(NAVY);c.setFont('Arial',8);c.drawString(52,28,'BinaryLED-AI | Ahmet Güleç | Ankara Üniversitesi | 12 Aralık 2026');c.drawRightString(543,28,str(page));return 752
def table(c,rows,y,widths=None):
    data=[[Paragraph(str(v),small) for v in row] for row in rows]
    t=Table(data,colWidths=widths or [245,246]);t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#dcecf0')),('VALIGN',(0,0),(-1,-1),'TOP'),('GRID',(0,0),(-1,-1),.4,colors.HexColor('#bccdd4')),('LEFTPADDING',(0,0),(-1,-1),8),('RIGHTPADDING',(0,0),(-1,-1),8),('TOPPADDING',(0,0),(-1,-1),7),('BOTTOMPADDING',(0,0),(-1,-1),7)]));w,h=t.wrap(491,700);t.drawOn(c,52,y-h);return y-h-18
def picture(c,path,y,w=491,h=255):
    c.drawImage(str(path),52,y-h,width=w,height=h,preserveAspectRatio=True,anchor='c');return y-h-15
def render(pdf,dest,scale=1):
    d=pdfium.PdfDocument(str(pdf));paths=[]
    for i in range(len(d)):
        p=dest/f'{pdf.stem}-{i+1}.png';d[i].render(scale=scale).to_pil().save(p);paths.append(p)
    return paths
def diagram(name,title,labels,edges,kind='boxes'):
    p=OUT/'DIYAGRAMLAR'/f'{name}.pdf';c=canvas.Canvas(str(p),pagesize=(1000,600));c.setFillColor(NAVY);c.setFont('ArialB',24);c.drawString(35,555,title)
    positions=[]
    for i,label in enumerate(labels):
        x=40+(i%3)*325;y=410-(i//3)*185;positions.append((x,y));c.setStrokeColor(TEAL);c.setFillColor(colors.HexColor('#edf6f7'))
        if kind=='use':c.ellipse(x,y,x+270,y+95,fill=1)
        else:c.roundRect(x,y,270,95,10,fill=1)
        c.setFillColor(NAVY)
        for j,line in enumerate(label.split('\n')):c.setFont('Arial',15);c.drawString(x+16,y+67-j*23,line)
    for a,b in edges:
        x,y=positions[a];u,v=positions[b];c.setStrokeColor(NAVY);c.setLineWidth(2)
        if y==v:
            c.line(x+270,y+47,u,y+47);c.line(u,y+47,u-9,y+52);c.line(u,y+47,u-9,y+42)
        else:
            c.line(x+135,y,u+135,v+95);c.line(u+135,v+95,u+130,v+104);c.line(u+135,v+95,u+140,v+104)
    c.setFont('Arial',10);c.drawString(35,30,'Uygulama bileşenleri ve işlevleri. Donanım doğrulaması Wokwi simülasyonuyla sınırlıdır.');c.save();render(p,OUT/'DIYAGRAMLAR',1.5)
    # Editable text source accompanies the diagram.
    (OUT/'DIYAGRAMLAR'/f'{name}.mmd').write_text('flowchart LR\n'+'\n'.join(f' N{i}["{s.replace(chr(10),"<br/>")}"]' for i,s in enumerate(labels))+'\n'+'\n'.join(f' N{a} --> N{b}' for a,b in edges),encoding='utf-8')
diagram('SISTEM_MIMARISI','Sistem mimarisi',['Bilgisayar\nRealtek / yazılı giriş','Vosk ve Türkçe çözümleyici\nOndalık aday + kullanıcı onayı','Aktarım\nUSB / Wokwi manuel','Pico 2 firmware\nTinyStories INT8','Çıktı doğrulama\n8 adet 0 veya 1','8 LED ve OLED\nGeçersiz çıktıda LED kapalı'],[(0,1),(1,2),(3,4),(4,5),(2,3)])
diagram('USE_CASE','Use Case: kullanıcı ve sistem',['Kullanıcı\nSayı yazar veya söyler','Tanımayı inceler\nGerekirse düzeltir','Onaylayıp aktarır\nUSB / manuel Wokwi','Belirsiz sonuç\nYeniden kayıt ister','Gerçek firmware sonucunu\nLED ve OLED üzerinde izler'],[(0,1),(1,2),(0,3),(2,4)],'use')
diagram('CLASS','Class: modüllerin kavramsal görünümü',['DemoController\nstate / candidate / send','AudioInput\nlisten_native / decode_pcm','NumberParser\nparse_number / select','SerialTransport\nconnect / write / reader','TinyRuntime\nINT8 ağırlıklar / generate','OutputDriver\nLED / SSD1306'],[(0,1),(1,2),(0,3),(3,4),(4,5)])
(OUT/'DIYAGRAMLAR'/'CLASS_NOTU.md').write_text('Bu sınıf görünümü kavramsal sorumluluk modelidir. Mevcut Python uygulaması çoğunlukla modül ve fonksiyonlardan oluşur; bu isimlerle altı gerçek Python sınıfı bulunduğu iddia edilmez.\n',encoding='utf-8')
diagram('AKIS','Akış: doğrulama ve insan onayı',['Giriş al\nMetin veya mikrofon','0–255 ve güven denetimi\nBelirsizse yeniden kaydet','Adayı göster / düzelt\nKullanıcı onayı bekle','Yalnızca ondalık sayı gönder\nFirmware modeli çalıştırır','8 bit biçimini doğrula\nHata: LED kapat / bildir','Geçerli sonucu göster\nLED ve OLED'],[(0,1),(1,2),(2,3),(3,4),(4,5)])
# Actual UML sequence source plus readable rendered sequence.
seq='sequenceDiagram\n participant K as Kullanıcı\n participant A as Bilgisayar uygulaması\n participant F as Pico 2 firmware\n participant L as LED ve OLED\n K->>A: Ses veya yazılı sayı\n A-->>K: Tanınan metin ve ondalık aday\n K->>A: Düzelt / onayla\n A->>F: Yalnızca ondalık sayı + LF\n F->>F: TinyStories autoregressive inference\n alt Geçerli 8 bit\n F->>L: Model çıktısını uygula\n F-->>A: Gerçek seri yanıt\n else Geçersiz giriş / çıktı\n F->>L: LED kapat\n F-->>A: Hata\n end\n'
diagram('SEQUENCE','Sequence: kullanıcı onayından gerçek çıktıya',['1 Kullanıcı\nSayı söyler / yazar','2 Bilgisayar\nAdayı gösterir','3 Kullanıcı\nDüzeltir / onaylar','4 USB / Wokwi\nOndalık sayıyı aktarır','5 Pico 2 TinyStories\nSekiz bit üretir','6 LED / OLED\nSonucu gösterir'],[(0,1),(1,2),(2,3),(3,4),(4,5)])
(OUT/'DIYAGRAMLAR'/'SEQUENCE.mmd').write_text(seq,encoding='utf-8')
# Draw the precise electrical netlist, not a simulated test result.
p=TMP/'DEVRE_SEMASI.pdf';c=canvas.Canvas(str(p),pagesize=(1200,650));c.setFont('ArialB',26);c.drawString(35,605,'BinaryLED-AI: diagram.json ile aynı elektrik bağlantıları')
for i,weight in enumerate([128,64,32,16,8,4,2,1]):
    x=80+i*140;c.setFillColor(NAVY);c.setFont('ArialB',18);c.drawCentredString(x,552,str(weight));c.setFont('Arial',14);c.drawCentredString(x,510,f'GP{i+2}');c.setStrokeColor(TEAL);c.line(x,500,x,460);c.rect(x-22,410,44,50);c.drawCentredString(x,430,'330');c.line(x,410,x,365);c.setFillColor(colors.yellow);c.circle(x,348,17,fill=1);c.setFillColor(NAVY);c.drawString(x+23,351,'A');c.drawString(x+23,332,'C');c.line(x,331,x,295)
c.line(80,295,1060,295);c.setFont('ArialB',16);c.drawString(35,265,'Ortak GND: LED katotları + OLED GND + Pico GND')
c.setFont('Arial',18)
for j,t in enumerate(['Raspberry Pi Pico 2 (RP2350)     |     SSD1306 OLED, I2C adresi 0x3C','OLED: VCC = 3V3     GND = GND     SDA = GP20     SCL = GP21','LED sırası soldan sağa: 128, 64, 32, 16, 8, 4, 2, 1','USB CDC: bilgisayar / Serial Monitor, 115200 baud','GP26 / ADC0 boş: analog mikrofon için yalnızca hazırlık, uygulanmadı']):c.drawString(35,220-j*33,t)
c.save();png=render(p,TMP,1.5)[0];shutil.copy2(png,OUT/'DEVRE_SEMASI.png')
results=OUT/'DENEY_SONUCLARI'
for folder in ['phase2','phase3/realtek']:
    src=ROOT/'results'/folder;shutil.copytree(src,results/Path(folder).name,dirs_exist_ok=True)
for name in ['metrics.json','native_metrics.json']:
    if (ROOT/'results'/name).exists():shutil.copy2(ROOT/'results'/name,results/name)
for name in ['BinaryLED-AI.uf2','BinaryLED-AI.elf'] :shutil.copy2(ROOT/'delivery/phase2'/name,OUT/name)
shutil.copy2(ROOT/'diagram.json',OUT/'diagram.json');shutil.copy2(ROOT/'delivery/phase2/wokwi.toml',OUT/'wokwi.toml')
metrics=[['Ölçüm','Gerçek sonuç ve kapsam'],['Model / INT8 paketi','260.032 parametre / 276.192 bayt'],['Flash / SRAM','312.620 / 58.064 bayt (SRAM rezervler dahil)'],['Bilgisayar dağıtım modeli','256/256; tüm değerler eğitimde görüldü'],['Görülmemiş sayılar','Tam doğruluk %7,04; bit doğruluğu %70,42'],['Wokwi firmware','10/10; ortalama 436,159 ms'],['Türkçe yazılı çözümleme','256/256'],['Realtek ses','Ham 3/5; kabul edilen doğru 2/5'],['Fiziksel kart','Test yapılmadı']]
audio=[['Beklenen','Ham ifade','Çözüm / kabul'],['15','on beş','15 / 15, doğru'],['5','beş','5 / 5, doğru'],['42','beş üç iki','geçersiz / reddedildi'],['128','yüz yirmi sekiz','128 / belirsizlik nedeniyle red'],['255','yüz elli beş','155 / belirsizlik nedeniyle red']]
c=canvas.Canvas(str(OUT/'PROJE_RAPORU.pdf'),pagesize=(595,842));c.setTitle('BinaryLED-AI Proje Raporu');c.setAuthor('Ahmet Güleç')
y=head(c,'1. Proje özeti ve araştırma sorusu',1)
y=para(c,'<b>BinaryLED-AI: TinyStories ile gömülü binary gösterimi</b>',y)
y=para(c,'Ahmet Güleç<br/>Ankara Üniversitesi<br/>Yapay Zekâ ve Veri Mühendisliği',y)
y=para(c,'Bu proje, 0–255 aralığındaki bir ondalık sayıyı küçük bir dil modeliyle sekiz bitlik metne dönüştürür. Raspberry Pi Pico 2 hedefli firmware, gerçek INT8 TinyStories modelini çalıştırır ve üretilen karakterleri sekiz LED ile SSD1306 OLED ekrana uygular. Türkçe ses tanıma bilgisayarda çevrimdışı Vosk ile yapılır.',y)
y=para(c,'Araştırma sorusu, dil modeli kullanımının zorunlu olduğu bir öğretim senaryosunda küçük bir transformer modelinin mikrodenetleyici bellek sınırlarına sığıp sığmadığı ve sayı dönüşümünü ne ölçüde öğrendiğidir. Klasik sayı dönüşümü pratikte daha yalındır. Buradaki akademik katkı, model eğitimi, nicemleme, gömülü çalıştırma ve deneysel sınırların birlikte incelenmesidir.',y)
y=table(c,metrics,y)
y=para(c,'Teslim durumu: Wokwi üzerinde doğrulanmış gömülü prototip. Fiziksel Pico 2 doğrulaması ve güvenilir sesli giriş henüz tamamlanmış değildir.',y);c.showPage()
y=head(c,'2. Mimari ve veri akışı',2)
y=picture(c,OUT/'DIYAGRAMLAR/SISTEM_MIMARISI-1.png',y,h=295)
y=para(c,'Bilgisayar uygulaması yazılı sayıyı veya Realtek mikrofonundan alınan Türkçe konuşmayı çözümler. Tanınan metin ve ondalık aday kullanıcıya gösterilir. Kullanıcı gerekli düzeltmeyi yapar ve gönderme düğmesiyle açıkça onaylar. Bu katman binary hesaplamaz.',y)
y=para(c,'USB Serial üzerinden yalnızca ondalık sayı ve satır sonu gönderilir. Wokwi için aktarım manueldir: ondalık sayı kopyalanır, Serial Monitor içine yapıştırılır ve Enter tuşuna basılır. Otomatik bir Wokwi köprüsü doğrulanmamıştır.',y)
y=para(c,'Firmware sayı aralığını denetler, kompakt metin istemini hazırlar ve TinyStories modelinden gerçek autoregressive çıktı üretir. Sekiz karakterin tamamı 0 veya 1 olmalıdır. Geçersiz giriş veya model çıktısında LED’ler kapanır ve hata bildirilir. Klasik binary algoritması model çıktısını sessizce değiştirmez.',y)
y=para(c,'Bilgisayar ile mikrodenetleyici sınırı açıktır: Vosk bilgisayarda çalışır. TinyStories inference, ARM firmware içinde çalışır. Simülasyonun web bağlantısı, modelin harici LLM API kullandığı anlamına gelmez.',y);c.showPage()
y=head(c,'3. Veri, eğitim ve genelleme',3)
y=para(c,'Başlangıç, orijinal TinyStories 260K checkpoint’idir. Drone navigasyonu için eğitilmiş V5 ağırlıkları bu deneyin başlangıcı değildir. Model 260.032 parametre içerir. Tokenizer sözlüğü 512 öğedir ve model yapılandırmasıyla uyumluluğu eğitim scriptinde denetlenir.',y)
y=para(c,'Metin protokolü örneği D15= istemi ve 00001111 hedefidir. Veri, D015= ve D 15 = gibi giriş biçimlerini de içerir. Klasik dönüşüm yalnızca eğitim hedeflerinin üretilmesi ve bağımsız değerlendirme için kullanılır.',y)
y=table(c,[['Küme','Sayı / metin örneği'],['Eğitim','192 farklı sayı / 462 örnek'],['Doğrulama','32 farklı sayı / 79 örnek'],['Test','32 farklı sayı / 71 örnek'],['Ayrı dağıtım deneyi','256 farklı sayı / 612 örnek']],y)
y=para(c,'Sayı bazlı bölme, aynı sayının farklı yazımlarının eğitim ve test arasında sızmasını önler. data/manifest.json sayı ve istem kesişimlerinin sıfır olduğunu kaydeder. Eğitim ve değerlendirme sonuçları results/metrics.json içinde saklanır.',y)
y=table(c,[['Görülmemiş test, 71 istem','Önce / sonra'],['Sekiz bit tam doğruluk','%0 / %7,04'],['Bit bazlı doğruluk','%0 / %70,42'],['Geçersiz çıktı oranı','%100 / %0']],y)
y=para(c,'Dağıtım modeli ayrıca tüm 256 sayıyı görerek eğitilmiştir. Bilgisayardaki 256/256 başarısı bu sınırlı alanın kapsanmasını gösterir; görülmemiş sayılara genelleme kanıtı değildir. %7,04 değeri 32 görülmemiş sayının 71 farklı istemi üzerinden hesaplanır.',y);c.showPage()
y=head(c,'4. Gömülü sistem ve elektrik devresi',4)
y=picture(c,OUT/'DEVRE_SEMASI.png',y,h=290)
y=para(c,'Pico SDK yapılandırması PICO_BOARD=pico2 ile RP2350 ARM Cortex-M33 hedefidir. Dağıtımda mevcut UF2 ve ELF aynen korunmuştur. Model ağırlıkları flash içindeki salt okunur bölgede tutulur; topluca SRAM’e kopyalanmaz. INT8 ağırlıklar, ölçekler ve kayan noktalı aktivasyonlarla transformer hesaplanır. Context sınırı 32 tokendir.',y)
y=table(c,[['Bellek ölçümü','Bayt'],['INT8 model paketi','276.192'],['Gerçek flash kullanımı','312.620 / 4.194.304'],['Statik SRAM','53.968'],['Heap + stack rezervi','2.048 + 2.048'],['Toplam SRAM bütçesi','58.064 / 532.480'],['Çekirdek çalışma alanı (toplama dahil)','46.048']],y)
y=para(c,'Bu rakamlar linker ölçümleri ve rezervlerdir. Fiziksel cihazda çalışma zamanı tepe stack/heap kullanımı ölçülmemiştir. UF2 dosyasının bayt uzunluğu flash tüketimine eşit değildir.',y,9);c.showPage()
y=head(c,'5. Gömülü firmware kabul deneyleri',5)
y=table(c,[['Girdi','Gerçek model çıktısı','Inference (ms)']]+[[str(n),b,t] for n,b,t in [(0,'00000000','403,695'),(1,'00000001','403,696'),(5,'00000101','403,696'),(10,'00001010','433,178'),(15,'00001111','433,176'),(42,'00101010','433,183'),(127,'01111111','462,744'),(128,'10000000','462,737'),(170,'10101010','462,746'),(255,'11111111','462,741')]],y,[85,220,186])
y=para(c,'Wokwi üzerinde gerçek ARM firmware 10/10 kabul girdisini doğru üretmiştir. Ortalama 436,159 ms, firmware’in simülasyon içinde ölçtüğü süredir. Bilgisayardaki yaklaşık 2,44 ms C++ sonucu farklı çalışma ortamına aittir ve Pico 2 performansı olarak kullanılamaz.',y)
y=para(c,'-1, 256, boş satır ve geçersiz metin deneylerinde hata yolu kaydedilmiştir. LED sırası 128’den 1’e gider. OLED sayı ve binary satırlarını gösterir. Tam 256 değerlik gömülü tarama yapılmamıştır; fiziksel kart testi de yoktur.',y)
y=picture(c,ROOT/'results/phase2/wokwi_170.png',y,h=180)
y=para(c,'Şekil: önceki gerçek Wokwi 170 deneyinin ekran görüntüsü. Kanıt dosyaları ve seri kayıtlar DENEY_SONUCLARI/phase2 içindedir.',y,9);c.showPage()
y=head(c,'6. Türkçe sesli giriş ve kullanıcı onayı',6)
y=para(c,'Varsayılan giriş Microphone Array / Mikrofon Dizisi (Realtek Audio), Windows WASAPI arayüzüdür. Mevcut deneyler doğal 48 kHz, iki kanallı float32 kayıtla yapılmıştır. Kanal RMS ölçümleri uygun mono kanalın seçilmesini sağlar. Sinyal filtrelenerek 16 kHz mono PCM16 biçimine dönüştürülür. Ölçeklendirme bir kez uygulanır ve tepe sınırı kırpılmayı önler.',y)
y=para(c,'Vosk’un küçük Türkçe modeli bilgisayarda çevrimdışı çalışır. Sözlük, bütün 0–255 sayı ifadelerini kapsar; testte beklenen sayı tanıyıcıya verilmez. Güven değerlendirmesi kelime skorlarını ve birbirine yakın alternatif sayı adaylarını dikkate alır. Son teslim düzenlemesi güven eşiklerini değiştirmemiştir.',y)
y=table(c,audio,y,[65,205,221])
y=para(c,'Beş gerçek Realtek kaydında ham hedef eşleşmesi 3/5 (%60), kabul edilen doğru sonuç 2/5 (%40) olmuştur. 128 doğru ham metin üretse de alternatifler nedeniyle reddedilmiştir. 255 için ham metin 155’e karşılık gelmiştir. Bu hatalar gizlenmemiştir. Kayıtlar sentetik ses değildir; ham WAV, işlenmiş PCM ve Vosk çıktıları teslim paketindedir.',y)
y=para(c,'Arayüz tanınan metni ve ondalık sayıyı gösterir. Belirsiz ama çözümlenebilir aday “onaylanmadı” olarak görünür. Kullanıcı yeniden kayıt yapabilir veya manuel düzeltmeyi onaylayabilir. Firmware’e aktarım ayrı bir açık onay gerektirir. Bağlantı yokken binary/LED sonucu üretilmez.',y)
y=para(c,'Son teslim sırasında yeni mikrofon deneyi yapılmamıştır. Yazılı Türkçe sayı çözümleyicisinin önceki kapsamlı testi 256/256’dır. USB fiziksel kart bağlantısı hazırlanmış, fiziksel kartla doğrulanmamıştır.',y);c.showPage()
y=head(c,'7. Sınırlar, tekrar üretim ve sonuç',7)
y=para(c,'Proje, küçük bir dil modelinin Pico 2 bellek bütçesi içinde gerçek ARM firmware ile çalıştırılabildiğini Wokwi ortamında göstermektedir. Buna karşılık öğrenilmiş dönüşümün görülmemiş sayılardaki tam doğruluğu düşüktür. Sonuçlar, dar dağıtım başarısı ile genelleme arasındaki farkı görünür kılar.',y)
y=para(c,'Teslimin sınırları: fiziksel Pico 2 ve analog mikrofon testi yapılmadı; Vosk mikrodenetleyicide çalışmıyor; Wokwi sayı aktarımı manuel; ses doğruluğu beş kayıtla sınırlı ve yetersiz; fiziksel inference süresi ölçülmedi; çalışma zamanı tepe bellek tüketimi bilinmiyor. Bu nedenle teslim, sınırları belgelenmiş akademik prototip olarak değerlendirilmelidir.',y)
y=para(c,'Kaynak arşivi firmware, INT8 paket, checkpoint, tokenizer, veri kümeleri, eğitim/export scriptleri ve ses uygulamasını içerir. Sanal ortam, SDK derleme önbelleği ve geçici dosyalar dahil edilmez. Mevcut Vosk modeli arşivde bulunur. Yeniden eğitim final teslim için gerekli değildir.',y)
y=para(c,'Kanıt kaynakları<br/>1. results/metrics.json: önce/sonra ve görülmemiş test ölçümleri.<br/>2. results/native_metrics.json: bilgisayar C++ INT8 değerlendirmesi.<br/>3. delivery/phase2/size.txt, symbols.txt ve linker map: bellek ölçümleri.<br/>4. results/phase2: Wokwi seri günlükleri ve gerçek ekran görüntüleri.<br/>5. results/phase3/realtek/live_results.json: beş gerçek ses deneyi.<br/>6. data/manifest.json: sayı bazlı veri ayrımı.<br/>7. docs/PHASE1_REPORT.md, PHASE2_REPORT.md, PHASE3_REPORT.md: deney geçmişi.',y)
y=para(c,'Model ve araç izleri<br/>TinyStories referansı: https://huggingface.co/models?search=stories260K<br/>Orijinal model ve lisans bilgileri: models/original ve vendor/llama2c.<br/>Vosk model bilgisi: voice/vosk-model-small-tr-0.3.<br/>Bu rapor yeni bağımsız benchmark veya yeni donanım testi iddia etmez.',y,9)
y=para(c,'Son düzenleme: kullanıcı onayı ve manuel düzeltme eklendi. TinyStories ağırlıkları, çalışan firmware ve Wokwi devresi değiştirilmedi. Önceki sonuçlar tekrar çalıştırılmadan kaydedilmiş kanıtlardan aktarıldı.',y);c.save()
# Usage guide, two pages.
c=canvas.Canvas(str(OUT/'KULLANIM_KILAVUZU.pdf'),pagesize=(595,842));c.setTitle('BinaryLED-AI Kullanım Kılavuzu');y=head(c,'Kullanım: yazılı ve sesli giriş',1)
for t in ['<b>Mevcut bilgisayarda başlatma</b><br/>C:\\ProjeX\\BinaryLED-AI\\Start-BinaryLED.cmd dosyasını çift tıklayın. Masaüstündeki BinaryLED AI kısayolu da aynı uygulamayı açar.','<b>Yazılı giriş</b><br/>Üst alana 15 veya “on beş” yazın. “Yazılı girişi çözümle” düğmesine basın. Tanınan ondalık sayıyı kontrol edin.','<b>Sesli giriş</b><br/>Varsayılan Realtek WASAPI cihazını koruyun. “Kaydet / yeniden dene (6 sn)” düğmesine basın. DİNLENİYOR mesajından sonra tek sayı söyleyin. Tanınan metin ve sayıyı okuyun.','<b>Yanlış veya belirsiz sonuç</b><br/>Yeniden kayıt yapın ya da manuel düzeltme alanına doğru sayıyı yazıp “Düzeltmeyi onayla” düğmesine basın. Bu işlem tek başına firmware’e göndermez. Güven filtresi reddettiğinde aday otomatik kabul edilmez.','<b>Fiziksel kart için hazırlanmış USB yolu</b><br/>Doğru COM portunu seçip “USB bağlan” düğmesine basın. Son sayıyı kontrol edip “Onayla ve firmware’e gönder” düğmesine basın. Fiziksel kart bağlantısı henüz deneyle doğrulanmamıştır.','<b>Sonuç</b><br/>Binary alanı yalnızca gerçek ve eşleşen firmware seri yanıtıyla dolar. Bağlantı yoksa boş kalması beklenen davranıştır. Vosk çevrimdışı çalışır. Mikrofon izni kapalıysa Windows ayarlarından açın.']:y=para(c,t,y)
c.showPage();y=head(c,'Kullanım: Wokwi ve dosyalar',2)
for t in ['<b>Ücretsiz Wokwi web yöntemi</b><br/>https://wokwi.com/projects/new/pi-pico-2 adresini açın. Teslim klasöründeki diagram.json içeriğini projenin diagram.json sekmesine yapıştırın. Devreyi değiştirmeyin.','F1 komut menüsünden “Upload Firmware and Start Simulation” seçeneğini çalıştırın. Teslim klasöründeki BinaryLED-AI.uf2 dosyasını yükleyin. Wokwi web arayüzü internet gerektirir. Firmware inference harici API kullanmaz.','<b>Manuel sayı aktarımı</b><br/>Masaüstü uygulamasında sayıyı doğrulayın. “Wokwi için ondalık sayıyı kopyala” düğmesine basın. Serial Monitor içine yapıştırıp Enter basın. Otomatik ses-Wokwi bağlantısı yoktur.','15 girdisinin beklenen sonucu 00001111’dir. Bu örnekte sağdaki dört LED yanar. OLED SAYI: 15 ve BIN: 00001111 gösterir. Bu açıklama yeni test sonucu değildir; önceki kabul kaydındaki örnektir.','<b>Komut satırı</b><br/>Proje klasöründe:<br/>.venv-voice\\Scripts\\python.exe voice\\demo.py<br/>Yazılı çözümleme: aynı komuta --text "on beş" ekleyin.<br/>Ses tanıma: --listen ekleyin. Komut satırı tanıma çıktısı otomatik olarak firmware’e gönderilmez.','<b>Başka bilgisayara taşıma</b><br/>SOURCE.zip arşivini açın. Python, voice/requirements.txt bağımlılıkları ve yerel Vosk modeli gerekir. Sanal ortam taşınabilir değildir ve arşive dahil edilmemiştir. ARM yeniden derlemesi için Pico SDK ve ARM araç zinciri gerekir; hazır UF2 yeniden derleme istemez.','<b>Kanıt ve sınırlar</b><br/>DENEY_SONUCLARI içinde önceki gerçek kayıtlar vardır. Fiziksel kartın BOOTSEL modunda UF2 aktarımı bir hazırlık talimatıdır; fiziksel testin yapıldığı anlamına gelmez.']:y=para(c,t,y)
c.save()
hardware='''# Donanım listesi ve GPIO

| Parça | Adet | Bağlantı |
|---|---:|---|
| Raspberry Pi Pico 2 (RP2350) | 1 | USB veri kablosu ile güç ve CDC |
| Sarı LED | 8 | Anotlar ayrı dirençlerden, katotlar ortak GND |
| 330 ohm direnç | 8 | Her LED için ayrı seri direnç |
| SSD1306 OLED 128x64 I2C | 1 | 3V3, GND, GP20 SDA, GP21 SCL; 0x3C |
| Breadboard ve jumper | 1 takım | Ortak GND |
| USB veri kablosu | 1 | Yalnız şarj kablosu kullanmayın |

| LED ağırlığı (soldan sağa) | GPIO | Fiziksel pin |
|---:|---|---:|
|128|GP2|4|
|64|GP3|5|
|32|GP4|6|
|16|GP5|7|
|8|GP6|9|
|4|GP7|10|
|2|GP8|11|
|1|GP9|12|

OLED GP20 pin 26, GP21 pin 27, 3V3 pin 36, GND pin 38.
ADC hazırlığı: GP26/ADC0 pin 31 boş. Yalnız 3,3 V uyumlu analog mikrofon modülü kullanın. ADC sinyali 0–3,3 V aralığında, orta seviyeye bias verilmiş olmalı; negatif veya 5 V sinyal uygulamayın. Ortak analog GND kullanın. Zamanlayıcı/DMA ile 16 kHz örnekleme ileride değerlendirilebilir. Bu bağlantı mevcut devrede kurulmamış ve ADC kaydı doğrulanmamıştır. Vosk bilgisayarda kalır.

Fiziksel Pico 2 testi yapılmadı. Fiyat/tedarik araştırması bu teslim kapsamına dahil değildir.
'''
(OUT/'DONANIM_LISTESI.md').write_text(hardware,encoding='utf-8')
qa=[('Neden LLM?','Öğretim gereksinimi ve gömülü transformer fizibilitesini incelemek için. Klasik dönüşüm daha ucuzdur.'),('Hangi model?','Orijinal TinyStories 260K tabanlı, 260.032 parametreli ayrı fine-tuning modeli.'),('Drone V5 kullanıldı mı?','Hayır. Orijinal checkpoint taban alındı ve MazeDroneAI değiştirilmedi.'),('Model nerede çalışıyor?','TinyStories ARM firmware içinde; doğrulanan ortam Wokwi RP2350 simülasyonu.'),('Ses tanıma nerede?','Bilgisayarda çevrimdışı Vosk ile.'),('256/256 neyi kanıtlar?','Tüm değerleri eğitimde görmüş dağıtım modelinin bilgisayardaki alan kapsamasını.'),('Genelleme başarısı nedir?','Görülmemiş 32 sayının 71 isteminde tam doğruluk %7,04, bit doğruluğu %70,42.'),('Veri sızıntısı nasıl önlendi?','Kümeler sayı bazında ayrıldı; bir sayının yazım biçimleri aynı kümede tutuldu.'),('INT8 neden gerekli?','Ağırlık depolamasını küçültür. Paket 276.192 bayttır.'),('RAM bütçesi nedir?','Statik alan ve minimum stack/heap rezervleriyle 58.064 bayt; tepe runtime kullanımı ölçülmedi.'),('Flash kullanımı?','Linker sınırlarından 312.620 bayt; UF2 dosya boyutuyla karıştırılmaz.'),('Ağırlıklar RAM’e kopyalanıyor mu?','Toplu kopya yok. Salt okunur flash üzerinden erişiliyor.'),('Inference ne kadar sürüyor?','Wokwi kabul testlerinde ortalama 436,159 ms. Fiziksel kart süresi bilinmiyor.'),('10/10 hangi test?','0,1,5,10,15,42,127,128,170,255 Wokwi kabul girdileri.'),('Yanlış model çıktısı ne olur?','Sekiz 0/1 karakter şartı sağlanmazsa LED kapanır ve hata bildirilir.'),('Klasik algoritma modeli düzeltiyor mu?','Hayır. Klasik dönüşüm yalnız veri ve bağımsız test için kullanılıyor.'),('Ses başarı oranı?','Beş gerçek Realtek kaydında ham 3/5, kabul edilen doğru 2/5.'),('Kullanıcı yanlış sesi nasıl düzeltir?','Ondalık adayı elle düzeltir ve onaylar ya da yeniden kayıt alır. Gönderme ayrıca kullanıcı eylemi gerektirir.'),('Wokwi ses aktarımı otomatik mi?','Hayır. Onaylı ondalık sayı Serial Monitor’a manuel yapıştırılır.'),('Temel sınırlılık nedir?','Düşük görülmemiş sayı genellemesi, sınırlı ses başarısı ve fiziksel donanım testinin bulunmaması.')]
speech='''# İki dakikalık proje anlatımı

Ben Ahmet Güleç. Ankara Üniversitesi Yapay Zekâ ve Veri Mühendisliği bölümünde geliştirdiğim BinaryLED-AI projesi, bir dil modelinin küçük bir mikrodenetleyici için nasıl hazırlanabileceğini inceliyor. Kullanıcı 0 ile 255 arasında bir sayı yazıyor veya Türkçe söylüyor. Bilgisayardaki uygulama yalnızca ondalık sayıyı hazırlıyor. Sekiz bitlik binary dönüşümünü Pico 2 firmware içindeki gerçek TinyStories modeli gerçekleştiriyor.

Model 260.032 parametreli. Ayrı fine-tuning deneyinden sonra INT8 paketi 276.192 bayt oldu. Ağırlıklar flash içinde tutuluyor. Gerçek flash kullanımı 312.620, SRAM bütçesi rezervlerle 58.064 bayt. Bu değerler Pico 2 kapasitesinin içinde.

İki eğitim sonucunu özellikle ayırıyorum. Tüm sayıları gören dağıtım modeli bilgisayarda 256 değerin tamamını doğru üretti. Fakat görülmemiş sayılarda tam doğruluk yüzde 7,04, bit doğruluğu yüzde 70,42. Dolayısıyla yüzde yüz genelleme iddiam yok. Wokwi’de derlenmiş ARM firmware ile on kabul testinin tamamı geçti. Ortalama simülasyon inference süresi 436,159 milisaniye. Fiziksel kart testi yapılmadı.

Türkçe ses tanımada Vosk bilgisayarda çevrimdışı çalışıyor. Realtek mikrofonla beş gerçek kaydın üçü ham olarak doğru, ikisi güven filtresinden doğru geçiyor. Bu nedenle sayı kullanıcıya gösteriliyor, yanlışsa elle düzeltiliyor ve açık onay olmadan gönderilmiyor. Wokwi’ye sayı aktarımı manuel. Bağlantı yokken sahte binary sonucu gösterilmiyor.

Bu çalışma, küçük bir dil modelinin gömülü ortama taşınmasını çalışan simülasyon ve gerçek ölçümlerle gösteren, sınırlılıkları açık bir akademik prototiptir.

## 20 soru ve cevap

'''
(OUT/'SOZLU_SAVUNMA.md').write_text(speech+'\n\n'.join(f'{i+1}. **{q}**\n\n{a}' for i,(q,a) in enumerate(qa)),encoding='utf-8')
note='''\n\n## Final teslim düzenlemesi - 12 Aralık 2026

Realtek/WASAPI varsayılanı ve güven filtresi korundu. Tanınan ondalık sayı gösterilir. Belirsiz çözümlenebilir aday onaylanmadı etiketi taşır; yeniden kayıt veya manuel düzeltme mümkündür. Düzeltme onayı tek başına seri gönderim yapmaz. Firmware aktarımı yalnız açık gönderme düğmesiyle yapılır. Yeni mikrofon deneyi veya model eğitimi yapılmadı. Önceki Realtek sonuçları ham 3/5, kabul edilen doğru 2/5 olarak korunur. Final paket masaüstünde BinaryLED-AI-TESLIM klasöründedir.
'''
for name in ['README.md','docs/PHASE3_REPORT.md']:
    p=ROOT/name
    if 'Final teslim düzenlemesi - 12 Aralık 2026' not in p.read_text(encoding='utf-8'):p.write_text(p.read_text(encoding='utf-8')+note,encoding='utf-8')
protected=json.loads((ROOT/'results/phase3/protected_before.json').read_text(encoding='utf-8-sig'))
integrity=[]
for r in protected:
    p=Path(r['Path']);actual=hashlib.sha256(p.read_bytes()).hexdigest();integrity.append({'file':str(p.relative_to(ROOT)),'unchanged':actual.lower()==r['Hash'].lower(),'sha256':actual})
assert all(x['unchanged'] for x in integrity),'Protected source changed'
(results/'FINAL_INTEGRITY.json').write_text(json.dumps(integrity,indent=2),encoding='utf-8')
for name in ['PROJE_RAPORU.pdf','KULLANIM_KILAVUZU.pdf']:render(OUT/name,TMP,1.1)
# Explicit include set keeps caches and private environments out of the archive.
with zipfile.ZipFile(OUT/'BinaryLED-AI-SOURCE.zip','w',zipfile.ZIP_DEFLATED,compresslevel=3) as z:
    for folder in ['firmware','models','vendor','data','scripts','voice','docs','delivery/phase2']:
        for p in (ROOT/folder).rglob('*'):
            if p.is_file() and '__pycache__' not in p.parts and p.suffix.lower() not in ['.zip','.pyc'] and not p.name.endswith('.log'):z.write(p,Path('BinaryLED-AI')/p.relative_to(ROOT))
    for name in ['README.md','CMakeLists.txt','diagram.json','wokwi.toml','Start-BinaryLED.cmd']:
        p=ROOT/name
        if p.exists():z.write(p,Path('BinaryLED-AI')/name)
    for p in (ROOT/'results').glob('*.json'):z.write(p,Path('BinaryLED-AI')/p.relative_to(ROOT))
with zipfile.ZipFile(OUT/'BinaryLED-AI-SOURCE.zip') as z:
    assert z.testzip() is None
(results/'SONUC_OZETI.md').write_text('# Ölçüm kapsamı\n\n'+ '\n'.join(f'- {a}: {b}' for a,b in metrics[1:])+'\n\nYeni deney yapılmadı. Bu paket önceki kayıtları sunar. Fiziksel kart testi yoktur. Ham ses dosyaları gerçek kullanıcı kayıtlarıdır.\n',encoding='utf-8')
print(str(OUT));print('PDFs, evidence, diagrams, firmware and ZIP ready')
