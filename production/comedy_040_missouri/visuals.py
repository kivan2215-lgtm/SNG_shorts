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
DYNAMIC={'dates','votes','promise'}
navy='#182e3b';red='#b34e54';pale='#faf0d7'
people={'john':('Джон Эшкрофт','Сенатор от Миссури'), 'mel':('Мел Карнахан','Губернатор Миссури'), 'jean':('Джин Карнахан','Сенатор США  ·  2001–2002')}
@lru_cache(None)
def portrait(k):
 im=Image.new('RGB',(W,H),navy);d=ImageDraw.Draw(im);name,role=people[k]
 label(d,44,138,name,54,pale,True);label(d,47,209,role,32,gold)
 pic=ImageOps.contain(photo(k),(625,655),Image.Resampling.LANCZOS);im.paste(pic,((W-pic.width)//2,249+(655-pic.height)//2))
 return im
def draw(k,t,ru):
 if k=='check':
  im=still('crt').copy();d=ImageDraw.Draw(im);d.rectangle((40,505,680,797),fill=cream,outline=navy,width=5)
  label(d,74,562,'ОТПИСКА ОТ РАССЫЛКИ',32,navy);d.rectangle((78,655,139,716),outline=navy,width=5);label(d,168,685,'Я не робот',49,navy);return im
 if k in people:return portrait(k)
 if k not in DYNAMIC and k!='justice':return still(k)
 if k=='justice':
  im=still('interview').copy();d=ImageDraw.Draw(im)
  d.rectangle((37,527,684,823),fill=navy,outline=gold,width=3);label(d,62,598,'ДЖОН ЭШКРОФТ',35,gold);label(d,62,689,'Генеральный прокурор',41);label(d,62,765,'США  ·  2001–2005',35)
  return im
 im=still({'dates':'capitol','promise':'booth','votes':'coffee'}[k]).copy();d=ImageDraw.Draw(im)
 d.rounded_rectangle((32,433,688,852),12,fill=navy,outline=gold,width=3)
 if k=='dates':
  label(d,62,504,'МИССУРИ   /   2000',34,gold);label(d,60,603,'16 октября',45);label(d,370,603,'7 ноября',43)
  d.line((75,681,630,681),fill='#837b6b',width=5);d.line((75,681,75+round(555*min(1,t*1.5)),681),fill=gold,width=7);label(d,60,761,'Катастрофа',33);label(d,420,761,'Выборы',33)
 elif k=='promise':
  label(d,65,509,'ДО ГОЛОСОВАНИЯ',33,gold);label(d,65,615,'Если победит Мел…',47)
  if t>.22:label(d,65,748,'Место предложат Джин',40,pale,True)
 else:
  label(d,65,504,'ИТОГИ ВЫБОРОВ',34,gold)
  for j,(n,pct,p,col) in enumerate([('Карнахан','50,46%',.5046,'#5d94bc'),('Эшкрофт','48,39%',.4839,red)]):
   y=604+131*j;label(d,64,y,n,40);label(d,480,y,pct,40);d.rectangle((66,y+40,67+int(568*p/.55*min(1,t*1.8)),y+56),fill=col)
 return im
