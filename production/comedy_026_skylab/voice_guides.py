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

# Each guide is a lexical reading inside the relevant phrase. The guide speaker is
# only an independent acoustic reference and is never mixed into the final narration.
PHRASES=[
    'Кто умудр+ился в+ыбросить косм+ическую ст+анцию м+имо +урны?',
    'Австрал+ийцы нашл+и хоз+яина.',
    'Ск+олько с мудак+а взять.',
    'Был+а ст+анция Скайл+эб.',
    'Когд+а съезж+аешь, хоз+яину оставл+яют ключ+и.',
    'Ст+анция развал+илась над Инд+ийским оке+аном.',
    'Обл+омки долет+ели до Австр+алии.',
    'М+усор переж+ил вход в атмосф+еру.',
    'В+ыписали Н+аса штраф.',
    'Чет+ыреста д+олларов за м+усор.',
    'Предст+авь лиц+о дв+орника.',
    'У нег+о сов+ок.',
    'Как+ой сторон+ой поддев+ать косм+ическую ст+анцию?',
    'Через три м+есяца штраф спис+али.',
    'Недост+аточно опл+аченной.',
    'Радиовед+ущий собр+ал д+еньги со сл+ушателей.',
    'И заплат+ил за Н+аса.',
    'Оху+енное р+адио по за+явкам.',
    'Друг+ой ск+инулся на в+ывоз к+осмоса.',
]
# In Russian ASR the first vowel in «Скайлэб» represents the stressed /aɪ/.
PHRASES=[p.replace('Скайл+эб','Ск+айлэб') for p in PHRASES]
if __name__=='__main__':
 torch.set_num_threads(1)
 base=Path('/workspace/jet_stress')
 synth=torch.package.PackageImporter(str(base/'v4_ru.pt')).load_pickle('tts_models','model')
 model=Wav2Vec2ForCTC.from_pretrained(base/'ctc').eval();v=json.loads((base/'ctc/vocab.json').read_text())
 guides={}
 for i,phrase in enumerate(PHRASES):
  marked=re.findall(r'[а-яё+]+',phrase.lower())
  plain=[w.replace('+','') for w in marked]
  p=WORK/f'ref{i}.wav'
  y=synth.apply_tts(text=phrase.lower(),speaker='aidar',sample_rate=24000)
  sf.write(p,y,24000);pos=ids(plain,model,v,p)
  for j,w in enumerate(marked):
   if '+' not in w:continue
   key=plain[j]
   guides[key]={'word':key,'stressed':w.index('+'),'file':p.name,'letters':pos[j],'words':plain,'positions':pos}
 (WORK/'guides.json').write_text(json.dumps(guides,ensure_ascii=False))
 print(len(guides),'words in',len(PHRASES),'guide phrases')
