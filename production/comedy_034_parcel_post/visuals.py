from functools import lru_cache
from PIL import Image, ImageOps, ImageDraw, ImageFont
import math
W,H=720,1280
ink='#183e39';red='#ad422d';paper='#f8e9c9';gold='#d9ab54'
@lru_cache(None)
def font(size,serif=False):
 return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/'+('DejaVuSerif-Bold' if serif else 'DejaVuSansCondensed-Bold')+'.ttf',size)
@lru_cache(None)
def still(key):
 return ImageOps.fit(Image.open('art/'+key+'.jpg').convert('RGB'),(W,H),centering=(.5,.46),method=Image.Resampling.LANCZOS)
def txt(d,x,y,s,n,col=ink,serif=False):
 d.text((x,y),s,font=font(n,serif),fill=col,anchor='lm')
DYNAMIC={'route','track','fare','insurance','claim','family'}
@lru_cache(None)
def bg(k):
 img=still({'route':'platform','track':'welcome','fare':'coins','insurance':'ledger','claim':'baby','family':'mountain'}[k]).copy()
 img=Image.blend(img,Image.new('RGB',img.size,ink),.20);return img
def draw(k,t,ru):
 if k=='may':
  im=Image.new('RGB',(W,H),ink)
  pic=ImageOps.contain(Image.open('art/may.jpg'),(635,755))
  im.paste(pic,((W-pic.width)//2,32))
  d=ImageDraw.Draw(im);txt(d,45,847,'Мэй Пирсторфф • Айдахо',38,paper,True);return im
 if k not in DYNAMIC:return still(k)
 im=bg(k).copy();d=ImageDraw.Draw(im);p=max(0,min(1,t*1.55));p=p*p*(3-2*p)
 y=580;d.rounded_rectangle((27,y,693,985),radius=12,fill=paper,outline=red,width=4)
 for a in range(50,675,27):d.line((a,y+68,a+13,y+68),fill=gold,width=3)
 txt(d,52,y+35,{'fare':'ПОЧТОВЫЙ ТАРИФ','insurance':'КВИТАНЦИЯ • ОГАЙО','route':'ПОЧТОВЫЙ МАРШРУТ','track':'ЕСЛИ БЫ БЫЛ ТРЕКЕР','claim':'ОТДЕЛ ПРЕТЕНЗИЙ','family':'СЕМЕЙНАЯ СКИДКА'}[k],29,red)
 if k=='route':
  txt(d,52,710,'Айдахо, 1914',52,ink,True)
  d.line((78,804,629,804),fill=gold,width=7);x=78+int(551*p);d.line((78,804,x,804),fill=ink,width=7)
  d.rounded_rectangle((x-22,776,x+21,807),6,fill=red);d.ellipse((x-18,801,x-6,813),fill=ink);d.ellipse((x+5,801,x+17,813),fill=ink)
  txt(d,56,859,'Грейнджвилл',25);txt(d,462,859,'Льюистон',25);txt(d,52,933,'≈ 117 км',42,red,True)
 elif k=='family':
  txt(d,52,723,'Родственник',39);txt(d,385,723,'Служащий',36,red,True)
  d.line((52,787,663,787),fill=gold,width=2)
  txt(d,52,859,'Мэй',49,ink,True)
  if t>.52:txt(d,385,859,'Посылка',44,red,True)
 elif k in ('fare','insurance'):
  rows=[('Получатель','Бабушка'),('Почтовые марки','53 ¢')] if k=='fare' else [('Пересылка','15 ¢'),('Страховка','50 $')]
  for j,(l,r) in enumerate(rows):
   yy=730+j*144;txt(d,54,yy,l,36)
   if j==0 or t>.20:txt(d,393,yy,r,52,red,True)
   d.line((51,yy+57,661,yy+57),fill=gold,width=2)
 elif k=='track':
  for j,label in enumerate(['Принято в вагон','Прибыло к бабушке','Хочет блинов']):
   yy=703+91*j;active=t>j*.28
   d.ellipse((59,yy-12,83,yy+12),fill=red if active else gold)
   txt(d,106,yy,label,42,ink if active else '#817a69')
 else:
  txt(d,53,727,'Содержимое',34);txt(d,352,727,'Младенец',43,red,True)
  txt(d,53,829,'Повреждение груза?',43,ink,True)
  if t>.35:txt(d,53,918,'Проверить упаковку',39,red)
 # Leave the subtitle band free on small phone screens.
 plate=bg(k).copy()
 plate.paste(im.crop((25,578,696,988)),(25,435))
 return plate
