"""User-paced live acceptance. Expected labels NEVER enter the recognizer."""
import tkinter as tk
from tkinter import ttk
import threading,queue,json,time
from pathlib import Path
from audio_input import listen
from numbers_tr import select_recognition,parse_number
import sounddevice as sd
root=Path(__file__).resolve().parents[1];out=root/'results/phase3/capture_native_wasapi';out.mkdir(parents=True,exist_ok=True)
targets=[('On beş',15),('Beş',5),('Kırk iki',42),('Yüz yirmi sekiz',128),('İki yüz elli beş',255)]
saved=out/'live_results.json'
rows=json.loads(saved.read_text(encoding='utf8'))['tests'] if saved.exists() else []
q=queue.Queue();win=tk.Tk();win.title('BinaryLED — Doğal hız / On beş testi');win.geometry('700x480')
label=tk.StringVar(value='1/5 — Beş');status=tk.StringVar(value='Hazır olduğunuzda düğmeye basın. DİNLENİYOR yazınca konuşun.');level=tk.DoubleVar();dbtext=tk.StringVar(value='RMS: —')
label.set(f'{len(rows)+1}/5 — {targets[len(rows)][0]}' if len(rows)<5 else 'Beş test tamamlandı')
ttk.Label(win,textvariable=label,font=('Segoe UI',22)).pack(pady=16)
devices=[(i,d['name']+' / '+sd.query_hostapis(d['hostapi'])['name']) for i,d in enumerate(sd.query_devices()) if d['max_input_channels']>0 and 'hyper' in d['name'].lower() and sd.query_hostapis(d['hostapi'])['name']=='Windows WASAPI']
device=ttk.Combobox(win,state='readonly',values=[f'{i}: {n}' for i,n in devices],width=75);device.pack();device.current(next((i for i,(n,name) in enumerate(devices) if n==20),0))
ttk.Progressbar(win,maximum=60,variable=level,length=580).pack(pady=10);ttk.Label(win,textvariable=dbtext).pack()
ttk.Label(win,textvariable=status,wraplength=600).pack(pady=12)
history=tk.Text(win,height=7,width=76);history.pack(pady=8)
def start():
    index=len(rows)
    if index>=5:return
    button.config(state='disabled');device.config(state='disabled');status.set('Model hazırlanıyor — DİNLENİYOR mesajını bekleyin.')
    selected=devices[device.current()][0]
    def worker():
        try:
            raw=listen(seconds=6,device=selected,on_ready=lambda:q.put(('status','DİNLENİYOR — şimdi yukarıdaki sayıyı söyleyin (6 sn).')),on_level=lambda db:q.put(('level',db)),save_path=out/f'test_{index+1}.wav')
            q.put(('result',(index,raw)))
        except Exception as ex:q.put(('result',(index,{'audio_error':str(ex)})))
    threading.Thread(target=worker,daemon=True).start()
button=ttk.Button(win,text='Kaydı başlat',command=start);button.pack()
def play(native):
    import winsound
    i=len(rows)
    path=out/(f'test_{i}_native_stereo.wav' if native else f'test_{i}.wav')
    if path.exists():winsound.PlaySound(str(path),winsound.SND_FILENAME|winsound.SND_ASYNC)
ttk.Button(win,text='Ham kaydı dinle',command=lambda:play(True)).pack()
ttk.Button(win,text='Vosk PCM kaydını dinle',command=lambda:play(False)).pack()
def poll():
    while not q.empty():
        event,value=q.get()
        if event=='status':status.set(value)
        elif event=='level':level.set(max(0,min(60,value+60)));dbtext.set(f'RMS: {value:.1f} dBFS'+(' — düşük/sessiz' if value < -50 else ''))
        else:
            index,raw=value;text=raw.get('text','');parsed=None;accepted=None;error=None
            try:parsed=parse_number(text)
            except ValueError:pass
            try:_,accepted=select_recognition(raw)
            except ValueError as ex:error=str(ex)
            row={'test':index+1,'expected':targets[index][1],'recognized_text':text,'parsed_decimal':parsed,'accepted_decimal':accepted,'passed':accepted==targets[index][1],'error':error,'raw':raw};rows.append(row)
            (out/'live_results.json').write_text(json.dumps({'source':'real microphone, user-paced','grammar':'all 0..255 phrases plus [unk], same in every test','tests':rows},ensure_ascii=False,indent=2),encoding='utf8')
            history.insert('end',f"{index+1}: beklenen {targets[index][1]} / duyulan {text!r} / sayı {parsed} / kabul {accepted} / {'PASS' if row['passed'] else 'FAIL'}\n");history.see('end')
            device.config(state='readonly')
            if index==0 and not row['passed']:label.set('İlk test başarısız — duruldu');status.set('Diğer dört test başlatılmayacak. Ham kaydı dinleyebilirsiniz.')
            elif len(rows)<5:label.set(f'{len(rows)+1}/5 — {targets[len(rows)][0]}');status.set('Sonraki kayıt için hazır olduğunuzda düğmeye basın.');button.config(state='normal')
            else:label.set(f'Tamamlandı: {sum(x["passed"] for x in rows)}/5');status.set('Sonuçlar ve WAV kayıtları yerelde kaydedildi.')
    win.after(80,poll)
poll();win.mainloop()
