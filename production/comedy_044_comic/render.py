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
 while j<len(words):
  k=min(len(words),j+4)
  for z in range(j+2,k+1):
   if words[z-1][-1] in '.?!':k=z;break
  if len(words)-k==1:k+=1
  cs.append((b['times'][j],' '.join(words[j:k])));j=k
 plan.append((start,i,cs,len(a)/sr))
a=np.concatenate(audio);bed=np.zeros(len(a))
for idx,bt in enumerate(np.arange(.09,len(a)/sr,.355)):
 start=round(bt*sr);count=min(round(.31*sr),len(a)-start)
 if count<=0:continue
 u=np.arange(count)/sr;freq=([130.81,0,196,233.08,146.83,0,220,174.61][idx%8])
 bed[start:start+count]+=np.sin(2*np.pi*freq*u)*(1-np.exp(-u*150))*np.exp(-u*12)*235
wavfile.write('mix.wav',sr,np.clip(a.astype(float)+bed,-32767,32767).astype('int16'));fps=30
p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','540x960','-r','30','-i','-','-i','mix.wav','-vf','scale=1080:1920:flags=lanczos','-af','loudnorm=I=-16:TP=-1.5','-c:v','libx264','-threads','3','-preset','veryfast','-crf','20','-pix_fmt','yuv420p','-c:a','aac','-movflags','+faststart','SNG_044_COMIC_RU.mp4'],stdin=subprocess.PIPE)
from functools import lru_cache
font=lru_cache(None)(font)
panels=[]
for file in ('sheetA.jpg','sheetB.jpg'):
 sheet=Image.open(file);w,h=sheet.size
 for rr in range(2):
  for cc in range(3):
   panels.append(sheet.crop((cc*w//3+3,rr*h//2+3,(cc+1)*w//3-3,(rr+1)*h//2-3)))
small=[ImageOps.fit(x,(540,301),centering=(.5,.58)).point(lambda p:int(p*.55)) for x in panels]
layout=[[('',0,10),('книгу',6,0),('мужика',0,6)],[('',1,3),('подмешать',8,2),('квартира',7,1),('лягу',3,8)],[('',3,1),('прах',8,3),('автор',2,8),('закройте',9,2)],[('',4,3),('полка',4,0),('серёге',10,4),('мудак',6,10)],[('',11,10),('кружку',5,11),('человек',3,5),('ебало',5,6)]]
for f in range(round(len(a)/sr*fps)):
 t=f/fps;s,i,cs,dur=next(row for row in reversed(plan) if row[0]<=t);v=t-s;phase=v/dur
 rows=blocks[i];words=rows['script'];times=rows['times']
 chosen=0
 for index,(anchor,k,h) in enumerate(layout[i]):
  token=next((j for j,w in enumerate(words) if w.strip('?!.,—').lower()==anchor),0)
  if v>=times[token] or index==0: chosen=index
 _,k,h=layout[i][chosen]
 im=Image.new('RGB',(W,H),'#201d22')
 center=0.5+0.04*math.sin(v*.55)
 main=ImageOps.fit(panels[k],(540,653),method=Image.Resampling.BICUBIC,centering=(center,.45));im.paste(main,(0,0))
 im.paste(small[h],(0,659))
 d=ImageDraw.Draw(im)
 d.line((0,653,539,653),fill='#f9d8a7',width=5)
 def label(x,y,txt,n,col):
  d.text((x,y),txt,font=font(n),fill=col,anchor='mm',stroke_width=4,stroke_fill='#1a161a')
 cap=next((q for tm,q in reversed(cs) if tm<=v),cs[0][1]);lines=['']
 for word in cap.split():
  val=(lines[-1]+' '+word).strip()
  if d.textlength(val,font=font(37))>466 and lines[-1]:lines.append(word)
  else:lines[-1]=val
 for j,line in enumerate(lines):label(260,729+46*j,line,37,'#ffdb88' if j==0 else '#fff3df')
 d.rectangle((42,871,42+int(456*t/(len(a)/sr)),874),fill='#d3b17d')
 p.stdin.write(im.tobytes())
p.stdin.close();assert p.wait()==0
