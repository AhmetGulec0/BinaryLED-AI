from pathlib import Path
import json,hashlib,zipfile,ast
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import pypdfium2 as pdfium
from pypdf import PdfReader
R=Path(__file__).resolve().parents[1];O=Path(r'C:\Users\Asus\OneDrive\Masaüstü\BinaryLED-AI-TESLIM')
pdfmetrics.registerFont(TTFont('Arial',r'C:\Windows\Fonts\arial.ttf'))
p=O/'DIYAGRAMLAR/SEQUENCE.pdf';c=canvas.Canvas(str(p),pagesize=(1100,700));c.setFont('Arial',23);c.drawString(35,660,'Sequence: kullanıcı onayı ve gerçek firmware yanıtı')
xs=[100,365,655,965]
for x,label in zip(xs,['Kullanıcı','Bilgisayar / Vosk','Pico 2 firmware','LED / OLED']):
 c.setFont('Arial',15);c.drawCentredString(x,610,label);c.setDash(5,5);c.line(x,590,x,60);c.setDash()
events=[(0,1,'Ses veya yazılı sayı'),(1,0,'Tanınan metin ve ondalık aday'),(0,1,'Manuel düzeltme ve açık onay'),(1,2,'Ondalık sayı + LF (Wokwi: manuel)'),(2,2,'TinyStories autoregressive inference'),(2,3,'Geçerli sekiz bit: LED ve OLED'),(2,1,'Gerçek model sonucu + süre / hata')]
for i,(a,b,t) in enumerate(events):
 y=550-i*65;c.setFont('Arial',12)
 if a==b:c.line(xs[a],y,xs[a]+150,y);c.line(xs[a]+150,y,xs[a]+150,y-22);c.line(xs[a]+150,y-22,xs[a],y-22);c.drawString(xs[a]+8,y+12,t)
 else:
  c.line(xs[a],y,xs[b],y);d=-1 if b>a else 1;c.line(xs[b],y,xs[b]+d*9,y+5);c.line(xs[b],y,xs[b]+d*9,y-5);c.drawCentredString((xs[a]+xs[b])/2,y+10,t)
c.setFont('Arial',12);c.drawString(35,30,'Geçersiz giriş veya model çıktısı: LED kapat, hata bildir. Fiziksel kart testi yapılmadı.');c.save()
doc=pdfium.PdfDocument(str(p));doc[0].render(scale=1.4).to_pil().save(O/'DIYAGRAMLAR/SEQUENCE-1.png')
(O/'DIYAGRAMLAR/CLASS.mmd').write_text('''classDiagram
class DemoController {
 number
 pending
 candidate()
 send()
}
class AudioInput {
 listen_native()
 decode_pcm()
}
class NumberParser {
 parse_number()
 select_recognition()
}
class SerialTransport {
 connect()
 write()
 reader()
}
class TinyRuntime {
 INT8_weights
 generate()
}
class OutputDriver {
 LEDs
 SSD1306
}
DemoController --> AudioInput
DemoController --> NumberParser
DemoController --> SerialTransport
SerialTransport --> TinyRuntime
TinyRuntime --> OutputDriver
''',encoding='utf-8')
(O/'DIYAGRAMLAR/AKIS.mmd').write_text('''flowchart TD
 A[Giriş al] --> B{0-255 ve güven denetimi}
 B -->|Belirsiz| C[Yeniden kayıt veya manuel düzeltme]
 C --> B
 B -->|Geçerli| D[Ondalık adayı göster]
 D --> E{Kullanıcı onayı}
 E -->|Hayır| D
 E -->|Evet| F[Yalnız ondalık sayıyı aktar]
 F --> G[TinyStories autoregressive inference]
 G --> H{Geçerli sekiz bit mi?}
 H -->|Hayır| I[LED kapat ve hata bildir]
 H -->|Evet| J[Model çıktısını LED ve OLED'e uygula]
''',encoding='utf-8')
tree=ast.parse((R/'voice/demo.py').read_text(encoding='utf-8'));writers=[]
for node in ast.walk(tree):
 if isinstance(node,ast.FunctionDef) and node.name!='main':
  if any(isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and n.func.attr=='write' for n in ast.walk(node)):writers.append(node.name)
assert writers==['send'],writers
with zipfile.ZipFile(O/'BinaryLED-AI-SOURCE.zip') as z:
 assert z.testzip() is None
 assert z.read('BinaryLED-AI/voice/demo.py')==(R/'voice/demo.py').read_bytes()
with zipfile.ZipFile(O/'PROJE_SUNUMU.pptx') as z:slides=len([n for n in z.namelist() if n.startswith('ppt/slides/slide') and n.endswith('.xml')])
report={'report_pages':len(PdfReader(O/'PROJE_RAPORU.pdf').pages),'guide_pages':len(PdfReader(O/'KULLANIM_KILAVUZU.pdf').pages),'slides':slides,'source_zip_crc':'PASS','serial_write_only_in_explicit_send':'PASS','new_microphone_tests':0,'physical_pico_test':False}
assert report['report_pages']==7 and slides==9
(O/'DENEY_SONUCLARI/TESLIM_KONTROLU.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
lines=[]
for p in sorted(O.rglob('*')):
 if p.is_file() and p.name!='SHA256SUMS.txt':lines.append(hashlib.sha256(p.read_bytes()).hexdigest()+'  '+p.relative_to(O).as_posix())
(O/'SHA256SUMS.txt').write_text('\n'.join(lines)+'\n',encoding='utf-8');print(json.dumps(report))
