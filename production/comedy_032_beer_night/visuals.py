"""Ballpark programme plates and animated explanations, all at a locked camera position."""
from PIL import Image,ImageDraw,ImageFont,ImageOps
from functools import lru_cache
import numpy as np,math
from pathlib import Path
root=Path(__file__).parent
W,H=720,1280
cream='#F5E0B1';dark='#153D36';red='#AC362F';gold='#FFD067'
@lru_cache(120)
def font(size,bold=True):
 return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/'+('DejaVuSansCondensed-Bold.ttf' if bold else 'DejaVuSerif.ttf'),size)
def label(d,p,s,n,c=cream,anchor='mm',bold=True):
 d.text(p,s,font=font(n,bold),fill=c,anchor=anchor)
@lru_cache(48)
def still(key):
 with Image.open(root/'art'/(key+'.jpg')) as im:return ImageOps.fit(im.convert('RGB'),(W,H),Image.Resampling.LANCZOS,centering=(.5,.42))
@lru_cache(4)
def background():
 y,x=np.mgrid[:H,:W];g=np.random.default_rng(32).normal(0,1.8,(H,W))+8*np.exp(-((x-250)/500)**2-((y-460)/630)**2)
 im=Image.fromarray(np.uint8(np.clip(np.array([19,53,46])+g[:,:,None],0,255)));d=ImageDraw.Draw(im)
 for x in range(-500,900,34):d.line((x,0,x+400,180),fill='#23493E',width=2)
 d.rectangle((29,196,691,924),outline='#789781',width=2)
 return im
def top(d,text):
 label(d,(360,270),text,41);d.line((70,327,650,327),fill='#97AD90',width=2)
def ease(t):t=max(0,min(1,t));return t*t*(3-2*t)
def field(d):
 pts=[(360,800),(590,615),(360,433),(130,615)]
 d.polygon([(360,801),(51,557),(78,478),(141,406),(243,365),(360,351),(485,365),(579,406),(643,478),(669,557)],fill='#487A58',outline='#98AF79',width=4)
 for i in range(1,8):
  ang=math.radians(-134+11*i);x=360+390*math.cos(ang);y=800+390*math.sin(ang);d.line((360,800,x,y),fill='#598664',width=2)
 d.line((52,556,360,800,668,556),fill='#EEE5C6',width=3)
 d.polygon(pts,fill='#B57B49',outline=cream,width=4)
 d.polygon([(360,730),(506,615),(360,500),(214,615)],fill='#71A06B')
 for x,y in pts:d.polygon([(x-14,y),(x,y-10),(x+14,y),(x,y+10)],fill='#FBF0D2')
 for j,(x,y) in enumerate(pts[1:],1):
  label(d,(x,y+32 if j!=2 else y-31),str(j),24,'#fff5d5')
 return pts
DYNAMIC={'price','diamond','steal','score','loss','unite'}
def draw(key,t,ru=True):
 if key=='stadium':
  im=background().copy();d=ImageDraw.Draw(im);top(d,'Кливленд • Огайо');q=Image.open(root/'art/venue.jpg').convert('RGB');q.thumbnail((654,430));im.paste(q,((720-q.width)//2,370));label(d,(360,837),'Муниципальный стадион',35);label(d,(360,887),'Открытка из собрания Newberry Library',23);return im
 if key not in DYNAMIC:return still(key)
 im=background().copy();d=ImageDraw.Draw(im)
 if key in ('diamond','steal'):
  top(d,'Куда бежит игрок?' if key=='diamond' else 'Что значит «украсть базу»?');points=field(d);start,end=(points[0],points[1]) if key=='diamond' else (points[1],points[2]);f=ease(t/.83);x=start[0]+f*(end[0]-start[0]);y=start[1]+f*(end[1]-start[1])
  d.line((start[0],start[1],x,y),fill=gold,width=8);d.ellipse((x-15,y-23,x+15,y+7),fill=red,outline='white',width=3);label(d,(360,866),'Первая база' if key=='diamond' else 'Добраться до следующей базы',31)
 elif key=='price':
  top(d,'Цена одного стакана');label(d,(220,504),'Обычно',33);label(d,(220,620),'65¢',92)
  if t>.36:
   d.line((129,655,315,571),fill='#ED795D',width=7);label(d,(508,504),'В этот вечер',31);label(d,(508,620),'10¢',102,gold)
  for j in range(6):
   x=113+j*84;d.polygon([(x-20,727),(x+24,727),(x+17,793),(x-13,793)],fill='#D79943' if t>(.1*j) else '#587167',outline=cream,width=2)
 elif key in ('score','loss'):
  top(d,'Девятый иннинг' if key=='score' else 'Решение судьи')
  for j,w in enumerate(('КЛИВЛЕНД','ТЕХАС')):
   x=65+j*305;d.rounded_rectangle((x,439,x+286,715),9,fill='#0C2423',outline='#758E7A',width=4);label(d,(x+143,492),w,30);label(d,(x+143,615),(str(3+min(2,int(t*4))) if j==0 else '5') if key=='score' else ('×' if j==0 else '✓'),120,gold if key=='score' or j else '#EE8A74')
  label(d,(360,816),('Кливленд догоняет' if t<.5 else 'Ничья') if key=='score' else 'Победа присуждена Техасу',37)
 elif key=='unite':
  top(d,'Две команды на поле');pts=field(d)
  for j in range(8):
   side=j%2;f=ease(t);x=(161+side*390)*(1-f)+(273+(j%4)*56)*f;y=520+(j//2)*65+f*50;d.ellipse((x-13,y-13,x+13,y+13),fill=red if side else '#F6B955',outline='white',width=2)
  label(d,(360,861),'Соперники помогают друг другу',32)
 return im
