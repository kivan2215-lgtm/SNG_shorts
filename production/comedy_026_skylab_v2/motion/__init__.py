"""Localized vertical motion cutaways for SNG Comedy 026. t is normalized shot time."""
import json
import math
from pathlib import Path
from functools import lru_cache
from random import Random
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageOps,ImageEnhance
from . import station
BASE=Path(__file__).resolve().parent
W,H=720,1280
NAVY='#142332';DEEP='#101821';CREAM='#f7ebca';MINT='#9cdbd4';GOLD='#ffc97a';ORANGE='#ec925a';INK='#202933';GRAY='#a5b6b9'
@lru_cache(None)
def font(sz,fam='sans'):
 name={'sans':'DejaVuSansCondensed-Bold','normal':'DejaVuSans','mono':'DejaVuSansMono','boldmono':'DejaVuSansMono-Bold','serif':'DejaVuSerif-Bold'}[fam]
 return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/'+name+'.ttf',sz)
def txt(d,x,y,s,sz=28,color=CREAM,fam='sans',anchor='lm'):
 d.text((x,y),s,font=font(sz,fam),fill=color,anchor=anchor)
def ease(t,lo=0.,hi=1.):
 u=np.clip((t-lo)/(hi-lo),0,1)
 return float(u*u*(3-2*u))
def mix(a,b,t):return tuple(round(x+(y-x)*t) for x,y in zip(a,b))
def lng(ru,a,b):return a if ru else b
@lru_cache(None)
def sky(which):
 rng=np.random.default_rng(1979)
 yy,xx=np.mgrid[0:H,0:W]
 g=np.exp(-((xx-450.)/570)**2-((yy-620.)/630)**2)
 dark,lit=((8,18,32),(31,63,80)) if which in ('map','orbit') else ((18,25,38),(48,62,74))
 arr=np.array(dark)+g[:,:,None]*(np.array(lit)-dark)+rng.normal(0,1,(H,W,1))
 im=Image.fromarray(arr.clip(0,255).astype('uint8'))
 d=ImageDraw.Draw(im)
 if which=='orbit':
  rnd=Random(1979)
  for i in range(270):
   x,y=rnd.randrange(W),rnd.randrange(1100);v=rnd.randrange(70,155);d.point((x,y),fill=(v,v+4,v+11))
   if i%18==0:d.ellipse((x-1,y-1,x+1,y+1),fill=(v+30,v+34,v+38))
  earth=np.array(Image.open(BASE/'earth.jpg').convert('RGB'),dtype=float)
  # Correct equirectangular surface projected to a sphere. Atmosphere has curvature and haze.
  cx,cy,r=210,1890,1238
  X=(xx-cx)/r;Y=(cy-yy)/r;rho=X*X+Y*Y;inside=rho<=1
  Z=np.sqrt(np.clip(1.-rho,0,1));lat0=np.deg2rad(-63);lon0=np.deg2rad(102)
  lat=np.arcsin(np.clip(Y*np.cos(lat0)+Z*np.sin(lat0),-1,1));lon=lon0+np.arctan2(X,Z*np.cos(lat0)-Y*np.sin(lat0))
  hh,ww=earth.shape[:2]
  ki=(((lon+np.pi)/(2*np.pi)*ww).astype(int))%ww
  kj=np.clip(((np.pi/2-lat)/np.pi*hh).astype(int),0,hh-1)
  sample=earth[kj,ki]
  lum=sample@np.array([.25,.60,.15])
  sample=sample*.59+lum[:,:,None]*.41
  shade=(.41+.34*Z+.23*np.clip(-.40*X+Y,0,1))[:,:,None]
  rgb=sample*shade+np.array([1,14,22])
  h_dist=(1-np.sqrt(rho))*r
  edge=np.exp(-np.maximum(h_dist,0)/9)[:,:,None]
  rgb=rgb*(1-.66*edge)+np.array([139,217,228])*.66*edge
  a=np.array(im).astype(float)
  glow=np.exp(-np.maximum(-h_dist,0)/6)[:,:,None]*.77*np.array([100,197,224])
  a[~inside]=(a+glow)[~inside];a[inside]=rgb[inside]
  im=Image.fromarray(a.clip(0,255).astype('uint8'))
 return im
