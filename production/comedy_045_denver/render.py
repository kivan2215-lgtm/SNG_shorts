import json,math,subprocess,random
from pathlib import Path
from PIL import Image,ImageOps,ImageDraw,ImageFont
import numpy as np
from scipy.io import wavfile
W,H=540,960
fonts='/usr/share/fonts/truetype/dejavu/'
def font(n,b=True):return ImageFont.truetype(fonts+('DejaVuSansCondensed-Bold.ttf' if b else 'DejaVuSerif.ttf'),n)
blocks=json.load(open('ru.json')); audio=[];plan=[]
for i,b in enumerate(blocks):
 sr,a=wavfile.read(f'ru{i}.wav');start=sum(map(len,audio))/sr
 audio+=[a,np.zeros(int(sr*.12),'int16')]; words=b['script'];cs=[];j=0
 for phrase in Path('phrases.txt').read_text().splitlines()[i].split('|'):
  cs.append((b['times'][j],phrase));j+=len(phrase.split())
 assert j==len(words)
 plan.append((start,i,cs,len(a)/sr))
a=np.concatenate(audio);bed=np.zeros(len(a))
for idx,bt in enumerate(np.arange(.09,plan[-1][0],.335)):
 start=round(bt*sr);count=min(round(.31*sr),len(a)-start)
 if count<=0:continue
 u=np.arange(count)/sr;freq=([130.81,0,196,233.08,146.83,0,220,174.61][idx%8])
 bed[start:start+count]+=np.sin(2*np.pi*freq*u)*(1-np.exp(-u*150))*np.exp(-u*12)*375
wavfile.write('mix.wav',sr,np.clip(a.astype(float)+bed,-32767,32767).astype('int16'));fps=30
p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','540x960','-r','30','-i','-','-i','mix.wav','-vf','scale=1080:1920:flags=lanczos','-af','loudnorm=I=-16:TP=-1.5','-c:v','libx264','-threads','3','-preset','veryfast','-crf','20','-pix_fmt','yuv420p','-c:a','aac','-movflags','+faststart','SNG_045_DENVER_RU.mp4'],stdin=subprocess.PIPE)
from functools import lru_cache
font=lru_cache(None)(font)
panels=[]
for file in sorted(Path('.').glob('sheet*.jpg')):
 sheet=Image.open(file);w,h=sheet.size
 for rr in range(2):
  for cc in range(2):
   panels.append(sheet.crop((cc*w//2+3,rr*h//2+3,(cc+1)*w//2-3,(rr+1)*h//2-3)))
layout=[
 [('',0),('конечно',12),('пин-код',1)],
 [('',2),('куда',13),('бар',3),('пятницу',4),('даже',7)],
 [('',5),('выпивку',6),('прикинь',13),('пить',5),('суки',4)],
 [('',8),('совесть',7),('поехали',10),('сняли',9),('без',11)],
 [('',0),('бухать',14),('сиськи',10),('гроб',11)],
 [('',15),('пин-код',16)]
]
plates=[ImageOps.fit(q,(540,960),centering=(.5,.5)) for q in panels]
fade=Image.fromarray(np.tile(np.clip((np.arange(960)-540)*.53,0,186).astype(np.uint8)[:,None],(1,540)))
for f in range(round(len(a)/sr*fps)):
 t=f/fps;s,i,cs,dur=next(row for row in reversed(plan) if row[0]<=t);v=t-s
 words=blocks[i]['script'];times=blocks[i]['times']
 for anchor,idx in layout[i]:
  first=next(j for j,w in enumerate(words) if not anchor or w.strip('?!.,—').lower()==anchor)
  if v>=times[first] or not anchor:k=idx;elapsed=v-times[first]
 if k==16:
  im=plates[15].point(lambda c:int(c*.34));d=ImageDraw.Draw(im)
  d.rounded_rectangle((67,210,473,551),radius=32,fill='#162b36',outline='#558b8c',width=2)
  d.text((270,285),'Новый ПИН-код',font=font(36),fill='white',anchor='mm')
  for j in range(4):
   x=171+j*66
   d.ellipse((x-13,372,x+13,398),fill='#6be7b0' if elapsed>.10+.13*j else '#3e555c')
  if elapsed>.8:d.text((270,480),'ПИН-код изменён',font=font(25),anchor='mm',fill='#6be7b0')
 else:
  im=plates[k].copy()
  if k==9 and elapsed>.42:
   d=ImageDraw.Draw(im);top=int(590+28*math.exp(-8*(elapsed-.42)))
   d.rounded_rectangle((75,top,456,top+75),radius=16,fill='#182929')
   d.text((266,top+37),'Снятие     −400 $',font=font(32),fill='#fff4db',anchor='mm')
 im.paste((8,9,15),(0,0,540,960),fade)
 d=ImageDraw.Draw(im)
 def label(x,y,txt,n,col):
  d.text((x,y),txt,font=font(n),fill=col,anchor='mm',stroke_width=4,stroke_fill='#1a161a')
 cap=next((q for tm,q in reversed(cs) if tm<=v),cs[0][1]);lines=['']
 for word in cap.split():
  val=(lines[-1]+' '+word).strip()
  if d.textlength(val,font=font(37))>466 and lines[-1]:lines.append(word)
  else:lines[-1]=val
 for j,line in enumerate(lines):label(260,729+46*j,line,37,'#ffdb88' if j==0 else '#fff3df')

 p.stdin.write(im.tobytes())
p.stdin.close();assert p.wait()==0
