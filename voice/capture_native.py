"""Realtek native capture, bounded gain, and a single PCM16 quantization."""
import array,json,math,queue,time,wave
from contextlib import contextmanager
from pathlib import Path
import sounddevice as sd
ROOT=Path(__file__).resolve().parents[1]
def realtek_devices(host_name):
    matches=[]
    for host,api in enumerate(sd.query_hostapis()):
        if api['name']!=host_name:
            continue
        for index in api['devices']:
            info=dict(sd.query_devices(index))
            name=info['name'].casefold()
            if (info['hostapi']==host and info['max_input_channels']>0
                    and 'realtek' in name and ('array' in name or 'dizisi' in name)):
                matches.append((index,info))
    return matches

def realtek_wasapi_devices():
    return realtek_devices("Windows WASAPI")

def choose_realtek():
    matches=realtek_wasapi_devices()
    if len(matches)!=1:raise RuntimeError('Tek bir Realtek Mikrofon Dizisi / WASAPI girişi bulunamadı; başka mikrofona geçilmedi.')
    return matches[0][0]

@contextmanager
def open_realtek_stream(device=None,callback=None):
    wanted=choose_realtek()
    if device is not None and device!=wanted:
        raise ValueError('Seçilen indeks güncel Realtek WASAPI mikrofonuna ait değil.')
    wasapi_info=dict(sd.query_devices(wanted))
    candidates=[(wanted,wasapi_info)]
    directsound=[(index,info) for index,info in realtek_devices('Windows DirectSound')
                 if info['name'].casefold()==wasapi_info['name'].casefold()]
    if len(directsound)==1:
        candidates.extend(directsound)
    errors=[]
    for index,info in candidates:
        host=sd.query_hostapis(info['hostapi'])['name']
        rate=info['default_samplerate']
        if rate<=0:
            errors.append(f'{host}: geçersiz doğal örnekleme hızı')
            continue
        for channels in range(min(2,info['max_input_channels']),0,-1):
            params=dict(device=index,channels=channels,dtype='float32',samplerate=rate)
            if host=='Windows WASAPI':
                params['extra_settings']=sd.WasapiSettings(exclusive=False,auto_convert=False)
            stream=None
            try:
                sd.check_input_settings(**params)
                stream=sd.RawInputStream(callback=callback,**params)
                stream.start()
            except sd.PortAudioError as exc:
                if stream is not None:
                    stream.close(ignore_errors=False)
                errors.append(f'{host} ({channels} kanal): {exc}')
                continue
            try:
                yield stream,info
            finally:
                try:
                    stream.stop(ignore_errors=False)
                finally:
                    stream.close(ignore_errors=False)
            return
    raise RuntimeError('Realtek mikrofonu açılamadı. '+' / '.join(errors))

def stats(samples):
    rms=math.sqrt(sum(x*x for x in samples)/max(1,len(samples)))
    return {'rms':rms,'rms_dbfs':20*math.log10(max(rms,1e-10)),'peak':max(map(abs,samples),default=0),'clipping_samples':sum(abs(x)>=.999 for x in samples)}
def pcm16(samples):
    return array.array('h',(max(-32768,min(32767,round(x*32768))) for x in samples)).tobytes()
def resample(samples,source,target=16000):
    if source==target:return samples
    # 64-tap Hamming-windowed sinc, polyphase coefficients; lowpass before downsampling.
    g=math.gcd(source,target);phases=target//g;cutoff=.94*min(1,target/source);cache={};out=array.array('f')
    for m in range(round(len(samples)*target/source)):
        numerator=m*source;base=numerator//target;phase=(numerator%target)//g
        if phase not in cache:
            fraction=phase/phases;weights=[]
            for k in range(-31,33):
                distance=k-fraction;x=math.pi*distance*cutoff
                w=cutoff*(math.sin(x)/x if x else 1)*(.54+.46*math.cos(math.pi*distance/33))
                weights.append(w)
            total=sum(weights);cache[phase]=[w/total for w in weights]
        out.append(sum(samples[base+k]*w for k,w in zip(range(-31,33),cache[phase]) if 0<=base+k<len(samples)))
    return out
def wav(path,pcm,rate,channels):
    with wave.open(str(path),'wb') as f:f.setnchannels(channels);f.setsampwidth(2);f.setframerate(rate);f.writeframes(pcm)
