"""Native Turkish desktop demo; binary is displayed ONLY from a serial response."""
import argparse,json,queue,re,threading,time
from numbers_tr import parse_number,select_recognition

def main():
    p=argparse.ArgumentParser();p.add_argument('--text');p.add_argument('--listen',action='store_true');p.add_argument('--wav');p.add_argument('--device',type=int);p.add_argument('--gazebo',action='store_true');a=p.parse_args()
    if a.text is not None:print(parse_number(a.text));return
    if a.listen or a.wav:
        from audio_input import listen,recognize_wav
        raw=recognize_wav(a.wav) if a.wav else listen(device=a.device,on_ready=lambda:print('Şimdi bir sayı söyleyin (6 saniye).',flush=True))
        print(json.dumps(raw,ensure_ascii=False));print(select_recognition(raw));return
    import tkinter as tk
    from tkinter import ttk
    import serial,serial.tools.list_ports
    from audio_input import listen
    root=tk.Tk();root.title('BinaryLED AI — Gazebo Harmonic' if a.gazebo else 'BinaryLED AI — Türkçe sesli giriş');root.geometry('800x700')
    q=queue.Queue();state={'serial':None,'number':None,'pending':None,'busy':False,'auto_sent':None}
    stop_recording=threading.Event()
    transcript=tk.StringVar(value='Henüz konuşma alınmadı.');number=tk.StringVar(value='—');status=tk.StringVar(value='Bağlantı yok — Wokwi için yalnızca ondalık sayıyı kopyalayın.')
    no_reply='— (Gazebo yanıtı yok)' if a.gazebo else '— (firmware yanıtı yok)'
    binary=tk.StringVar(value=no_reply);info=tk.StringVar(value='Ses: bilgisayarda Vosk. Binary: yalnızca Pico 2 TinyStories.');correction=tk.StringVar()
    if a.gazebo:
        import subprocess
        from pathlib import Path
        demo_cmd=['wsl.exe','-d','Ubuntu-24.04','--','python3','/mnt/c/ProjeX/BinaryLED-AI/gazebo/demo.py']
        status.set('Gazebo Harmonic başlatılıyor…')
        info.set('Çevrimdışı Vosk ve gerçek C++ INT8 TinyStories. Gazebo bilgisayar üzerinde çalışır.')
        log_path=Path(__file__).resolve().parents[1]/'results'/'gazebo'/'launcher.log'
        log_path.parent.mkdir(parents=True,exist_ok=True)
        with log_path.open('ab') as log:
            gazebo_process=subprocess.Popen(demo_cmd+['start','--parent-pipe'],stdin=subprocess.PIPE,
                                           stdout=log,stderr=log,creationflags=subprocess.CREATE_NO_WINDOW)
    box=ttk.Frame(root,padding=18);box.pack(fill='both',expand=True)
    ttk.Label(box,text='BinaryLED AI',font=('Segoe UI',20,'bold')).pack(anchor='w')
    ttk.Label(box,text='0–255 • Türkçe sayı girişi • Çevrimdışı konuşma tanıma').pack(anchor='w',pady=5)
    entry=ttk.Entry(box,font=('Segoe UI',14));entry.pack(fill='x',pady=8)
    def clear():
        state['number']=None;state['pending']=None;number.set('—');binary.set(no_reply);correction.set('')
    def candidate(text,n):
        clear();state['number']=n;transcript.set(text);number.set(str(n));correction.set(str(n));info.set('Sayıyı kontrol edin. Yalnızca onay düğmesine bastığınızda gönderilir.')
    def typed():
        if state['busy'] or state['pending'] is not None:
            info.set('Devam eden işlemin bitmesini bekleyin.');return
        clear();state['auto_sent']=None
        try:
            candidate(entry.get(),parse_number(entry.get()))
            if a.gazebo:send()
        except ValueError as ex:info.set(str(ex))
    ttk.Button(box,text='Gönder' if a.gazebo else 'Yazılı girişi çözümle',command=typed).pack(anchor='w')
    if a.gazebo:entry.bind('<Return>',lambda _:typed())
    mic_api=tk.StringVar(value='Dahili Realtek (otomatik)')
    ttk.Label(box,textvariable=mic_api).pack(anchor='w',pady=8)
    level=tk.DoubleVar(value=0);level_text=tk.StringVar(value='Mikrofon seviyesi: kayıt sırasında ölçülür')
    ttk.Progressbar(box,maximum=60,variable=level).pack(fill='x');ttk.Label(box,textvariable=level_text).pack(anchor='w')
    def record():
        if state['busy'] or state['pending'] is not None:return
        stop_recording.clear();mic_api.set('Dahili Realtek (otomatik)')
        clear();state['auto_sent']=None;transcript.set('Konuşma bekleniyor.');state['busy']=True;record_button.config(state='disabled');info.set('Vosk yükleniyor; DİNLENİYOR mesajını bekleyin.')
        stop_button.config(state='normal')
        if a.gazebo:
            status.set('Ses kaydı alınıyor; Gazebo önceki gösterimde.')
        def worker():
            try:
                raw=listen(on_ready=lambda:q.put(('info','DİNLENİYOR — tek sayı söyleyin. En çok 6 saniye.')),on_level=lambda db:q.put(('level',db)),stop_event=stop_recording,
                           on_device=lambda api:q.put(('mic_api',api)),end_on_silence=a.gazebo)
                q.put(('record_done',(raw,None)))
            except Exception as ex:
                q.put(('record_done',(None,str(ex))))
        # Let the capture context close PortAudio even after the window closes.
        threading.Thread(target=worker).start()
    def stop():
        stop_recording.set();stop_button.config(state='disabled');info.set('Dinleme durduruluyor; alınan ses çözümleniyor.')
    mic_row=ttk.Frame(box);mic_row.pack(anchor='w')
    record_button=ttk.Button(mic_row,text='Dinlemeyi Başlat' if a.gazebo else 'Kaydet / yeniden dene (6 sn)',command=record);record_button.pack(side='left')
    stop_button=ttk.Button(mic_row,text='Durdur',command=stop,state='disabled')
    if a.gazebo:stop_button.pack(side='left',padx=6)
    for title,var in [('Tanınan konuşma / metin',transcript),('Ondalık sayı',number),('Gazebo binary çıktısı' if a.gazebo else 'Firmware binary çıktısı',binary)]:
        ttk.Label(box,text=title,font=('Segoe UI',10,'bold')).pack(anchor='w',pady=(8,0));ttk.Label(box,textvariable=var,wraplength=700).pack(anchor='w')
    editrow=ttk.Frame(box);editrow.pack(fill='x',pady=6)
    ttk.Label(editrow,text='Manuel düzeltme (0–255): ').pack(side='left')
    edit=ttk.Entry(editrow,textvariable=correction,width=8);edit.pack(side='left')
    def invalidate_edit(event=None):
        state['number']=None;state['pending']=None;number.set('Düzeltme onay bekliyor');binary.set(no_reply)
    def approve_correction():
        try:
            n=parse_number(correction.get());candidate(transcript.get(),n)
            info.set('Manuel düzeltme onaylandı. Göndermek için ayrıca gönder düğmesine basın.')
        except ValueError as ex:invalidate_edit();info.set(str(ex))
    if not a.gazebo:
        edit.bind('<KeyRelease>',invalidate_edit)
        ttk.Button(editrow,text='Düzeltmeyi onayla',command=approve_correction).pack(side='left')
    row=ttk.Frame(box);row.pack(fill='x',pady=10)
    port=ttk.Combobox(row,width=18,values=[] if a.gazebo else [x.device for x in serial.tools.list_ports.comports()])
    if not a.gazebo:port.pack(side='left')
    def disconnect():
        if state['serial']:state['serial'].close()
        state['serial']=None;state['pending']=None;binary.set('— (firmware yanıtı yok)');status.set('Bağlantı yok — manuel Wokwi aktarımı kullanılabilir.')
    def connect():
        disconnect()
        try:
            s=serial.Serial(port.get().strip(),115200,timeout=.2,write_timeout=1);state['serial']=s;status.set('USB Serial bağlı: '+s.port)
            def reader():
                while s.is_open:
                    try:
                        line=s.readline(1024).decode('ascii',errors='replace').strip()
                        if line:q.put(('serial',(s,line)))
                    except Exception as ex:q.put(('serial_error',(s,str(ex))));break
            threading.Thread(target=reader,daemon=True).start()
        except Exception as ex:status.set('Bağlantı hatası: '+str(ex))
    if not a.gazebo:
        ttk.Button(row,text='USB bağlan',command=connect).pack(side='left');ttk.Button(row,text='Ayır',command=disconnect).pack(side='left')
    def send(automatic=False):
        if state['busy'] or state['pending'] is not None:
            info.set('Devam eden işlemin bitmesini bekleyin.');return
        if a.gazebo:
            try:n=parse_number(correction.get())
            except ValueError as ex:info.set(str(ex));return
            if n==state['auto_sent']:
                info.set('Bu kayıt otomatik olarak gönderildi. Yeni bir kayıt başlatabilir veya sayıyı düzeltebilirsiniz.')
                return
            if automatic:
                state['auto_sent']=n
                status.set('Tanınan sayı Gazebo’ya otomatik gönderiliyor.')
            state['number']=n;number.set(str(n));correction.set(str(n))
            ticket=(n,time.monotonic(),automatic);state['pending']=ticket;binary.set('— (Gazebo yanıtı bekleniyor)')
            def infer():
                try:
                    process=subprocess.run(demo_cmd+['show',str(n)],capture_output=True,text=True,check=True,
                                           timeout=14,creationflags=subprocess.CREATE_NO_WINDOW)
                    q.put(('gazebo_result',(ticket,json.loads(process.stdout))))
                except (OSError,ValueError,subprocess.SubprocessError) as ex:
                    q.put(('gazebo_result',(ticket,str(ex))))
            threading.Thread(target=infer,daemon=True).start()
            return
        if state['number'] is None:info.set('Önce geçerli bir sayı tanıyın.');return
        if correction.get().strip()!=str(state['number']):invalidate_edit();info.set('Değiştirilen sayıyı önce onaylayın.');return
        if not state['serial']:info.set('Kart yok. Wokwi için ondalık sayıyı kopyalayın.');return
        try:
            state['serial'].reset_input_buffer();binary.set('— (yanıt bekleniyor)');state['serial'].write((str(state['number'])+'\n').encode('ascii'));state['pending']=(state['number'],time.monotonic())
        except Exception as ex:disconnect();info.set(str(ex))
    ttk.Button(row,text='Onayla ve Gazebo’ya gönder' if a.gazebo else 'Onayla ve firmware’e gönder',command=send).pack(side='left')
    def copy():
        if state['number'] is None:info.set('Önce geçerli bir sayı tanıyın.');return
        if correction.get().strip()!=str(state['number']):invalidate_edit();info.set('Değiştirilen sayıyı önce onaylayın.');return
        root.clipboard_clear();root.clipboard_append(str(state['number']));info.set('Yalnızca ondalık sayı kopyalandı. Wokwi Serial Monitor’a yapıştırıp Enter basın.')
    if not a.gazebo:ttk.Button(box,text='Wokwi için ondalık sayıyı kopyala',command=copy).pack(anchor='w')
    ttk.Label(box,textvariable=status,wraplength=700).pack(anchor='w',pady=8)
    ttk.Label(box,textvariable=info,wraplength=700,foreground='#174a7e').pack(anchor='w')
    def poll():
        while not q.empty():
            kind,value=q.get()
            if kind=='info':info.set(value)
            elif kind=='mic_api':mic_api.set('Dahili Realtek / '+value)
            elif kind=='level':level.set(max(0,min(60,value+60)));level_text.set(f'Mikrofon RMS: {value:.1f} dBFS'+(' — çok düşük' if value < -50 else ''))
            elif kind=='record_done':
                if not state['busy']:
                    continue
                state['busy']=False;record_button.config(state='normal');stop_button.config(state='disabled')
                value,error=value
                if error is not None:
                    clear();transcript.set('Kayıt çözümlenemedi.');info.set(error)
                    if a.gazebo:
                        status.set('Kayıt hatası. Gazebo önceki gösterimde.')
                    continue
                transcript.set(value.get('text','') or '(sessizlik)')
                try:
                    text,n=select_recognition(value,ignore_omitted_prefix=a.gazebo);candidate(text,n)
                    if a.gazebo:
                        send(automatic=True)
                except ValueError as ex:
                    clear()
                    try:
                        n=parse_number(value.get('text',''));correction.set(str(n));number.set(str(n)+' (manuel onay gerekli)')
                    except ValueError:pass
                    hint=' Sayı alanını kontrol edip gönderin veya yeniden kaydedin.' if a.gazebo else ' Yeniden kaydedin veya manuel düzeltmeyi onaylayın.'
                    if a.gazebo:
                        status.set('Otomatik gönderim yapılmadı. Gazebo önceki gösterimde.')
                    info.set(str(ex)+hint)
            elif kind=='serial_error':
                if value[0] is state['serial']:disconnect();info.set(value[1])
            elif kind=='gazebo_result':
                ticket,result=value
                if ticket!=state['pending']:continue
                state['pending']=None
                if isinstance(result,dict) and result.get('number')==ticket[0] and result.get('oled_verified') and result.get('bits')==result.get('led_readback'):
                    binary.set(result['bits'])
                    status.set(f'Gazebo: {ticket[0]} otomatik gönderildi; LED ve OLED doğrulandı.' if ticket[2]
                               else f'Gazebo: {ticket[0]} gönderildi; LED ve OLED doğrulandı.')
                    info.set('Gerçek C++ INT8 inference: '+str(result['inference_us'])+' µs')
                else:
                    if ticket[2]:
                        state['auto_sent']=None
                    binary.set(no_reply);status.set('Gazebo yanıtı doğrulanamadı.');info.set(str(result))
            elif kind=='serial':
                s,line=value
                if s is not state['serial']:continue
                info.set(line)
                match=re.fullmatch(r'OK number=(\d+) model=([01]{8}) inference_us=(\d+) LED=([01]{8}) OLED=.* OLED_I2C=(ACK|FAIL)',line)
                if match and state['pending'] and int(match[1])==state['pending'][0] and match[2]==match[4]:
                    binary.set(match[2]+' — gerçek USB firmware yanıtı');state['pending']=None
                elif line.startswith('ERR'):binary.set('— (firmware hata bildirdi)');state['pending']=None
        if state['pending'] and time.monotonic()-state['pending'][1]>(16 if a.gazebo else 10):
            if a.gazebo and state['pending'][2]:
                state['auto_sent']=None
            state['pending']=None;binary.set('— (yanıt zaman aşımı)')
        root.after(100,poll)
    def close():
        stop_recording.set()
        if a.gazebo and gazebo_process.poll() is None:
            gazebo_process.stdin.close()
        disconnect();root.destroy()
    root.protocol('WM_DELETE_WINDOW',close);poll();root.mainloop()
if __name__=='__main__':main()
