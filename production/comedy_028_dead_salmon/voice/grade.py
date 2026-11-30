"""Independent acoustic alignment and broad stress checks on each performance take."""
from pathlib import Path
import json,re,sys,time
root=Path(__file__).resolve().parents[1]
sys.path.extend([str(root),str(root/'proncheck'),'/workspace/SNG_shorts/.venv/lib/python3.12/site-packages'])
import numpy as np
from scipy.io import wavfile
from voice_accent import find_nuclei,prominence,clean
from listen_qc import ctc
while not (root/'stress_work/guides.json').exists():time.sleep(.5)
gui=json.loads((root/'stress_work/guides.json').read_text())
ref=[b.split() for b in (root/'ru.txt').read_text().strip().split('\n\n')]
records={}
while True:
    for p in sorted((root/'takes').glob('*.wav')):
        if p.name in records or p.name.endswith('.part.wav'):continue
        if p.name.startswith('b'):words=ref[int(p.stem[1:])]
        else:
            data=json.loads(p.with_suffix('.json').read_text())
            words=data.get('canonical',data['text']).split()
        sr,x=wavfile.read(p);x=x.astype(float)/32768
        raw=[clean(t) for t in words]
        spans,heard=ctc(x,sr,raw);measure={}
        for i,(w,a) in enumerate(zip(raw,spans)):
            if w not in gui:continue
            start=max(0,round((a[0]-.12)*sr));end=min(len(x),round((a[-1]+.13)*sr))
            n=find_nuclei(w,np.array(a)-start/sr,x[start:end],sr);db,hz,d=prominence(n,gui[w]['stressed'])
            measure[f'{i}:{w}']=[round(db,2),round(hz,2),round(2**d,2)]
        records[p.name]=dict(ctc=heard,stress_db_pitch_duration=measure,positions=spans)
        (root/'proncheck/takes_grade.json').write_text(json.dumps(records,ensure_ascii=False))
        print(p.name,heard,flush=True)
    if (root/'takes/done').exists():break
    time.sleep(.7)
