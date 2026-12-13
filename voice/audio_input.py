"""Offline PC microphone/WAV recognition; Vosk never runs on the Pico."""
import json,queue,time,wave,math,array
from pathlib import Path
from contextlib import contextmanager
import ctypes
import sys
MODEL=Path(__file__).parent/'vosk-model-small-tr-0.3'
_model=None
def number_grammar():
    ones=['','bir','iki','üç','dört','beş','altı','yedi','sekiz','dokuz']
    tens=['','on','yirmi','otuz','kırk','elli','altmış','yetmiş','seksen','doksan']
    phrases=['sıfır','[unk]']
    for n in range(1,256):
        h,rem=divmod(n,100);t,u=divmod(rem,10)
        phrases.append(' '.join(x for x in [('yüz' if h==1 else 'iki yüz' if h==2 else ''),tens[t],ones[u]] if x))
    return json.dumps(phrases,ensure_ascii=False)
def recognizer(rate,alternatives=0):
    global _model
    from vosk import Model,KaldiRecognizer,SetLogLevel
    SetLogLevel(-1)
    if _model is None:
        if not MODEL.is_dir():raise RuntimeError('Yerel Vosk Türkçe modeli bulunamadı.')
        _model=Model(str(MODEL))
    r=KaldiRecognizer(_model,rate,number_grammar());r.SetWords(True)
    if alternatives:r.SetMaxAlternatives(alternatives)
    return r
def decode_pcm(data,rate):
    primary=recognizer(rate);primary.AcceptWaveform(data);result=json.loads(primary.FinalResult())
    alternate=recognizer(rate,3);alternate.AcceptWaveform(data);alts=json.loads(alternate.FinalResult()).get('alternatives',[])
    result['alternatives']=alts
    if alts:result['confidence']=alts[0].get('confidence',0)
    return result
@contextmanager
def audio_thread_com():
    if sys.platform!='win32':
        yield
        return
    ole32=ctypes.windll.ole32
    result=ole32.CoInitializeEx(None,0)  # Multi-threaded apartment.
    if result not in (0,1) and result & 0xffffffff != 0x80010106:
        raise RuntimeError(f'Ses iş parçacığı COM başlatma hatası: 0x{result & 0xffffffff:08X}')
    try:
        yield
    finally:
        if result in (0,1):
            ole32.CoUninitialize()

def listen(seconds=6,device=None,on_ready=None,on_level=None,save_path=None,stop_event=None,on_device=None,end_on_silence=False):
    # PortAudio first loads on the recording thread, after COM initialization.
    with audio_thread_com():
        from capture_native import listen_native
        return listen_native(seconds,device,on_ready,on_level,save_path,stop_event=stop_event,on_device=on_device,
                             end_on_silence=end_on_silence)

def recognize_wav(path):
    with wave.open(str(path),'rb') as f:
        if f.getnchannels()!=1 or f.getsampwidth()!=2 or f.getcomptype()!='NONE':
            raise ValueError('WAV mono, 16-bit PCM olmalı.')
        return decode_pcm(f.readframes(f.getnframes()),f.getframerate())
