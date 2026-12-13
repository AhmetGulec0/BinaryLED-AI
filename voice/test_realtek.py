"""A live recording; expected value is used ONLY after recognition for scoring."""
import sys,json,time,winsound
from pathlib import Path
from capture_native import listen_native,choose_realtek
from numbers_tr import parse_number,select_recognition
r=Path(__file__).resolve().parents[1];out=r/'results/phase3/realtek';out.mkdir(parents=True,exist_ok=True)
expected=int(sys.argv[1]);assert expected in (15,5,42,128,255)
path=out/'live_results.json';rows=json.loads(path.read_text(encoding='utf8'))['tests'] if path.exists() else []
if any(x['expected']==expected for x in rows):raise SystemExit('Already tested; no repetition.')
if expected!=15 and not any(x['expected']==15 and x['passed'] for x in rows):raise SystemExit('First on bes test must pass.')
time.sleep(3)
try:
    raw=listen_native(seconds=6,device=choose_realtek(),save_path=out/f'{expected}.wav',on_ready=lambda:winsound.Beep(900,200))
    text=raw.get('text','');parsed=accepted=None;error=None
    try:parsed=parse_number(text)
    except ValueError:pass
    try:_,accepted=select_recognition(raw)
    except ValueError as ex:error=str(ex)
except Exception as ex:raw={'audio_error':str(ex)};text='';parsed=accepted=None;error=str(ex)
row={'expected':expected,'recognized_text':text,'parsed_decimal':parsed,'accepted_decimal':accepted,'passed':accepted==expected,'error':error,'raw':raw};rows.append(row)
path.write_text(json.dumps({'source':'live Realtek microphone, not synthetic','tests':rows},ensure_ascii=False,indent=2),encoding='utf8')
profile=r/'voice/microphone_profile.json';p=json.loads(profile.read_text());p['validation']='first_number_passed' if any(x['expected']==15 and x['passed'] for x in rows) else 'first_number_failed';p['completed']=len(rows);p['passed']=sum(x['passed'] for x in rows)
if len(rows)==5 and all(x['passed'] for x in rows):p['validation']='five_number_test_passed'
profile.write_text(json.dumps(p,indent=2))
print(json.dumps(row,ensure_ascii=True,indent=2),flush=True)