def on_path(t):
 return (315+61*t,382+244*ease(t,.04,.94))
def orbit(t,ru):
 im=sky('orbit').copy();d=ImageDraw.Draw(im)
 # The orbit overlay is explanatory: no fabricated orbital altitude samples.
 for i in range(16):
  u=i/22
  a=(18+525*u,270+179*u+70*u*u);b=(18+525*(u+.022),270+179*(u+.022)+70*(u+.022)**2)
  d.line([a,b],fill='#517378',width=2)
 center=on_path(t)
 stage=ease(t,.64,.98)
 if t>.45:
  for i in range(9):
   a=i*.74;length=(15+53*((i*13)%17)/17)*ease(t,.45,.90)
   x=center[0]+75*math.cos(a);y=center[1]-27+36*math.sin(a)
   d.line((x-length*.58,y-length,x,y),fill=mix((38,65,79),(238,146,77),ease(t,.50,.96)*.75),width=2)
 station.draw(im,t,center,106-4*stage,stage)
 d=ImageDraw.Draw(im)
 if t<.55:
  x,y=center[0]-63,center[1]-46
  d.line([(60,260),(136,260),(x,y)],fill=MINT,width=2)
  txt(d,59,234,'SKYLAB',27,MINT,'boldmono')
 else:
  x,y=center[0]+92,center[1]+34
  d.line([(649,704),(592,704),(x,y)],fill=GOLD,width=2)
  txt(d,650,735,lng(ru,'Вход в атмосферу','Atmospheric entry'),26,GOLD,'sans','rm')
 d.rounded_rectangle((50,790,504,874),7,fill='#152531',outline='#647e83',width=2)
 txt(d,69,818,'11  ·  07  ·  1979',22,MINT,'mono')
 txt(d,69,850,lng(ru,'Возвращение на Землю','Return to Earth'),25,CREAM)
 return im

def map_xy(lo,la):
 return (44+(lo-111)*14.0,357+(-la-12)*14.8)
@lru_cache(None)
def geography(ru):
 im=sky('map').copy();d=ImageDraw.Draw(im)
 coast=json.loads((BASE/'coast.json').read_text());mask=Image.new('L',(W,H));md=ImageDraw.Draw(mask)
 for country,shapes in coast.items():
  for p in shapes:
   if len(p)<3:continue
   lons=[x[0] for x in p]
   if max(lons)<106 or min(lons)>161:continue
   pts=[map_xy(*q) for q in p]
   md.polygon(pts,fill=255)
 # A physical map: sample NASA's equirectangular Earth texture in local coordinates.
 earth=np.array(Image.open(BASE/'earth.jpg').convert('RGB'),dtype=float);h,w=earth.shape[:2]
 yy,xx=np.mgrid[0:H,0:W];lo=111+(xx-44)/14.;la=-12-(yy-357)/14.8
 ki=((lo+180)/360*w).astype(int)%w;kj=np.clip(((90-la)/180*h).astype(int),0,h-1)
 tex=earth[kj,ki];lum=tex@np.array([.25,.6,.15])
 # Ocean floor texture and contours under a named coastline.
 ocean=np.array(im).astype(float)+np.clip((lum-70)[:,:,None]*.115,-6,16)*np.array([.28,.72,1])
 im=Image.fromarray(ocean.clip(0,255).astype('uint8'));d=ImageDraw.Draw(im)
 for ll in range(110,162,5):
  x,_=map_xy(ll,0);d.line((x,114,x,1040),fill='#314b56',width=1)
 for aa in range(-45,1,5):
  _,y=map_xy(130,aa);d.line((0,y,W,y),fill='#314b56',width=1)
 land=(tex*.50+lum[:,:,None]*.35+np.array([40,35,24]))
 im.paste(Image.fromarray(land.clip(0,255).astype('uint8')),(0,0),mask)
 d=ImageDraw.Draw(im)
 for shapes in coast.values():
  for p in shapes:
   if len(p)<3:continue
   pts=[map_xy(*q) for q in p]
   if max(z[0] for z in pts)<0 or min(z[0] for z in pts)>W:continue
   d.line(pts,fill='#b9c5b2',width=2)
 # State line at 129° E ends where WA meets SA, then continues across the south coast.
 a,b=map_xy(129,-14.9),map_xy(129,-31.75)
 for k in range(0,28,2):
  u=k/28;v=(k+1)/28;d.line((a[0],a[1]+u*(b[1]-a[1]),b[0],a[1]+v*(b[1]-a[1])),fill='#bba98d',width=2)
 txt(d,330,556,lng(ru,'АВСТРАЛИЯ','AUSTRALIA'),34,'#fff0ce','sans','mm')
 txt(d,171,609,lng(ru,'Зап. Австралия','Western Australia'),19,'#fff0ce','sans','mm')
 txt(d,154,861,lng(ru,'Индийский океан','Indian Ocean'),26,'#85acb6','serif','mm')
 return im
