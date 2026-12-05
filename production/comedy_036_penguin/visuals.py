from functools import lru_cache
from PIL import Image,ImageOps,ImageDraw,ImageFont
import math
W,H=720,1280
navy='#142c3a';cream='#fff1d6';gold='#f0b95b';blue='#4d8493';red='#bd4a36'
@lru_cache(None)
def font(n,serif=False):
 return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/'+('DejaVuSerif-Bold' if serif else 'DejaVuSansCondensed-Bold')+'.ttf',n)
def label(d,x,y,s,n,c=cream,serif=False):
 d.text((x,y),s,font=font(n,serif),fill=c,anchor='lm')
@lru_cache(None)
def photo(k):return Image.open('art/'+k+'.jpg').convert('RGB')
@lru_cache(None)
def still(k):return ImageOps.fit(photo(k),(W,H),method=Image.Resampling.LANCZOS)
@lru_cache(None)
def archive(k):
 im=Image.new('RGB',(W,H),navy);d=ImageDraw.Draw(im)
 if k=='portrait':box=(585,702);name='Сэр Нильс Олаф';year='Эдинбургский зоопарк';credit='Lee Carson  ·  CC BY-SA 2.0'
 elif k=='statue':box=(585,690);name='Эдинбургский зоопарк';year='Памятник Нильсу Олафу';credit='Фото: Farmer erik  ·  2007'
 else:box=(684,612);name='Посвящение в рыцари';year='Нильс II  ·  2008';credit='© Crown copyright  ·  Mark Owens  ·  OGL v1.0'
 label(d,48,78,name,43,cream,True);label(d,50,137,year,32,gold)
 pic=ImageOps.contain(photo(k),box,Image.Resampling.LANCZOS);x=(W-pic.width)//2;y=205+(box[1]-pic.height)//2;im.paste(pic,(x,y))
 label(d,49,914,credit,24)
 return im
DYNAMIC={'startgrade','succession','rank','sign'}
def draw(k,t,ru):
 if k in ('portrait','parade'):return archive(k)
 if k=='zoo':return archive('statue')
 if k not in DYNAMIC:return still(k)
 im=still({'startgrade':'old','succession':'dynasty','rank':'guards','sign':'keeper'}[k]).copy()
 d=ImageDraw.Draw(im);x,y=34,467;d.rounded_rectangle((x,y,686,843),radius=16,fill=navy,outline=gold,width=3)
 title={'startgrade':'ПОСЛУЖНОЙ СПИСОК','succession':'ОДНО ИМЯ НА ТРОИХ','rank':'ПОЧЁТНОЕ ЗВАНИЕ','sign':'ЕСЛИ БЫ В ЗООПАРКЕ…'}[k]
 label(d,61,516,title,30,gold);d.line((61,559,655,559),fill=blue,width=2)
 if k=='startgrade':
  label(d,63,621,'1972',70,cream,True);label(d,63,714,'Пингвин принят в гвардию',40);label(d,64,790,'Роль: талисман',34,gold)
 elif k=='succession':
  for j,a in enumerate(['I','II','III']):
   xx=125+j*228;active=t>.28*j-.04
   if j:d.line((xx-142,675,xx-59,675),fill=gold if active else blue,width=5)
   d.ellipse((xx-51,620,xx+54,728),fill=gold if active else blue);d.text((xx,674),a,font=font(43,True),fill=navy,anchor='mm')
  label(d,92,785,'Каждый — Нильс Олаф',42)
 elif k=='rank':
  label(d,62,635,'2023',62,gold,True);label(d,62,748,'Генерал-майор',62)
 else:
  label(d,62,629,'ГЕНЕРАЛА',68,cream,True)
  if t>.12:label(d,62,751,'НЕ КОРМИТЬ',67,gold,True)
 return im
