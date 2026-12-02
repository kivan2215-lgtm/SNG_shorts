"""Originally modeled Chicago river crossing; progress is normalized, all images are RGB 720x1280."""
import json,math
from functools import lru_cache
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
W,H=720,1280
P=Path(__file__).resolve().parent
SHOTS={'bridge_model':4.6,'camera_model':3.5}
DZ,WZ=1.42,-2.38
TAU=2*math.pi
@lru_cache(maxsize=1)
def viewinfo():return json.loads((P/'projection.json').read_text())
@lru_cache(maxsize=2)
def basis(key):
 j=viewinfo()[key];a=np.array(j['origin']);return a,np.array([np.array(j[q])-a for q in ('x','y','z')])
def point(key,x,y,z):
 a,b=basis(key);return tuple(a+x*b[0]+y*b[1]+z*b[2])
def ints(p):return tuple(round(x)for x in p)
def smooth(t):
 u=max(0.,min(1.,t));return u*u*(3-2*u)
def phase(t,a,b):return smooth((t-a)/(b-a))
@lru_cache(maxsize=10)
def plate(key,layer):
 ext='jpg'if layer=='base'else 'png'
 name=key+'_'+layer+'.'+ext
 f=P/'clean'/name
 if not f.is_file():f=P/'plates'/name
 return Image.open(f).convert('RGBA')
@lru_cache(maxsize=10)
def sprite(key,layer):
 im=plate(key,layer);a=im.getchannel('A');bb=a.point(lambda v:255 if v>5 else 0).getbbox()
 b=(max(0,bb[0]-2),max(0,bb[1]-2),min(W,bb[2]+2),min(H,bb[3]+2));return im.crop(b),b
@lru_cache(maxsize=2)
def streetmask(key):
 # Roadway always occludes anything lower when viewed from the neighboring building.
 bounds=Image.new('L',(W,H));d=ImageDraw.Draw(bounds)
 for yy,zz in [(1.18,DZ+.005),(1.35,DZ-.28)]:
  d.polygon([point(key,x,y,zz)for x,y in [(-6,-yy),(6,-yy),(6,yy),(-6,yy)]],fill=255)
 return bounds
@lru_cache(maxsize=32)
def font(sz):return ImageFont.truetype('/usr/share/fonts/truetype/open-sans/OpenSans-Semibold.ttf',sz)
def layerpaste(im,sp,x,y):
 # Fractional positions prevent stair-stepping in both horizontal and vertical motion.
 ix,iy=math.floor(x),math.floor(y);r=x-ix;s=y-iy
 if r+s>.02:sp=sp.transform(sp.size,Image.Transform.AFFINE,(1,0,-r,0,1,-s),Image.Resampling.BILINEAR)
 im.alpha_composite(sp,(ix,iy))
@lru_cache(maxsize=8)
def wheel(key,axis):
 # A small real 3D hub texture rotates in the projected XZ plane. The stationary
 # rubber sidewall retains its original launch direction and lighting.
 o,sv=basis(key);x=float(axis);center=np.array(point(key,x,-.36-.571,DZ+.28))
 b=np.array([sv[0],sv[2]]).T
 pts=np.array([center+b@np.array([.163*math.cos(t),.163*math.sin(t)])for t in np.linspace(0,TAU,45)])
 x0,y0=np.floor(pts.min(axis=0)-2).astype(int);x1,y1=np.ceil(pts.max(axis=0)+2).astype(int)
 rect=(x0,y0,x1,y1);mask=Image.new('L',(x1-x0,y1-y0));ImageDraw.Draw(mask).polygon([tuple(v-[x0,y0])for v in pts],fill=230)
 return plate(key,'bus').crop(rect),mask,center-np.array([x0,y0]),b,(x0,y0)
def coach(im,key,walk):
 delta=basis(key)[1][0]*walk;obj,bb=sprite(key,'bus');obj=obj.copy()
 # Main camera sees the curb side; the elevated second camera sees the same side.
 for cx in [-1.55,-.97,1.44]:
  src,mask,C,b,xy=wheel(key,cx);theta=-walk/.277;cr,sn=math.cos(theta),math.sin(theta)
  inv=b@np.array([[cr,sn],[-sn,cr]])@np.linalg.inv(b)
  off=C-inv@C;v=(float(inv[0,0]),float(inv[0,1]),float(off[0]),float(inv[1,0]),float(inv[1,1]),float(off[1]))
  rot=src.transform(src.size,Image.Transform.AFFINE,v,Image.Resampling.BILINEAR)
  obj.paste(rot,(xy[0]-bb[0],xy[1]-bb[1]),mask)
 layerpaste(im,obj,bb[0]+delta[0],bb[1]+delta[1])
