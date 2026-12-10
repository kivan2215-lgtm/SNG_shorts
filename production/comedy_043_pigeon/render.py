import json,math,subprocess,random
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import numpy as np
from scipy.io import wavfile
W,H=540,960
fonts='/usr/share/fonts/truetype/dejavu/'
def font(n,b=True):return ImageFont.truetype(fonts+('DejaVuSansCondensed-Bold.ttf' if b else 'DejaVuSerif.ttf'),n)
def painting(style,seed):
 r=random.Random(seed);im=Image.new('RGB',(196,226),'#86aeb1' if not style else '#e3aa58');d=ImageDraw.Draw(im)
 if not style:
  for i in range(1600):
   x,y=r.randrange(196),r.randrange(226);pal=(['#a6c2be','#c7c8ae','#719ba2','#b8caca'] if y<90 else ['#74927e','#586e78','#879e8d','#d1a6a4','#b7b083'])
   d.ellipse((x,y,x+r.randrange(4,20),y+4),fill=r.choice(pal))
 else:
  for i in range(14):
   d.polygon([(r.randrange(196),r.randrange(226)) for j in range(3)],fill=r.choice(['#ecbd74','#314d56','#a85745','#df977c','#f4d6ac']),outline='#40383d',width=2)
  for x,y in [(75,88),(122,111)]:d.ellipse((x-10,y-4,x+10,y+4),fill='ivory');d.ellipse((x-3,y-3,x+3,y+3),fill='black')
 return im
pics=[[painting(j,i*17+j) for j in range(2)] for i in range(4)]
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
p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','540x960','-r','30','-i','-','-i','mix.wav','-vf','scale=1080:1920:flags=lanczos','-af','loudnorm=I=-16:TP=-1.5','-c:v','libx264','-threads','3','-preset','veryfast','-crf','20','-pix_fmt','yuv420p','-c:a','aac','-movflags','+faststart','SNG_043_PIGEON_RU.mp4'],stdin=subprocess.PIPE)
from functools import lru_cache
font=lru_cache(None)(font)
for f in range(round(len(a)/sr*fps)):
 t=f/fps;s,i,cs,dur=next(row for row in reversed(plan) if row[0]<=t);v=t-s;phase=v/dur
 im=Image.new('RGB',(W,H),'#142827');d=ImageDraw.Draw(im)
 def label(x,y,txt,n,col='#fff1d1'):d.text((x,y),txt,font=font(n),fill=col,anchor='mm')
 d.rectangle((0,0,W,125),fill='#203d38');label(270,85,['ГОЛУБЬ В ГАЛЕРЕЕ','ЭКСПЕРИМЕНТ · 1995','НОВЫЕ КАРТИНЫ','МНЕНИЕ ЭКСПЕРТА','ШНОБЕЛЕВСКАЯ ПРЕМИЯ'][i],26)
 pair=pics[(i+int(i==2 and phase>.49))%4]
 for j,x in enumerate([44,300]):
  y=220+int(5*math.sin(t*1.8+j));d.rectangle((x-8,y-8,x+203,y+233),fill='#c49a59');im.paste(pair[j],(x,y));label(x+98,y+258,['МОНЕ','ПИКАССО'][j],22)
 d.rectangle((0,622,W,960),fill='#233f3b')
 x=int(100+310*(.5+.5*math.sin(t*1.6)));y=575+int(4*math.cos(t*7))
 for dx in [-10,15]:d.line((x+dx,y+32,x+dx-2,623,x+dx+9,623),fill='#e49685',width=4)
 d.polygon([(x-36,y+10),(x-94,y+22),(x-49,y-9)],fill='#748298');d.ellipse((x-56,y-30,x+37,y+38),fill='#a2acb5');d.ellipse((x-48,y-10,x+8,y+21),fill='#68778a');d.ellipse((x+2,y-49,x+45,y-1),fill='#648e87');d.ellipse((x+9,y-63,x+51,y-25),fill='#9daab7');d.ellipse((x+35,y-52,x+43,y-44),fill='#efa450');d.ellipse((x+38,y-50,x+42,y-46),fill='#182729');d.polygon([(x+47,y-45),(x+66,y-38),(x+46,y-36)],fill='#dabf9a')
 if i==0 and phase>.49:
  d.rectangle((0,170,W,497),fill='#142827')
  d.rounded_rectangle((49,313,488,415),35,fill='#bd6952');d.polygon([(114,318),(169,251),(335,251),(406,318)],fill='#bd6952')
  d.polygon([(143,308),(182,267),(250,267),(250,308)],fill='#adcac6');d.polygon([(264,267),(330,267),(374,308),(264,308)],fill='#adcac6')
  for xx in (140,408):d.ellipse((xx-31,383,xx+31,445),fill='#101c21');d.ellipse((xx-15,399,xx+15,429),fill='#927e69')
  yy=min(307,170+int((phase-.49)*650))
  d.ellipse((281,yy-8,304,yy+4),fill='ivory');label(270,472,'ХОЛСТ · ЛАК · МЕТАЛЛ',21)
 if i==1 and phase>.4:
  for z in range(12):
   xx=54+z*40;yy=647-int(18*abs(math.sin(t*5+z)));d.ellipse((xx,yy,xx+7,yy+4),fill='#eeb853')
 if i==2 and phase>.47:
  d.rounded_rectangle((157,145,383,192),13,fill='#d3b17d');label(270,168,'НОВАЯ ПАРА',22,'#142827')
 if i==3 and phase>.44:
  d.rectangle((0,155,W,496),fill='#142827');label(270,204,'ШКАЛА ТВОЕГО ДЯДИ',28)
  for jj,(txt,c) in enumerate([('Красиво','#78a399'),('Сколько, блядь?!','#d28e76')]):
   yy=266+jj*105;d.rounded_rectangle((65,yy,475,yy+74),15,fill=c);label(270,yy+37,txt,31,'#172c2a')
 if i==4:
  d.rectangle((0,145,W,497),fill='#142827')
  if phase<.52:
   for xx in [190,350]:d.ellipse((xx-45,222,xx+45,303),outline='#d3a65a',width=9)
   d.pieslice((172,155,368,362),0,180,fill='#e1bb75');d.rectangle((260,303,280,369),fill='#e1bb75');d.rounded_rectangle((212,362,328,381),6,fill='#c79b58');label(270,442,'УЧЁНЫМ — ПРЕМИЮ',26)
  else:
   d.polygon([(202,412),(221,305),(321,305),(340,412)],fill='#849c98');d.ellipse((241,241,297,312),fill='#9eb1aa');d.rectangle((175,414,369,447),fill='#77908e');d.rectangle((147,449,395,469),fill='#627d79')
   if phase>.77:d.ellipse((254,242,277,250),fill='ivory');d.line((275,245,279,261),fill='ivory',width=4)
 cap=next((q for tm,q in reversed(cs) if tm<=v),cs[0][1]);lines=['']
 for word in cap.split():
  val=(lines[-1]+' '+word).strip()
  if d.textlength(val,font=font(37))>466 and lines[-1]:lines.append(word)
  else:lines[-1]=val
 for j,line in enumerate(lines):label(260,729+46*j,line,37,'#ffdb88' if j==0 else '#fff3df')
 d.rectangle((42,871,42+int(456*t/(len(a)/sr)),874),fill='#d3b17d')
 p.stdin.write(im.tobytes())
p.stdin.close();assert p.wait()==0
