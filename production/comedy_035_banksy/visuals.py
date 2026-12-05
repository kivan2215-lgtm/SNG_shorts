from functools import lru_cache
from PIL import Image,ImageOps,ImageDraw,ImageFont
import math
W,H=720,1280
cream='#f7eee3';ink='#1c2322';gold='#d7a95d';red='#ce4a48'
@lru_cache(None)
def font(n,serif=False):
 return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/'+('DejaVuSerif' if serif else 'DejaVuSansCondensed-Bold')+'.ttf',n)
def txt(d,xy,s,n,c=cream,serif=False):
 d.text(xy,s,font=font(n,serif),fill=c,anchor='lm')
@lru_cache(None)
def still(k):
 return ImageOps.fit(Image.open('art/'+k+'.jpg').convert('RGB'),(W,H),method=Image.Resampling.LANCZOS)
@lru_cache(None)
def source():
 return Image.open('art/original.jpg').convert('RGB')
@lru_cache(None)
def mechanisms():
 src=source()
 frame=src.crop((42,26,222,259)).resize((455,588),Image.Resampling.LANCZOS)
 top=src.crop((76,155,189,226)).resize((288,179),Image.Resampling.LANCZOS)
 bottom=src.crop((73,259,187,344)).resize((288,213),Image.Resampling.LANCZOS)
 canvas=Image.new('RGB',(288,392),'white');canvas.paste(top);canvas.paste(bottom,(0,179))
 return frame,canvas
DYNAMIC={'slice','price','ticker'}
def draw(k,t,ru):
 if k=='real':
  im=Image.new('RGB',(W,H),ink);d=ImageDraw.Draw(im);txt(d,(55,88),'РАБОТА ПОСЛЕ ТОРГОВ',27,gold)
  im.paste(source().resize((478,717),Image.Resampling.LANCZOS),(121,140))
  txt(d,(57,902),'Love is in the Bin  ·  2018',36,cream,True);return im
 if k=='slice':
  im=Image.new('RGB',(W,H),'#263336');d=ImageDraw.Draw(im);txt(d,(49,115),'ВНУТРИ РАМЫ',31,gold)
  frame,canvas=mechanisms();x,y=133,207;im.paste(frame,(x,y))
  offset=round(212*t*t*(3-2*t))
  d.rectangle((x+84,y+83,x+371,y+474),fill='#bd9d77')
  if offset<392:im.paste(canvas.crop((0,0,288,392-offset)),(x+84,y+83+offset))
  for j in range(16):
   if offset:
    strip=canvas.crop((18*j,392-offset,18*j+17,392))
    im.paste(strip,(x+84+18*j+round(math.sin(j)*t*1.5),y+585))
  return im
 if k in ('lot','price','ticker'):
  im=still('hall' if k=='lot' else 'resale').copy()
  d=ImageDraw.Draw(im);d.rounded_rectangle((40,480,680,816),radius=12,fill=ink,outline=gold,width=3)
  txt(d,(69,532),{'lot':'ЛОНДОН   /   2018','price':'ПОВТОРНЫЕ ТОРГИ   /   2021','ticker':'ЦЕНА С КОМИССИЕЙ'}[k],30,gold)
  d.line((69,575,652,575),fill=gold,width=2)
  if k=='lot':
   txt(d,(69,642),'Girl with Balloon',49,cream,True);txt(d,(69,747),'£1 042 000',60)
  elif k=='price':
   txt(d,(69,644),'£18 582 000',75);d.rectangle((70,740,72+int(570*min(1,t*1.8)),758),fill=red)
  else:
   txt(d,(69,644),'2018',30,gold);txt(d,(295,644),'£1 042 000',44)
   txt(d,(69,741),'2021',30,gold);txt(d,(295,741),'£18 582 000',46)
  return im
 return still(k)
