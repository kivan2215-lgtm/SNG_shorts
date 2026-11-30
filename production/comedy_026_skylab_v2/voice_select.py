"""Apply independently checked alternate performances and join whole phrases."""
import json
from pathlib import Path
import numpy as np
import soundfile as sf

takes=Path('takes')
select=Path('proncheck/selection.json')
choice=json.loads(select.read_text()) if select.exists() else {}
plan=json.loads(Path('voice_plan.json').read_text())
for i,group in enumerate(plan):
    blocks=[]
    for j,phrase in enumerate(group):
        p=choice.get(f'{i}.{j}',f'takes/b{i}/line{j}.wav')
        paths=p if isinstance(p,list) else [p]
        for k,item in enumerate(paths):
            if j or k:blocks.append(np.zeros(round(.055*24000),dtype=np.float32))
            x,sr=sf.read(item,dtype='float32')
            assert sr==24000
            blocks.append(x)
    tmp=Path(f'dry/ru{i}.part.wav')
    sf.write(tmp,np.concatenate(blocks),24000)
    tmp.replace(f'dry/ru{i}.wav')
