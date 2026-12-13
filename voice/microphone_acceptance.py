import json,time,winsound
from pathlib import Path
import sounddevice as sd
from audio_input import recognizer,listen
from numbers_tr import select_recognition
root=Path(__file__).resolve().parents[1];rows=[]
recognizer(16000)
print('READY: five 6-second recordings, one beep starts each, two beeps end.',flush=True)
time.sleep(3)
for expected in [0,15,42,128,255]:
    print('SAY:',expected,flush=True)
    def ready():winsound.Beep(900,200)
    try:
        raw=listen(seconds=6,on_ready=ready)
        try:text,n=select_recognition(raw);row={'expected':expected,'text':text,'recognized':n,'passed':n==expected,'raw':raw}
        except ValueError as ex:row={'expected':expected,'passed':False,'error':str(ex),'raw':raw}
    except Exception as ex:row={'expected':expected,'passed':False,'error':str(ex)}
    rows.append(row);winsound.Beep(500,120);winsound.Beep(500,120)
    (root/'results/phase3/microphone_tests.json').write_text(json.dumps({'source':'live user microphone, not synthetic','device':str(sd.query_devices(kind='input')),'tests':rows},ensure_ascii=False,indent=2),encoding='utf8')
    print(json.dumps(row,ensure_ascii=False),flush=True);time.sleep(2)
