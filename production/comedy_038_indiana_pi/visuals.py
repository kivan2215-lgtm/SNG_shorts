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
DYNAMIC={'ratio','mouth','gauge'}
def panel(bg,heading):
 im=still(bg).copy();d=ImageDraw.Draw(im);d.rounded_rectangle((31,444,689,864),14,fill='#10332f',outline=gold,width=3)
 label(d,58,504,heading,32,gold);d.line((60,551,656,551),fill=gold,width=2)
 return im,d
def draw(k,t,ru):
 if k=='cartoon':
  im=Image.new('RGB',(W,H),navy);d=ImageDraw.Draw(im);label(d,38,96,'Пресса о законопроекте',41,cream,True)
  pic=ImageOps.contain(photo(k),(660,700),Image.Resampling.LANCZOS);im.paste(pic,((W-pic.width)//2,160+(700-pic.height)//2));label(d,45,894,'Rock Island Argus  ·  1897',32,gold);return im
 if k=='ratio':
  im,d=panel('doctor','ПРОЕКТ № 246   /   1897')
  d.ellipse((70,602,267,799),outline=cream,width=6);d.line((71,700,266,700),fill=gold,width=4);label(d,145,675,'10',31,gold)
  label(d,300,640,'Окружность: 32',35);label(d,300,750,'32 ÷ 10 = 3,2',43,gold)
  d.arc((70,602,267,799),-90,-90+int(359*t),fill='#ef8058',width=10);return im
 if k=='deal':
  im,d=panel('offer','ПРЕДЛОЖЕНИЕ ДОКТОРА');label(d,62,629,'Для штата Индиана',42);label(d,64,746,'$0',81,gold,True);return im
 if k=='mouth':
  im,d=panel('tally','ГОЛОСОВ ПРОТИВ: 0');x,y=355,702
  d.ellipse((x-108,y-108,x+108,y+108),outline=cream,width=9)
  for off in (-38,38):
   d.ellipse((x+off-16,y-47,x+off+16,y-14),fill=cream)
   dx=round(4*math.cos(t*6));d.ellipse((x+off-5+dx,y-35,x+off+6+dx,y-22),fill=navy)
  return im
 if k=='whatif':return still('disbelief')
 if k=='gauge':
  im,d=panel('spare','ШИНОМОНТАЖ   /   ФАНТАЗИЯ');d.arc((95,594,357,856),180,360,fill=cream,width=9)
  a=math.pi*(1+min(1,t*1.5)*.8);x,y=226,725;d.line((x,y,x+108*math.cos(a),y+108*math.sin(a)),fill=gold,width=7);label(d,373,698,'Давление?',39);return im
 return still(k)
