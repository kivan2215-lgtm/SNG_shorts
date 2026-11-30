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

a=json.loads((ROOT/'voice_plan.json').read_text())
for i,j,seed in [(1,2,381),(3,1,491),(4,2,543),(3,1,295),(1,2,61),(4,2,185)]:
    torch.manual_seed(seed)
    path=ROOT/'newer'/f'b{i}_{j}_{seed}.wav'
    if path.exists():continue
    w,sr=render(a[i][j]);write(path,w,sr);print(path,round(len(w)/sr,2),flush=True)