def ripple(im,key,t):
 # Wake-scale highlights move on the river surface, not over the whole frame.
 lay=Image.new('RGBA',im.size);d=ImageDraw.Draw(lay)
 for n in range(56):
  xx=((n*73)%101)/101*8.2-4.1;yy=((n*49)%113)/113*8.6-4.3
  k=n*.721;h=.035+.07*(.5+.5*math.sin(t*3.1+k))**2;alpha=round(20+22*math.sin(t*2.6+k)**2)
  path=[point(key,xx+q*h,yy+.014*math.sin(2.6*q+k+t*4),WZ+.009) for q in [-1,-.55,0,.55,1]]
  d.line(path,fill=(174,207,193,alpha),width=1)
 im.alpha_composite(lay)
def flag(im,key,ynow,t):
 # Small flag is attached to a real railing stanchion at the stern.
 yy=2.54+ynow;xx=-.63;z0=WZ+1.88;Pj=lambda a,b,c:point(key,a,b,c)
 lay=Image.new('RGBA',im.size);d=ImageDraw.Draw(lay)
 d.line([Pj(xx,yy,WZ+1.07),Pj(xx,yy,z0+.02)],fill=(196,201,184,255),width=2)
 def f(i,j):
  vel=math.sin(2*math.pi*(i*1.06-t*.72));return Pj(xx-.10*i+.094*vel*i,yy+.49*i,z0-.27*j+.035*i*vel-.027*i)
 for row in range(13):
  for i in range(8):
   ix=i/8;r=row/13;col=(65,80,108)if ix<.45 and row<7 else((166,84,72)if row%2==0 else(215,211,186));shade=.92+.08*math.cos(ix*5-t*5)
   d.polygon([f(ix,r),f((i+1)/8,r),f((i+1)/8,(row+1)/13),f(ix,(row+1)/13)],fill=tuple(int(x*shade)for x in col)+(255,))
 im.alpha_composite(lay)
def boat(im,key,y,t):
 sp,bb=sprite(key,'boat');delta=basis(key)[1][1]*y
 # Subpixel heave affects the vessel alone. The camera and skyline are locked.
 heave=0.43*math.sin(5.1*t)
 layerpaste(im,sp,bb[0]+delta[0],bb[1]+delta[1]+heave);flag(im,key,y,t)
def liquid(im,key,t,coach_x):
 lay=Image.new('RGBA',im.size);d=ImageDraw.Draw(lay)
 def travel(u):return -.42+.96*phase(u,0,1)
 # Individual modest droplets keep the discharge legible in profile without graphic close-ups.
 for i in range(73):
  emit=.110+i/72*.561;life=.204+.037*((i*31)%43)/43
  q=(t-emit)/life
  if not 0<q<1:continue
  seed=i*97.13;xx=travel(emit)-.38+.042*math.sin(seed)+q*.082*math.sin(seed*2)
  yy=-.37+.059*math.cos(seed)+q*.14*math.sin(seed)
  high=DZ+.23;target=WZ+1.32;zz=high-(high-target)*q*q
  start=point(key,xx,yy,zz);end=point(key,xx+.009,yy,zz+.022+.077*q)
  width=2+(i%4==0);d.line([end,start],fill=(119,80,49,195),width=width)
  if i%3==0:d.line([end,start],fill=(220,169,107,178),width=1)
 # A few soft rings identify the impact plane from a distance.
 for i in range(9):
  start=.34+i*.061;q=(t-start)/.116
  if not 0<q<1:continue
  xx=travel(start-.215)-.35+.035*math.sin(i*1.8);yy=-.37+.052*math.cos(i)
  pts=[point(key,xx+(.045+.103*q)*math.cos(a),yy+(.057+.093*q)*math.sin(a),WZ+1.312)for a in np.linspace(0,TAU,20)]
  d.line(pts,fill=(221,182,123,round(137*(1-q))),width=1)
 im.alpha_composite(lay)
