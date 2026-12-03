from pathlib import Path
from functools import lru_cache
import math
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageOps
root=Path(__file__).parent;W,H=720,1280
paper='#F4E2BC';ink='#243C37';gold='#E1AD5D';rust='#982F25';blue='#264A48'
@lru_cache(90)
def font(n,kind):
 p={'bold':'DejaVuSansCondensed-Bold','serif':'DejaVuSerif','display':'DejaVuSerif-Bold'}
 return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/'+p[kind]+'.ttf',n)
def text(d,pt,s,n,c,kind='bold',a='lt',maxw=630):
 while font(n,kind).getlength(s)>maxw:n-=1
 d.text(pt,s,font=font(n,kind),fill=c,anchor=a)
@lru_cache(45)
def photo(k):
 with Image.open(root/'art'/(k+'.jpg')) as f:return f.convert('RGB')
@lru_cache(45)
def still(k):return ImageOps.fit(photo(k),(W,H),Image.Resampling.LANCZOS,centering=(.5,.46))
@lru_cache(2)
def stock(dark):
 y,x=np.mgrid[:H,:W];g=np.random.default_rng(1896).normal(0,1.4,(H,W))+5*np.cos((x-290)/420)-6*((y-580)/810)**2
 col=np.array([31,58,53] if dark else [229,211,174]);im=Image.fromarray(np.uint8(np.clip(col+g[:,:,None],0,255)));return im
arch={'portrait':('Перед показом','Паровозы на месте представления'),'impact':('Столкновение','15 сентября 1896 года'),'blast':('Взрыв','Облако пара над путями'),'wreck':('После крушения','Зрители у обломков')}
@lru_cache(4)
def original(k):
 im=stock(True).copy();d=ImageDraw.Draw(im);a,b=arch[k]
 text(d,(48,184),a,57,paper,'display')
 pic=ImageOps.contain(photo(k),(692,550),Image.Resampling.LANCZOS)
 x=(W-pic.width)//2;y=550-pic.height//2
 d.rectangle((x-4,y-4,x+pic.width+3,y+pic.height+3),fill='#EDDFBB')
 im.paste(pic,(x,y));d=ImageDraw.Draw(im)
 d.line((48,841,672,841),fill=gold,width=2);text(d,(48,866),b,31,paper);text(d,(48,919),'Дж. К. Дин  •  Техас, 1896',23,'#B6C6AB')
 return im
def loco(d,x,y,s,body):
 def box(a,b,c,e,col):d.rectangle((x+a*s,y+b*s,x+c*s,y+e*s),fill=col)
 def circ(a,b,r,col):d.ellipse((x+(a-r)*s,y+(b-r)*s,x+(a+r)*s,y+(b+r)*s),fill=col)
 box(0,-38,91,-14,body);box(5,-58,35,-28,body);box(0,-60,38,-55,body);box(11,-52,23,-41,paper);box(70,-51,81,-35,body);box(65,-56,85,-50,body);box(-3,-16,96,-9,body)
 for w in (14,42,69,85):circ(w,-6,8,body);circ(w,-6,3,gold)
def ease(t):t=max(0,min(1,t));return t*t*(3-2*t)
DYNAMIC={'tickets','inventory','musicroll'}
def tickets(t):
 im=stock(True).copy();d=ImageDraw.Draw(im);text(d,(45,180),'Цена зрелища',58,paper,'display');p=ease(t/.5)
 for i,(l,num) in enumerate([('Посмотреть','$0'),('Приехать и уехать','$2')]):
  x=50;y=337+i*239+round((1-p)*14)*i
  d.rounded_rectangle((x,y,670,y+206),10,fill=paper,outline=gold,width=4)
  for j in range(6):
   cy=y+15+j*34;d.ellipse((40,cy-6,58,cy+6),fill=ink);d.ellipse((662,cy-6,681,cy+6),fill=ink)
  for j in range(11):d.line((478,y+8+18*j,478,y+18+18*j),fill='#8A7964',width=2)
  text(d,(82,y+40),l,36,ink,'bold',maxw=365)
  if i:loco(d,85,y+162,1.02,blue)
  else:d.line((84,y+136,413,y+136),fill=rust,width=3);text(d,(84,y+149),'Вход свободный',24,blue)
  if i==0 or t>.32:text(d,(570,y+97),num,69,rust,'display','mm')
 return im
