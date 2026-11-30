"""Recognise each finished narrator take independently and recheck replacements."""
import json, sys, time
from pathlib import Path
from scipy.io import wavfile
from scipy.signal import resample_poly
from faster_whisper import WhisperModel

def transcribe(path,model):
 s,x=wavfile.read(path);x=x.astype('float32')/32768
 x=resample_poly(x,2,3).astype('float32') if s==24000 else x
 return ' '.join(seg.text.strip() for seg in model.transcribe(x,language='ru',
   beam_size=3,word_timestamps=False,condition_on_previous_text=False)[0])
m=WhisperModel('small',device='cpu',compute_type='int8',local_files_only=True,cpu_threads=1)
if len(sys.argv)>1:
 for p in sys.argv[1:]:print(p,transcribe(p,m),flush=True)
else:
 rows=[]
 for i in range(6):
  plan=Path(f'takes/b{i}/text.json')
  while not plan.exists():time.sleep(.5)
  parts=json.loads(plan.read_text())
  block=[]
  for j,part in enumerate(parts):
   p=plan.parent/f'line{j}.wav'
   while not p.exists():time.sleep(.8)
   heard=transcribe(p,m)
   block.append({'planned':part,'heard':heard})
   print(f'{i}.{j} {heard}',flush=True)
  rows.append(block)
  Path('proncheck/recognition.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2))
