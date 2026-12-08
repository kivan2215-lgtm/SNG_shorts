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
DYNAMIC={'law','list','cold','card'}
deep='#152f3c';frost='#e8f5f1';amber='#edb972'
info={'real':('Сарай на фестивале','Недерленд, Колорадо','rickpawl  ·  CC BY 2.0'), 'signpost':('Frozen Dead Guy Days','Зимний фестиваль в Колорадо','Memekiller  ·  CC BY 2.0'), 'hotel':('Отель «Стэнли»','Эстес-Парк, Колорадо','Carol M. Highsmith  ·  Библиотека Конгресса')}
@lru_cache(None)
def archive(k):
 im=Image.new('RGB',(W,H),deep);d=ImageDraw.Draw(im);a,b,c=info[k]
 label(d,44,122,a,48,frost,True);label(d,46,199,b,33,amber)
 pic=ImageOps.contain(photo(k),(668,600),Image.Resampling.LANCZOS)
 im.paste(pic,((W-pic.width)//2,542-pic.height//2))
 label(d,47,881,c,25,frost)
 return im
def draw(k,t,ru):
 if k in info:return archive(k)
 if k not in DYNAMIC:return still(k)
 im=still({'law':'neighbors','list':'clerk','cold':'bellhop','card':'phone'}[k]).copy();d=ImageDraw.Draw(im)
 d.rounded_rectangle((37,466,683,850),13,fill=deep,outline=amber,width=3)
 h,a,b={'law':('ГОРОДСКИЕ ПРАВИЛА','Хранение тел','Запрещено'), 'list':('ИСКЛЮЧЕНИЕ','Бредо','Можно оставить'), 'cold':('ГОСТЕВАЯ КАРТА','Заселение','2023 год'), 'card':('РЕСЕПШЕН  /  ШУТКА','Гость','Постоянный')}[k]
 label(d,62,520,h,32,amber);d.line((62,572,654,572),fill=amber,width=2)
 label(d,62,645,a,46,frost,True)
 if t>.14:label(d,66,766,b,49,amber)
 return im