def tag(im,text,pos,anchor,opacity):
 if opacity<.01:return
 ox,oy=pos;ax,ay=anchor;d=ImageDraw.Draw(im,'RGBA');ff=font(27);w=round(ff.getlength(text))+27;h=44;right=ox+w
 lay=Image.new('RGBA',im.size);d=ImageDraw.Draw(lay);k=int(255*opacity)
 attach=(right-10,oy+h/2)if ax>right else((ox+10,oy+h/2)if ax<ox else((ox+right)/2,oy+h*.9))
 mid=((attach[0]+ax)*.5,attach[1])
 d.line([attach,mid,(ax,ay)],fill=(40,47,49,int(k*.64)),width=5);d.line([attach,mid,(ax,ay)],fill=(245,217,148,k),width=2)
 d.ellipse((ax-3,ay-3,ax+3,ay+3),fill=(255,225,151,k))
 d.rounded_rectangle((ox,oy,right,oy+h),radius=6,fill=(30,49,53,int(k*.93)));d.rounded_rectangle((ox,oy+8,ox+3,oy+h-8),radius=1,fill=(232,184,110,k))
 d.text((ox+14,oy+h/2-1),text,font=ff,fill=(248,237,204,k),anchor='lm');im.alpha_composite(lay)
def crossing(t,ru):
 key='bridge_model';base=plate(key,'base');im=base.copy();ripple(im,key,t)
 xp=-.42+.96*phase(t,0,1);yp=.48-1.05*phase(t,-.05,1.06)
 boat(im,key,yp,t);im.paste(base,(0,0),streetmask(key))
 # Short contact shadow under three axles anchors a moving bus to its bridge lane.
 shadow=Image.new('L',im.size);sd=ImageDraw.Draw(shadow);sp=[point(key,xp+x,y,DZ+.01)for x,y in [(-1.97,-.74),(2.02,-.74),(2.03,-.10),(-1.96,-.10)]]
 sd.polygon(sp,fill=47);shadow=shadow.filter(ImageFilter.GaussianBlur(3));im.paste((24,37,34,255),(0,0,W,H),shadow)
 liquid(im,key,t,xp);coach(im,key,xp)
 near,b=sprite(key,'near');im.alpha_composite(near,(b[0],b[1]))
 # Only one explanatory callout appears at a given time; subtitles have the lower quarter.
 tag(im,'Стальная решётка' if ru else 'Open steel grid',(39,590),point(key,-.86,-.93,DZ),phase(t,0,.12)*(1-phase(t,.40,.54)))
 tag(im,'Открытая палуба' if ru else 'Open upper deck',(425,587),point(key,.63,yp+.14,WZ+1.30),phase(t,.55,.71))
 return im.convert('RGB')
def identification(t,ru):
 key='camera_model';base=plate(key,'base');im=base.copy();ripple(im,key,t)
 x=-.53+1.08*phase(t,0,1);y=.46-.75*phase(t,0,1)
 boat(im,key,y,t);im.paste(base,(0,0),streetmask(key));coach(im,key,x)
 # Explain the sight line from the adjacent building; the diagram shows
 # identification of the coach. The camera does not see inside the coach.
 c=viewinfo()[key]['camera'];target=point(key,x-.15,-.48,DZ+1.32);lay=Image.new('RGBA',im.size);d=ImageDraw.Draw(lay)
 k=phase(t,.10,.53);fg=round(204*phase(t,.10,.23)*(1-.6*phase(t,.62,.92)))
 if k>0:
  for i in range(22):
   a=i/22;b=min(k,a+.022)
   if b<=a:continue
   dots=[((1-u)*c[0]+u*target[0],(1-u)*c[1]+u*target[1])for u in [a,b]]
   d.line(dots,fill=(251,210,133,fg),width=3)
 # Instead of an invented timecode the four corner brackets mark the roof of the
 # same passing coach. Their positions track the modeled vehicle.
 g=phase(t,.39,.67)
 corners=[point(key,x+xa,-.36+ya,DZ+1.50)for xa,ya in [(-2.19,-.52),(2.19,-.52),(2.19,.52),(-2.19,.52)]]
 for j,v in enumerate(corners):
  for w in [corners[j-1],corners[(j+1)%4]]:
   q=math.dist(v,w);step=min(.30,24/max(1,q));e=(v[0]+(w[0]-v[0])*step,v[1]+(w[1]-v[1])*step)
   d.line([v,e],fill=(242,204,128,round(245*g)),width=3)
 im.alpha_composite(lay)
 tag(im,'Камера на здании' if ru else 'Building camera',(56,339),c,phase(t,0,.13)*(1-phase(t,.48,.65)))
 tag(im,'Автобус на мосту' if ru else 'Coach on the bridge',(365,388),target,phase(t,.54,.72))
 return im.convert('RGB')
def frame(key,t,ru=True):
 t=max(0.,min(1.,float(t)));r=ru in (True,'ru','RU')
 if key=='bridge_model':return crossing(t,r)
 if key=='camera_model':return identification(t,r)
 raise KeyError(key)