def inventory(t):
 im=stock(False).copy();d=ImageDraw.Draw(im);text(d,(50,196),'После крушения',52,ink,'display');d.line((50,285,674,285),fill=ink,width=3)
 for j in (0,1):
  y=440+j*165;loco(d,71,y,1.56,blue);text(d,(263,y-61),'Паровоз '+str(1+j),31,ink)
  if t>.10+j*.22:
   prog=ease((t-.10-j*.22)*5)
   d.line((64,y-92,65+round(161*prog),y-92+round(122*prog)),fill=rust,width=7)
   text(d,(493,y-58),'Списан',31,rust)
 d.line((50,704,674,704),fill=ink,width=2)
 text(d,(52,746),'А организатор?',39,ink,'serif')
 return im
@lru_cache(1)
def music_time():
 import json
 path=root/'ru.shots.json'
 if not path.exists():return (1.3,2.6)
 seq={r['key']:r for r in json.loads(path.read_text())}
 return (seq['musicroll']['start']-seq['keys']['start'],seq['musicroll']['end']-seq['musicroll']['start'])
def musicroll(t):
 im=stock(False).copy();d=ImageDraw.Draw(im)
 text(d,(44,196),'The Crush Collision March',50,ink,'display')
 text(d,(48,283),'Скотт Джоплин  •  1896',31,rust,'serif')
 # Represent the octave descent of the opening with ivory keys and a synced-style trail.
 keys=[0,2,4,5,7,9,11];width=45;left=45;y=432
 for j in range(14):
  x=left+j*width;d.rounded_rectangle((x,y,x+width-2,y+298),radius=4,fill='#FEF5D7',outline=ink,width=2)
 for j in range(13):
  if j%7 not in (2,6):
   x=left+(j+1)*width-12;d.rectangle((x,y,x+24,y+173),fill=ink)
 from march import intro,B
 start,span=music_time()
 elapsed=start+t*span
 pos=0.;codes=()
 for pitch,duration in intro:
  pos+=duration*B
  if elapsed<pos:
   codes=pitch if isinstance(pitch,tuple) else (pitch,pitch+12)
   break
 for pitch in codes:
  if not 53<=pitch<=76:continue
  # Display 2 octaves C3..B4; fold the concert register by an octave.
  sem=pitch%12
  mapping={0:(0,0),1:(1,1),2:(1,0),3:(2,1),4:(2,0),5:(3,0),6:(4,1),7:(4,0),8:(5,1),9:(5,0),10:(6,1),11:(6,0)}
  j,black=mapping[sem];octave=(pitch//12)%2
  x=left+(j+7*octave)*width+(0 if black else width//2);cy=y+(113 if black else 245)
  d.ellipse((x-10,cy-10,x+10,cy+10),fill=rust if not black else gold)
 text(d,(48,816),'Вступление к маршу',41,ink,'serif')
 return im
def draw(key,t,ru=True):
 if key=='musicroll':return musicroll(t)
 if key=='joplin':
  im=stock(True).copy();d=ImageDraw.Draw(im)
  pic=ImageOps.contain(photo('joplin'),(680,772),Image.Resampling.LANCZOS);im.paste(pic,((720-pic.width)//2,120))
  d=ImageDraw.Draw(im);text(d,(48,915),'Скотт Джоплин • 1912',34,paper)
  return im
 if key in arch:return original(key)
 if key=='tickets':return tickets(t)
 if key=='inventory':return inventory(t)
 return still(key)
