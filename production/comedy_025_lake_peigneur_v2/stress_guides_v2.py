"""Expand Silero references using the current script and the reviewed lexical forms."""
from stress_guides import ROOT,WORK,ids
from pathlib import Path
from transformers import Wav2Vec2ForCTC
import torch,soundfile as sf,json,re,hashlib,sys
def main():
 torch.set_num_threads(1)
 mdir=Path('/workspace/jet_stress')
 m=torch.package.PackageImporter(str(mdir/'v4_ru.pt')).load_pickle('tts_models','model')
 align=Wav2Vec2ForCTC.from_pretrained(mdir/'ctc').eval();v=json.loads((mdir/'ctc/vocab.json').read_text())
 ref=json.loads((WORK/'guides.json').read_text())
 accented={}
 for marked in (ROOT/'proncheck/lexicon.txt').read_text().split():
  if len(marked)!=len(re.findall('[а-яёА-ЯЁ-]',marked)):continue
  key=marked.lower()
  stress=next((i for i,c in enumerate(marked) if c in 'АЕЁИОУЫЭЮЯ'),None)
  if stress is not None:accented[key]=key[:stress]+'+'+key[stress:]
 out={}
 for i,line in enumerate(re.split(r'(?<=[.!?])\s+',(ROOT/'ru.txt').read_text().lower().strip())):
  plain=re.findall('[а-яё]+',line)
  if not any(w in accented for w in plain):continue
  if '--missing-only' in sys.argv and not any(w in accented and w not in ref for w in plain):continue
  phrase=re.sub(r'[а-яё]+',lambda m:accented.get(m[0],m[0]),line)
  token=hashlib.sha256(phrase.encode()).hexdigest()[:10]
  p=WORK/f'v2_reference_{i:02d}_{token}.wav'
  y=m.apply_tts(text=phrase,speaker='aidar',sample_rate=24000);sf.write(p,y,24000)
  pos=ids(plain,align,v,p)
  for j,w in enumerate(plain):
   if w not in accented:continue
   idx=accented[w].index('+')
   record=dict(word=w,stressed=idx,file=p.name,letters=pos[j],left=pos[j-1][-1] if j else 0.,
    right=pos[j+1][0] if j+1<len(plain) else len(y)/24000,phrase=phrase,words=plain,positions=pos)
   out.setdefault(w,record)
 ref.update(out);tmp=WORK/'all_guides.tmp';tmp.write_text(json.dumps(ref,ensure_ascii=False));tmp.replace(WORK/'guides.json')
 print('Available:',len(ref),'guided words')
if __name__=='__main__':main()
