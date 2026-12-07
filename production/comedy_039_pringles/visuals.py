from functools import lru_cache
from PIL import Image,ImageOps,ImageDraw,ImageFont
import math
W,H=720,1280
navy='#213a37';cream='#f7ecd3';gold='#e5b56f';rust='#a9442c';dark='#232c29'
@lru_cache(None)
def font(n,serif=False):
 return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/'+('DejaVuSerif-Bold' if serif else 'DejaVuSansCondensed-Bold')+'.ttf',n)
def label(d,x,y,s,n,c=cream,serif=False):
 d.text((x,y),s,font=font(n,serif),fill=c,anchor='lm')
@lru_cache(None)
def photo(k):return Image.open('art/'+k+'.jpg').convert('RGB')
@lru_cache(None)
def still(k):return ImageOps.fit(photo(k),(W,H),method=Image.Resampling.LANCZOS)
DYNAMIC={'split','choice'}
def draw(k,t,ru):
 if k in ['fred','patent']:
  im=Image.new('RGB',(W,H),'#183531');d=ImageDraw.Draw(im);src=photo('patentpage' if k=='patent' else 'fred')
  label(d,45,103,'Патент США № 3 498 798' if k=='patent' else 'Фред Баур',42,cream,True)
  pic=ImageOps.contain(src,(630,720),Image.Resampling.LANCZOS);im.paste(pic,((W-pic.width)//2,164+(720-pic.height)//2))
  label(d,46,916,'Упаковка для чипсов  ·  1970' if k=='patent' else 'Фото: Jmoran18251  ·  CC BY-SA 4.0',25,gold)
  return im
 if k not in DYNAMIC:return still(k)
 im=still('urn' if k=='split' else 'flavours').copy();d=ImageDraw.Draw(im)
 d.rounded_rectangle((32,478,688,846),radius=13,fill='#162d2b',outline=gold,width=3)
 if k=='split':
  label(d,62,531,'ПОСЛЕДНЯЯ ВОЛЯ',31,gold);d.line((60,575,655,575),fill=gold,width=2)
  for i,name in enumerate(['Банка','Урна','Урна']):
   x=144+214*i
   if i and t<.30:continue
   if not i:
    d.rounded_rectangle((x-36,622,x+36,737),radius=8,fill='#b94b43');d.ellipse((x-36,611,x+36,635),fill=cream)
   else:
    d.ellipse((x-38,647,x+38,728),fill=gold);d.rectangle((x-24,636,x+24,654),fill=gold);d.ellipse((x-28,626,x+28,644),fill=cream);d.rectangle((x-27,722,x+27,734),fill=gold)
   label(d,x-49,783,name,32)
 else:
  label(d,57,529,'СЕМЕЙНЫЙ СОВЕТ',32,gold);label(d,57,631,'Классические',47);d.line((60,695,650,695),fill=gold,width=2);label(d,58,762,'Сметана и лук?',44)
 return im
