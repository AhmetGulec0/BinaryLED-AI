import json
from pathlib import Path
from numbers_tr import parse_number,select_recognition
ones=['','bir','iki','üç','dört','beş','altı','yedi','sekiz','dokuz']
tens=['','on','yirmi','otuz','kırk','elli','altmış','yetmiş','seksen','doksan']
cases=[]
for n in range(256):
    h,rem=divmod(n,100);t,u=divmod(rem,10)
    phrase=' '.join(x for x in [('yüz' if h==1 else 'iki yüz' if h==2 else ''),tens[t],ones[u]] if x) if n else 'sıfır'
    assert parse_number(phrase)==n
    assert parse_number(str(n))==n
    assert parse_number('  '+phrase.replace(' ','   ')+' ')==n
    cases.append({'text':phrase,'expected_decimal':n,'passed':True})
invalid=['','eksi bir','-1','256','iki yüz elli altı','üç yüz','bin','bir iki','on veya on bir','on beş kırk iki','yüz yüz','iki iki','bir yüz','sıfır bir','on sıfır','1.5','on virgül beş','merhaba','15abc','+15','iki yüz altmış','yirmi on','0000']
for s in invalid:
    try:parse_number(s);raise AssertionError(s)
    except ValueError:pass
for result in [{'text':'on beş','result':[{'conf':.2}]},{'alternatives':[{'text':'on beş','confidence':10,'result':[{'conf':1}]},{'text':'on bir','confidence':9,'result':[{'conf':1}]}]}]:
    try:select_recognition(result);raise AssertionError('ambiguous accepted')
    except ValueError:pass
r={'canonical_turkish':256,'decimal':256,'whitespace':256,'invalid_rejected':len(invalid),'confidence_ambiguity_tests':2,'type':'text/unit tests, NOT speech accuracy','cases':cases}
# Regression: alternative output lacks per-word conf; use primary decoder's genuine conf.
fixture={'text':'on beş','result':[{'word':'on','conf':.95},{'word':'beş','conf':.96}],'confidence':100,'alternatives':[{'text':'on beş','confidence':100,'result':[{'word':'on'},{'word':'beş'}]}]}
assert select_recognition(fixture)==('on beş',15)
r['vosk_schema_regression']='PASS (constructed unit fixture, not speech test)'
(Path(__file__).resolve().parents[1]/'results/phase3/parser_tests.json').write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf8')
print('PASS: 256 Turkish + 256 decimal + 256 whitespace; 23 invalid; 2 ambiguity/confidence')
