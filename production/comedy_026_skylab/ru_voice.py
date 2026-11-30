"""Russian comedy narrator. Generate continuous phrase takes from the approved V4 reference."""
import json, os, re, sys, time
from pathlib import Path
import numpy as np
import soundfile as sf
import torch
from qwen_tts import Qwen3TTSModel

root=Path('/workspace/voice_sample/v4')
torch.set_num_threads(int(os.getenv('NARRATOR_THREADS',3)))
torch.manual_seed(int(os.getenv('NARRATOR_SEED',72)))
m=Qwen3TTSModel.from_pretrained(str(root/'model'),device_map='cpu',dtype=torch.bfloat16,attn_implementation='sdpa')
ref=m.create_voice_clone_prompt(ref_audio=sf.read(root/'ref.wav',dtype='float32'),
    ref_text='НАСА отправило аппарат к Марсу и потеряло его из-за единиц измерения. Не пришельцы, не чёрная дыра, а ёбаная путаница в числах.')
p=Path('spoken.txt')
while not p.exists():time.sleep(.5)
paragraphs=p.read_text().strip().split('\n\n')
if len(paragraphs)!=6:
    raise SystemExit('Expected six paragraphs')

def prepare(text):
    # Native script, no synthetic accents: the clone can pronounce a combining mark as an extra vowel.
    text=text.replace('\u0301','')
    sentences=re.split(r'(?<=[.!?])\s+',text)
    chunks=[]
    for sentence in sentences:
        if not sentence:continue
        if chunks and (len(chunks[-1].split())<4 or len(sentence.split())<3):
            chunks[-1]+=' '+sentence
        else:
            chunks.append(sentence)
    return chunks

def synth(part):
    w,s=m.generate_voice_clone(text=part,language='Russian',voice_clone_prompt=ref,
        max_new_tokens=max(70,19*len(part.split())),temperature=.66,top_p=.9)
    a=np.array(w[0],copy=True)
    nz=np.flatnonzero(abs(a)>.011)
    if nz.size:a=a[max(0,nz[0]-1150):nz[-1]+1550]
    ramp=min(120,len(a))
    if ramp:a[:ramp]*=np.linspace(0,1,ramp);a[-ramp:]*=np.linspace(1,0,ramp)
    return a,s

def write_wav(path,a,s):
    temp=path.with_suffix('.partial.wav');sf.write(temp,a,s);temp.replace(path)
only=os.getenv('NARRATOR_TARGET'); replace_text=os.getenv('NARRATOR_TEXT')
for i,paragraph in enumerate(paragraphs):
    chunks=prepare(paragraph)
    tk=Path(f'takes/b{i}');tk.mkdir(parents=True,exist_ok=True)
    (tk/'text.json').write_text(json.dumps(chunks,ensure_ascii=False,indent=2))
    for j,part in enumerate(chunks):
        dst=tk/f'line{j}.wav'
        if only:
            if only!=f'{i}:{j}':continue
            dst=tk/f'line{j}.alt.wav'
        elif dst.exists():continue
        a,s=synth(replace_text or part)
        write_wav(dst,a,s)
        print(i,j,round(len(a)/s,2),replace_text or part,flush=True)
    if only:continue
    tracks=[]
    for j,part in enumerate(chunks):
        a,s=sf.read(tk/f'line{j}.wav',dtype='float32')
        tracks.extend([a,np.zeros(round(.079*s))])
    write_wav(Path(f'dry/ru{i}.wav'),np.concatenate(tracks),s)
    print('block',i,'done',flush=True)
