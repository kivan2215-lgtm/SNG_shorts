"""Reference prosody only. Run with the V4 /torch environment."""
from pathlib import Path
from math import gcd
import json,re
import numpy as np
import torch
import soundfile as sf
import torchaudio
from scipy.signal import resample_poly
from transformers import Wav2Vec2ForCTC

ROOT=Path(__file__).resolve().parent
WORK=ROOT/'stress_work'
WORK.mkdir(exist_ok=True)
def ids(tokens,model,vocab,path):
 x,sr=sf.read(path,dtype='float32');g=gcd(sr,16000);x=resample_poly(x,16000//g,sr//g)
 charline='|'.join(w.replace('ё','е') for w in tokens)
 target=torch.tensor([[vocab[ch] for ch in charline]])
 with torch.inference_mode():out=model(torch.tensor(((x-x.mean())/(x.std()+1e-7)),dtype=torch.float32)[None,:]).logits.log_softmax(-1)
 path,sc=torchaudio.functional.forced_align(out,target,blank=0)
 spans=torchaudio.functional.merge_tokens(path[0],sc[0])
 if len(spans)!=len(charline):raise RuntimeError(charline)
 letters=[.01+.01*(s.start+s.end) for s in spans]
 starts=[];n=0
 for word in tokens:starts.append(letters[n:n+len(word)]);n+=len(word)+1
 return starts

# All polysyllabic words are lexically marked in their context. Production source
# and displayed subtitles retain standard Russian spelling.
if __name__=='__main__':
 torch.set_num_threads(1)
 base=Path('/workspace/jet_stress')
 synth=torch.package.PackageImporter(str(base/'v4_ru.pt')).load_pickle('tts_models','model')
 model=Wav2Vec2ForCTC.from_pretrained(base/'ctc').eval();v=json.loads((base/'ctc/vocab.json').read_text())
 lex=json.loads((ROOT/'proncheck/stress_dictionary.json').read_text())
 guides={}
 for i,group in enumerate(sum(json.loads((ROOT/'voice_plan.json').read_text()),[])):
  words=re.findall('[а-яё]+',group.lower().replace('-',''))
  marked=[lex.get(w,w) for w in words]
  t=' '.join(marked)+'.'
  p=WORK/f'ref{i}.wav';y=synth.apply_tts(text=t,speaker='aidar',sample_rate=24000)
  sf.write(p,y,24000);pos=ids(words,model,v,p)
  for j,w in enumerate(words):
   if '+' not in marked[j]:continue
   guides.setdefault(w,{'word':w,'stressed':marked[j].index('+'),'file':p.name,'letters':pos[j],
                         'words':words,'positions':pos})
 (WORK/'guides.json').write_text(json.dumps(guides,ensure_ascii=False))
 print(len(guides),'unique stressed wordforms.')