def map_scene(t,ru):
 im=geography(ru).copy();d=ImageDraw.Draw(im)
 city=map_xy(121.89,-33.86)
 # The dashed offshore segment is illustrative, while the city is geolocated.
 # A diffuse area east of Esperance, rather than an impact pin, marks the debris region.
 u=ease(t,.04,.78)
 for j in range(18):
  q=j/18
  if q>=u:break
  def xy(k):return (9+213*k,805-112*k-11*math.sin(k*math.pi))
  d.line([xy(q),xy(min(q+.029,u))],fill=GOLD,width=4)
 if u>.06 and t<.80:
  xx,yy=xy(u);d.ellipse((xx-5,yy-5,xx+5,yy+5),fill=CREAM)
 if t>.44:
  a=ease(t,.44,.80)
  # Broad soft footprint behind individual fragments; uncertainty remains visible.
  veil=Image.new('RGBA',im.size);vd=ImageDraw.Draw(veil)
  area=[map_xy(121.98,-33.90),map_xy(123.1,-33.86),map_xy(126.9,-32.40),map_xy(127.05,-30.90),map_xy(123.60,-32.28)]
  vd.polygon(area,fill=(250,157,71,round(91*a)))
  im=Image.alpha_composite(im.convert('RGBA'),veil.filter(ImageFilter.GaussianBlur(6))).convert('RGB')
  d=ImageDraw.Draw(im)
  rng=Random(1979)
  for _ in range(55):
   q,r=rng.random(),rng.random();p=map_xy(122.+q*5.0,-33.75+q*2.33+(r-.5)*1.04)
   size=1+int(2*a);d.ellipse((p[0]-size,p[1]-size,p[0]+size,p[1]+size),fill=mix((150,153,125),(255,206,129),a))
  d.line([(273,675),(343,698),(487,698)],fill=GOLD,width=2)
  txt(d,343,726,lng(ru,'Район обломков','Debris area'),23,GOLD)
 ex,ey=city
 d.line([(ex,ey),(ex-21,ey+47),(39,ey+47)],fill=MINT,width=2)
 d.ellipse((ex-7,ey-7,ex+7,ey+7),fill=NAVY,outline=MINT,width=3)
 txt(d,40,ey+77,lng(ru,'Эсперанс','Esperance'),27,CREAM)
 # A single motivated cut-in holds on the Western Australian coastline.
 u=ease(t,.19,.69)
 if u:
  factor=1+.145*u
  left=24*u;top=95*u
  im=im.transform((W,H),Image.Transform.AFFINE,(1/factor,0,left,0,1/factor,top),Image.Resampling.BICUBIC)
 return im

