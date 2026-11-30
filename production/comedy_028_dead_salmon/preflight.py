from pathlib import Path
import sys,json,re
from shots import RU,EN
from visuals import ASSETS
from PIL import Image
lang=sys.argv[1]
plan=RU if lang=='ru' else EN
tok=lambda x:re.sub(r'[^\w]+','',x.lower()).replace('ё','е')
groups=Path(lang+'.txt').read_text().strip().split('\n\n')
caps=Path(lang+'_phrases.txt').read_text().strip().split('\n\n')
a=json.loads(Path(lang+'.json').read_text())
for i,(script,phs,cuts,b) in enumerate(zip(groups,caps,plan,a,strict=True)):
 assert b['script']==script.split(),(i,'overlaps script')
 assert phs.replace('|',' ').split()==b['script']
 assert all(2<=len(g.split())<=5 for g in phs.split('|'))
 assert len(b['times'])==len(b['script'])+1
 keys=[]
 for anchor,shot in cuts:
  parts=list(map(tok,anchor.split()));words=list(map(tok,b['script']))
  loc=next(j for j in range(len(words)) if words[j:j+len(parts)]==parts)
  assert not keys or loc>keys[-1]
  keys.append(loc)
  if shot in ASSETS:
   file=Path(ASSETS[shot]+'.jpg');assert file.exists(),file
   with Image.open(file) as im: im.verify()
print(lang,'checked all 6 voice blocks, captions and picture cues')
