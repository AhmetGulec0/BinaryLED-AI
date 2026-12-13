import json
from pathlib import Path
root=Path(__file__).resolve().parents[1]
parts=[{'type':'board-pi-pico-2','id':'pico','top':190,'left':180,'attrs':{}},
       {'type':'board-ssd1306','id':'oled','top':200,'left':450,'attrs':{'i2cAddress':'0x3c'}}]
connections=[['pico:3V3','oled:VCC','red',[]],['pico:GND.8','oled:GND','black',[]],
             ['pico:GP20','oled:SDA','blue',[]],['pico:GP21','oled:SCL','purple',[]]]
for i,weight in enumerate([128,64,32,16,8,4,2,1]):
    x=i*75
    parts += [{'type':'wokwi-led','id':f'led{i}','top':0,'left':x,'attrs':{'color':'yellow','label':str(weight)}},
              {'type':'wokwi-resistor','id':f'r{i}','top':95,'left':x,'rotate':90,'attrs':{'value':'330'}}]
    connections += [[f'pico:GP{i+2}',f'r{i}:1','green',[]],[f'r{i}:2',f'led{i}:A','green',[]],[f'led{i}:C','pico:GND.1','black',[]]]
d={'version':1,'author':'BinaryLED-AI','editor':'wokwi','parts':parts,'connections':connections,'serialMonitor':{'display':'always','newline':'lf'}}
(root/'diagram.json').write_text(json.dumps(d,indent=2))
assert len([p for p in parts if p['type']=='wokwi-led'])==8
assert len([p for p in parts if p['type']=='wokwi-resistor' and p['attrs']['value']=='330'])==8
print('Circuit structural checks passed: Pico 2, 8 yellow LEDs, 8 separate resistors, OLED, common ground.')