def junk(d,x,y,s=1.0,col='#7a5037'):
 # Satirical pictogram of the workshop going into a street bin.
 def line(p,width):d.line([(x+a*s,y+b*s) for a,b in p],fill=col,width=max(1,round(width*s)),joint='curve')
 line([(-29,10),(-20,58),(20,58),(29,10)],4);line([(-32,8),(33,8)],5)
 for xx in (-13,0,13):line([(xx,18),(xx*.81,46)],2)
 line([(-21,-37),(9,-19),(0,-6),(-29,-23),(-21,-37)],4)
 line([(-9,-26),(-21,-1),(-29,-7),(-17,-31)],3)
 for a,b in [((4,-24),(20,-45)),((10,-47),(29,-32)),((11,-29),(28,-16))]:line([a,b],3)
def ticket(t,ru):
 im=sky('ticket').copy();d=ImageDraw.Draw(im)
 # A dimensional paper prop clearly drawn as editorial art.
 o=round(27*(1-ease(t,0,.35)))
 pts=[(91,259+o),(636,285+o),(623,832+o)]
 for i in range(17):
  x=623-i*32;pts.extend([(x,844+o-i*.4),(x-16,830+o-i*.4)])
 pts += [(79,826+o),(91,259+o)]
 shadow=Image.new('RGBA',im.size);sd=ImageDraw.Draw(shadow);sd.polygon([(x+7,y+13) for x,y in pts],fill=(1,7,11,195));im.paste(shadow.filter(ImageFilter.GaussianBlur(11)),(0,0),shadow.filter(ImageFilter.GaussianBlur(11)).getchannel('A'))
 d=ImageDraw.Draw(im);d.polygon(pts,fill='#eadcb9');d.line([(96,270+o),(629,296+o)],fill='#b39e7d',width=2)
 # Rubric colours and spacecraft icon, no copied stationery, seals or signatures.
 d.rectangle((127,316+o,196,321+o),fill='#a94a36')
 txt(d,126,357+o,'ESPERANCE',31,INK,'boldmono')
 txt(d,584,355+o,'1979',27,'#884b36','boldmono','rm')
 d.line((126,390+o,581,390+o),fill='#ad997d',width=2)
 txt(d,126,431+o,lng(ru,'КОМУ','BILLED TO'),19,'#60584c','mono');txt(d,128,476+o,'NASA',47,INK)
 txt(d,127,550+o,lng(ru,'За мусор','For littering'),34,'#694533','serif')
 junk(d,523,498+o,1.26,'#91563d')
 for j in range(28):
  x=120+j*17;d.line((x,610+o,x+8,610+o),fill='#9d8e74',width=2)
 txt(d,124,650+o,lng(ru,'ШУТОЧНЫЙ ШТРАФ','TONGUE-IN-CHEEK FINE'),22,'#6d5142','boldmono')
 end=round(213*ease(t,.1,.58))
 # The full amount is revealed as one printed sum; temporary totals are never invented.
 if end:
  amt=Image.new('RGBA',(216,106));ad=ImageDraw.Draw(amt);txt(ad,0,52,'$400',75,INK,'boldmono')
  im.paste(amt.crop((0,0,end,106)),(121,671+o),amt.getchannel('A').crop((0,0,end,106)))
 d.line((119,799+o,573,799+o),fill='#b9a989',width=1)
 return im
def radio(d,x,y,s=1.,dial=.5):
 def xy(a,b):return x+a*s,y+b*s
 def rect(a,b,c,e,r,clr,edge=None):d.rounded_rectangle([xy(a,b),xy(c,e)],round(s*r),fill=clr,outline=edge,width=max(1,round(2*s)))
 def line(points,clr,w):d.line([xy(a,b) for a,b in points],fill=clr,width=max(1,round(w*s)))
 # A compact AM/FM tabletop receiver with the scale populated in frequency order.
 line([(305,17),(383,-85)],'#a1b3af',4);line([(376,-78),(383,-86)],CREAM,3)
 rect(0,0,406,178,12,'#353e43','#a3a4a1');rect(4,5,402,164,10,'#8c6553','#5d4d42')
 rect(15,15,212,152,6,'#404e52','#a4a498')
 for j in range(17):
  line([(24,25+j*7.1),(201,25+j*7.1)],'#929a8f',2)
 for j in range(5):line([(42+j*36,26),(42+j*36,138)],'#6a746d',1)
 rect(228,19,390,72,4,'#baaf8c','#422e29')
 for j in range(24):
  x1=237+j*6.2;line([(x1,45),(x1,56 if j%4 else 62)],'#4e4c3e',1)
 needle=260+78*dial
 line([(needle,27),(needle,65)],'#aa4b35',3)
 txt(d,*xy(237,31),'FM',max(10,round(12*s)),'#433c36','boldmono')
 for a,r in ((263,24),(349,21)):
  d.ellipse([xy(a-r,111-r),xy(a+r,111+r)],fill='#283237',outline='#bcc1b3',width=max(1,round(3*s)))
  line([(a,111),(a+9,97)],CREAM,2)
 rect(24,162,380,170,3,'#292e2e')
