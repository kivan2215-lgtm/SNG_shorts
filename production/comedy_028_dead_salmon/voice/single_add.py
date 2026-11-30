from pathlib import Path
import json,time,numpy as np,soundfile as sf,torch
from qwen_tts import Qwen3TTSModel
root=Path(__file__).resolve().parents[1];out=root/'takes'
ref=Path('/workspace/voice_sample/v4')
torch.set_num_threads(1)
model=Qwen3TTSModel.from_pretrained(str(ref/'model'),device_map='cpu',dtype=torch.bfloat16,attn_implementation='sdpa')
prompt=model.create_voice_clone_prompt(ref_audio=sf.read(ref/'ref.wav',dtype='float32'),ref_text='НАСА отправило аппарат к Марсу и потеряло его из-за единиц измерения. Не пришельцы, не чёрная дыра, а ёбаная путаница в числах.')
def make(dest,text,seed):
    torch.manual_seed(seed)
    samples,sr=model.generate_voice_clone(text=text,language='Russian',voice_clone_prompt=prompt,temperature=.56,top_p=.86,max_new_tokens=107)
    x=np.asarray(samples[0]).copy();q=np.flatnonzero(np.abs(x)>.006)
    if q.size:x=x[max(0,q[0]-1000):q[-1]+1600]
    n=min(120,len(x));x[:n]*=np.linspace(0,1,n);x[-n:]*=np.linspace(1,0,n)
    p=dest.with_suffix('.part.wav');sf.write(p,x,sr);p.replace(dest);print(dest.name,round(len(x)/sr,3),flush=True)

d=json.loads((out/'insert3.json').read_text());make(out/'insert3.wav',d['text'],d['seed'])
