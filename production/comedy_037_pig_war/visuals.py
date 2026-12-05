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
info={'farm':('Остров Сан-Хуан','Ферма Белл-Вью, 1859','Национальная парковая служба США'),
      'camp':('Американский лагерь','Плац, около 1868 года','Национальная парковая служба США'),
      'english':('Британский лагерь','Сан-Хуан, 1868','Э. Л. Порчер / Национальная парковая служба США'),
      'tribunal':('Вильгельм I','Арбитр пограничного спора','Германский император')}
@lru_cache(None)
def archive(k):
 im=Image.new('RGB',(W,H),navy);d=ImageDraw.Draw(im);a,b,c=info[k]
 label(d,45,150,a,48,cream,True);label(d,46,214,b,32,gold)
 pic=ImageOps.contain(photo(k),(681,612),Image.Resampling.LANCZOS)
 x=(W-pic.width)//2;y=550-pic.height//2;im.paste(pic,(x,y))
 label(d,44,886,c,23,gold);return im
@lru_cache(None)
def chart():
 im=photo('chart');w,h=im.size
 return im.crop((w*.31,h*.20,w*.91,h*.77)).resize((620,566),Image.Resampling.LANCZOS)
DYNAMIC={'map','years','decision','ledger','verdict'}
def draw(k,t,ru):
 if k=='obit':
  im=Image.new('RGB',(W,H),cream);d=ImageDraw.Draw(im)
  for x in (32,40):d.rectangle((x,108,720-x,910),outline=dark,width=2)
  label(d,66,198,'НЕКРОЛОГ',54,dark,True)
  d.line((66,254,651,254),fill=rust,width=3)
  pic=ImageOps.fit(ImageOps.grayscale(photo('pig')),(568,345)).convert('RGB')
  im.paste(pic,(76,292))
  label(d,68,711,'Раздел четвёртый',28,rust)
  label(d,65,791,'Международные',50,dark,True)
  label(d,65,850,'отношения',50,dark,True)
  return im
 if k in info:return archive(k)
 if k not in DYNAMIC:return still(k)
 if k=='map':
  im=Image.new('RGB',(W,H),navy);d=ImageDraw.Draw(im);label(d,45,142,'Чей остров?',52,cream,True)
  im.paste(chart(),(50,228));d=ImageDraw.Draw(im)
  r=26+int(5*math.sin(t*5));x,y=395,540;d.ellipse((x-r,y-r,x+r,y+r),outline=rust,width=5)
  label(d,50,847,'Две версии границы',33,gold);return im
 if k=='decision':
  im=Image.new('RGB',(W,H),navy);im.paste(chart(),(50,211));d=ImageDraw.Draw(im)
  label(d,47,139,'Решение 1872 года',47,cream,True)
  d.rounded_rectangle((68,612,651,738),9,fill=navy,outline=gold,width=3);label(d,88,675,'Сан-Хуан → США',51,gold)
  return im
 bg={'years':'letter','ledger':'prints','verdict':'crown'}[k];im=still(bg).copy();d=ImageDraw.Draw(im)
 d.rounded_rectangle((35,575,685,867),13,fill=cream,outline=gold,width=4)
 if k=='years':
  label(d,61,628,'1859',43,dark,True);label(d,517,628,'1872',43,dark,True)
  d.line((72,693,636,693),fill='#b6ab90',width=5);d.line((72,693,72+round(564*min(1,t*1.65)),693),fill=rust,width=9)
  label(d,64,791,'13 лет до решения',45,rust)
 elif k=='ledger':
  label(d,62,634,'ПОТЕРИ В КОНФЛИКТЕ',34,dark)
  label(d,65,714,'Люди',38);label(d,65,714,'Люди',38,dark);label(d,540,714,'0',54,rust)
  label(d,65,803,'Свиньи',38,dark)
  if t>.13:label(d,540,803,'1',54,rust)
 else:
  label(d,60,635,'ПОВЕСТКА ИМПЕРАТОРА',32,rust);label(d,62,729,'Территориальный спор',40,dark)
  if t>.19:label(d,63,807,'По-человечески: чья грядка?',31,rust)
 return im
