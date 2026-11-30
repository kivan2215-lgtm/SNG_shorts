"""Render continuous, manually phrased performance takes with the series V4 reference."""
from pathlib import Path
import json, os, time, re
import numpy as np
import soundfile as sf
import torch
from qwen_tts import Qwen3TTSModel

ROOT = Path(__file__).resolve().parent
REFERENCE = Path('/workspace/voice_sample/v4')
torch.set_num_threads(3)
torch.manual_seed(273)
model=Qwen3TTSModel.from_pretrained(str(REFERENCE/'model'),device_map='cpu',dtype=torch.bfloat16,attn_implementation='sdpa')
prompt=model.create_voice_clone_prompt(ref_audio=sf.read(REFERENCE/'ref.wav',dtype='float32'),
    ref_text='НАСА отправило аппарат к Марсу и потеряло его из-за единиц измерения. Не пришельцы, не чёрная дыра, а ёбаная путаница в числах.')
def render(text):
    samples,sr=model.generate_voice_clone(text=text.replace('\u0301',''),language='Russian',voice_clone_prompt=prompt,
        max_new_tokens=max(90,20*len(text.split())),temperature=.65,top_p=.88)
    wave=np.asarray(samples[0]).copy()
    edges=np.flatnonzero(np.abs(wave)>.008)
    if edges.size:
        wave=wave[max(0,edges[0]-1100):edges[-1]+1600]
    n=min(140,len(wave));wave[:n]*=np.linspace(0,1,n);wave[-n:]*=np.linspace(1,0,n)
    return wave,sr
def write(path,x,sr):
    tmp=path.with_suffix('.part.wav');sf.write(tmp,x,sr);tmp.replace(path)
while not (ROOT/'voice_plan.json').is_file() or not (ROOT/'takes'/'record').is_file():time.sleep(.4)
groups=json.loads((ROOT/'voice_plan.json').read_text());assert len(groups)==6
for i,items in enumerate(groups):
    folder=ROOT/'takes'/f'b{i}';folder.mkdir(exist_ok=True,parents=True)
    (folder/'text.json').write_text(json.dumps(items,ensure_ascii=False))
    for j,part in enumerate(items):
        path=folder/f'line{j}.wav'
        if not path.exists():
            x,sr=render(part);write(path,x,sr)
            print(i,j,round(len(x)/sr,2),part,flush=True)
    audio=[]
    for j,part in enumerate(items):
        x,sr=sf.read(folder/f'line{j}.wav',dtype='float32')
        if j:
            # The decoder keeps the prosody inside each group. Join only at its phrase boundary.
            previous=items[j-1].rstrip()
            gap=.045 if previous.endswith((',', '—', ':')) else .070
            audio.append(np.zeros(round(gap*sr)))
        audio.append(x)
    write(ROOT/'dry'/f'ru{i}.wav',np.concatenate(audio),sr)
print('First complete pass; warm for any retakes.',flush=True)
# Retake requests are whole clauses; no more than one target phrase per file.
while not (ROOT/'takes'/'finished').exists():
    for req in sorted((ROOT/'takes').glob('retry*.json')):
        out=req.with_suffix('.wav')
        if out.exists():continue
        payload=json.loads(req.read_text())
        torch.manual_seed(payload['seed'])
        x,sr=render(payload['text']);write(out,x,sr)
        print('retake',req.name,round(len(x)/sr,2),flush=True)
    time.sleep(.35)
