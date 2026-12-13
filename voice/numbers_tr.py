"""Strict Turkish decimal grammar. This module never generates binary."""
import re
ONES={'bir':1,'iki':2,'üç':3,'dört':4,'beş':5,'altı':6,'yedi':7,'sekiz':8,'dokuz':9}
TENS={'on':10,'yirmi':20,'otuz':30,'kırk':40,'elli':50,'altmış':60,'yetmiş':70,'seksen':80,'doksan':90}
def parse_number(text):
    s=' '.join(text.replace('İ','i').replace('I','ı').lower().split())
    if re.fullmatch(r'[0-9]{1,3}',s):
        n=int(s)
        if n<=255:return n
        raise ValueError('Sayı 0–255 aralığında olmalı.')
    if s=='sıfır':return 0
    words=s.split();n=0
    if words[:2]==['iki','yüz']:n=200;words=words[2:]
    elif words[:1]==['yüz']:n=100;words=words[1:]
    elif not words:raise ValueError('Boş giriş.')
    if words and words[0] in TENS:n+=TENS[words.pop(0)]
    if words and words[0] in ONES:n+=ONES[words.pop(0)]
    if words or n==0 or n>255:raise ValueError('Geçersiz veya belirsiz sayı ifadesi.')
    return n

def select_recognition(result,threshold=0.80):
    if result.get('audio_error'):raise ValueError(result['audio_error'])
    alts=result.get('alternatives',[result]);top=result if 'text' in result else (alts[0] if alts else {})
    text=top.get('text','');number=parse_number(text)
    words=top.get('result',[])
    if not words or min(w.get('conf',0) for w in words)<threshold:
        raise ValueError('Konuşma güveni yetersiz; tekrar söyleyin veya yazılı girin.')
    # Alternative scores are uncalibrated Vosk scores, not probabilities.
    for alt in alts:
        if top.get('confidence',0)-alt.get('confidence',0)<5:
            try:other=parse_number(alt.get('text',''))
            except ValueError:continue
            if other!=number:raise ValueError('Birden fazla olası sayı duyuldu; gönderilmedi.')
    return text,number
