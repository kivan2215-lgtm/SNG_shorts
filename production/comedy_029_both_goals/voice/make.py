import json,sys,time
from pathlib import Path
import soundfile as sf
import numpy as np
import torch
from qwen_tts import Qwen3TTSModel
torch.set_num_threads(3)
root=Path(__file__).resolve().parent.parent
preset=Path('/workspace/voice_sample/v4')
m=Qwen3TTSModel.from_pretrained(str(preset/'model'),device_map='cpu',dtype=torch.bfloat16,attn_implementation='sdpa')
ref=m.create_voice_clone_prompt(ref_audio=sf.read(preset/'ref.wav',dtype='float32'),ref_text='НАСА отправило аппарат к Марсу и потеряло его из-за единиц измерения. Не пришельцы, не чёрная дыра, а ёбаная путаница в числах.')
def make(p,text,seed):
 torch.manual_seed(seed)
 a,sr=m.generate_voice_clone(text=text,language='Russian',voice_clone_prompt=ref,max_new_tokens=max(160,14*len(text.split())),temperature=.56,top_p=.86)
 x=np.asarray(a[0]).copy();i=np.where(abs(x)>.006)[0]
 if len(i):x=x[max(0,i[0]-1200):min(len(x),i[-1]+1900)]
 n=min(96,len(x));x[:n]*=np.linspace(0,1,n);x[-n:]*=np.linspace(1,0,n)
 tmp=p.with_suffix('.part.wav');sf.write(tmp,x,sr);tmp.replace(p)
 print(p.name,round(len(x)/sr,2),flush=True)
scripts=(root/'ru.txt').read_text().strip().split('\n\n')
for i,(script,seed) in enumerate(zip(scripts,(455,127,455,723,455,127),strict=True)):
 p=root/'takes'/f'b{i}.wav'
 if not p.exists():make(p,script,seed)
while not (root/'takes/done').exists():
 for req in sorted((root/'takes').glob('retry*.json')):
  p=req.with_suffix('.wav')
  if not p.exists():
   data=json.loads(req.read_text());make(p,data['text'],data['seed'])
 time.sleep(.4)
