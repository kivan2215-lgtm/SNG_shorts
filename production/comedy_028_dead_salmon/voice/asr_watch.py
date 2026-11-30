from pathlib import Path
from scipy.io import wavfile
from scipy.signal import resample_poly
from faster_whisper import WhisperModel
import numpy as np,json,time
p=Path('takes');o=Path('proncheck/takes_asr.json');heard={}
m=WhisperModel('small',device='cpu',compute_type='int8',local_files_only=True,cpu_threads=1)
while True:
    for f in sorted(p.glob('*.wav')):
        if f.name.endswith('.part.wav') or f.name in heard:continue
        sr,x=wavfile.read(f);z=resample_poly(x.astype('float32')/32768,2,3)
        heard[f.name]=' '.join(seg.text.strip() for seg in m.transcribe(z,language='ru',beam_size=3,condition_on_previous_text=False)[0])
        print(f.name,heard[f.name],flush=True)
        o.write_text(json.dumps(heard,ensure_ascii=False,indent=1))
    if (p/'done').exists():break
    time.sleep(.7)