def listen_native(seconds=6,device=None,on_ready=None,on_level=None,save_path=None,stop_event=None,on_device=None,end_on_silence=False):
    from audio_input import recognizer,decode_pcm
    recognizer(16000)
    if stop_event is not None and stop_event.is_set():
        raise ValueError('Dinleme kayıt başlamadan durduruldu.')
    q=queue.Queue();errors=[]
    def callback(data,frames,clock,status):
        if status:errors.append(str(status))
        q.put(bytes(data))
    with open_realtek_stream(device,callback) as (stream,info):
        actual=stream.samplerate
        rate=int(actual)
        channels=stream.channels
        if on_device:on_device(sd.query_hostapis(info['hostapi'])['name'])
        if on_ready:on_ready()
        deadline=time.monotonic()+seconds;chunks=[]
        voiced_seconds=0.0
        quiet_seconds=0.0
        while time.monotonic()<deadline and (stop_event is None or not stop_event.is_set()):
            try:
                data=q.get(timeout=.2)
            except queue.Empty:
                continue
            chunks.append(data)
            if not (on_level or end_on_silence):
                continue
            samples=array.array('f',data)
            level=max(stats(samples[c::channels])['rms_dbfs'] for c in range(channels))
            if on_level:
                on_level(level)
            if end_on_silence:
                duration=len(samples)/(rate*channels)
                if level>=-40:
                    voiced_seconds+=duration
                    quiet_seconds=0.0
                else:
                    quiet_seconds+=duration
                # Preserve brief pauses within compound Turkish numbers.
                if voiced_seconds>=0.12 and quiet_seconds>=0.9:
                    break
    while not q.empty():chunks.append(q.get_nowait())
    if not chunks:
        raise ValueError('Ses alınmadı. Dinlemeyi yeniden başlatın.')
    interleaved=array.array('f',b''.join(chunks));tracks=[interleaved[c::channels] for c in range(channels)];levels=[stats(x) for x in tracks]
    selected=max(range(channels),key=lambda c:levels[c]['rms'])
    mono=tracks[selected];converted=resample(mono,rate);pre=stats(converted);gain=1.0
    # Do not amplify near-silence. Bound gain to 12 dB and leave peak headroom.
    if .001<=pre['rms']<.02 and pre['peak']>0:gain=max(1.0,min(4.0,.05/pre['rms'],.9/pre['peak']))
    if pre['peak']>.98:gain=min(gain,.9/pre['peak'])
    converted=array.array('f',(x*gain for x in converted));pcm=pcm16(converted)
    path=Path(save_path) if save_path else ROOT/'results/phase3/realtek/latest_pcm16.wav';path.parent.mkdir(parents=True,exist_ok=True)
    rawpath=path.with_name(path.stem+'_native_stereo.wav');wav(rawpath,pcm16(interleaved),rate,channels);wav(path,pcm,16000,1)
    decoded=array.array('h',pcm);recovered=[x/32768 for x in decoded]
    a={'device':info,'host_api':sd.query_hostapis(info['hostapi'])['name'],'actual_rate':actual,'native_channels':channels,'native_format':'float32 [-1,1]','channel_stats':levels,'selected_channel_1based':selected+1,'duration_seconds':len(mono)/actual,'vosk_rate':16000,'vosk_channels':1,'vosk_format':'signed int16 little-endian PCM, no WAV header','vosk_bytes':len(pcm),'vosk_frames':len(decoded),'pcm16_stats':stats(recovered),'rms_dbfs':stats(recovered)['rms_dbfs'],'peak':stats(recovered)['peak'],'max_quantization_error':max((abs(a-b) for a,b in zip(converted,recovered)),default=0),'gain_normalization':False,'stream_errors':errors,'native_wav':str(rawpath),'vosk_wav':str(path)}
    result=decode_pcm(pcm,16000);result['audio_diagnostics']=a
    a.update({'gain_normalization':gain!=1.0,'gain_multiplier':gain,'gain_db':20*math.log10(gain),'pre_gain_stats':pre})
    if errors:result['audio_error']='Ses akışı hatası: '+'; '.join(errors)
    path.with_suffix('.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
    return result