def paid(t,ru):
 im=sky('paid').copy();d=ImageDraw.Draw(im)
 # The original fine was written off; the later gesture by listeners was voluntary.
 rail=230;d.line((93,rail,631,rail),fill='#607378',width=2)
 progress=ease(t,.02,.52);d.line((93,rail,93+538*progress,rail),fill=MINT,width=3)
 for x in (93,631):
  d.ellipse((x-6,rail-6,x+6,rail+6),fill=CREAM)
 txt(d,93,rail+35,'1979',26,GRAY,'boldmono','lm');txt(d,631,rail+35,'2009',31,GOLD,'boldmono','rm')
 txt(d,360,350,lng(ru,'Штраф уже списан','Fine already waived'),31,'#b4c2c2','serif','mm')
 radio(d,105,468,1.22,ease(t,.01,.36))
 # An expanding broadcast pulse leads the eye to the listeners' contribution.
 if .09<t<.66:
  pulse=Image.new('RGBA',im.size);pd=ImageDraw.Draw(pulse)
  for i in range(3):
   q=((t-.09)*2.1+i*.29)%1;rr=16+80*q
   pd.arc((575-rr,354-rr,575+rr,354+rr),208,299,fill=(242,200,115,round(180*(1-q))),width=3)
  im=Image.alpha_composite(im.convert('RGBA'),pulse).convert('RGB');d=ImageDraw.Draw(im)
 u=ease(t,.16,.72)
 for idx in range(5):
  if (idx/5)>u:continue
  st=.13+idx*.115;phase=ease(t,st,st+.33)
  xx=543+60*math.sin(phase*math.pi)-48*phase;yy=427-30*math.sin(phase*math.pi)+280*phase
  rr=4 if phase<.88 else 2
  d.ellipse((xx-rr,yy-rr,xx+rr,yy+rr),fill=GOLD)
 d.rounded_rectangle((63,711,654,894),10,fill='#172b34',outline='#648a8a',width=2)
 txt(d,88,748,lng(ru,'Слушатели радио','Radio listeners'),25,MINT)
 d.line((88,777,629,777),fill='#4b6e72',width=2)
 if t>=.28:
  txt(d,87,836,'$400',52,CREAM,'boldmono')
 else:
  for j in range(3):
   xx=103+30*j
   d.ellipse((xx-5,831,xx+5,841),fill=GOLD if int(t*15)%3==j else '#577172')
 if t>.31:
  chk=ease(t,.31,.59);xx,yy=369,831
  if chk<.34:
   d.line((xx,yy,xx+9*chk/.34,yy+10*chk/.34),fill=GOLD,width=5)
  else:
   d.line([(xx,yy),(xx+9,yy+10),(xx+9+18*(chk-.34)/.66,yy+10-25*(chk-.34)/.66)],fill=GOLD,width=5)
  txt(d,411,835,lng(ru,'переданы','delivered'),30,GOLD)
 return im
def frame(key,t,lang='ru'):
 """Produce a composed 720x1280 RGB frame. All key data stays above y=900."""
 ru=lang if isinstance(lang,(bool,np.bool_)) else str(lang).lower() in ('ru','rus','russian','русский')
 t=float(np.clip(t,0,1))
 return {'orbit':orbit,'map':map_scene,'ticket':ticket,'paid':paid}[key](t,ru)
