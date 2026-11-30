"""Purpose-made volumetric teaching diagram. Values and colors are schematic."""
import math
from functools import lru_cache
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
W,H=720,1280
MINT=(146,229,213);WHITE=(242,239,213);AMBER=(255,183,93)
@lru_cache
def font(n,bold=True):
 return ImageFont.truetype('/usr/share/fonts/truetype/open-sans/OpenSans-'+('Bold'if bold else'Regular')+'.ttf',n)
def smooth(z):
 z=max(0,min(1,float(z)));return z*z*(3-2*z)
def p(t,l,r):return smooth((t-l)/(r-l))
def blend(c,v,k):return tuple(round(a+(b-a)*k) for a,b in zip(c,v))
def txt(d,xy,s,fontval,fg,anchor='mm',bold=True):d.text(xy,s,font=font(fontval,bold),fill=fg,anchor=anchor)
def clamp(z):return max(0,min(1,z))
@lru_cache(maxsize=1)
def bg():
 y,x=np.mgrid[0:H,0:W];r=np.sqrt(((x-320)/720)**2+((y-505)/832)**2)
 light=np.clip(1-r,0,1);rim=np.maximum(0,1-abs(y+x*.135-230)/290)*.18
 tex=np.random.default_rng(2801).normal(0,1.25,(H,W))
 a=np.stack([11+12*light+8*rim+tex,24+23*light+11*rim+tex,34+24*light+16*rim+tex],axis=-1).clip(0,255).astype(np.uint8)
 return Image.fromarray(a)
# A square voxel has three visible faces in this oblique volume. Coordinates are
# a generic teaching grid and are unrelated to the dimensions of the experiment.
def pr(i,j,k=0):
 return (360+17.55*i+6.15*j,596-3.9*i+12.85*j-11.5*k)
def shape(i,j,k=0,pad=0):
 return [pr(i+x,j+y,k) for x,y in [(pad,pad),(1-pad,pad),(1-pad,1-pad),(pad,1-pad)]]
def transform(pt,z,center):
 x,y=pt;cx,cy=center;return ((x-cx)*z+360,(y-cy)*z+544)
def cpoly(d,pt,c):d.polygon(pt,fill=c)
def path(d,pts,c,w=1,closed=False):d.line(pts+([pts[0]]if closed else []),fill=c,width=w,joint='curve')
def bounds(k=0):return [pr(i,j,k)for i,j in [(-12.54,-9.55),(12.54,-9.55),(12.54,9.55),(-12.54,9.55)]]
def contrast(i,j):
 # An original counterfactual cross section: structured intensity plus instrument noise.
 x,y=(i+.5)/12.4,(j+.5)/9.4
 shell=math.exp(-((x*1.12)**2+(y*1.28)**2)*1.7);r=((x*1.2)**2+(y*1.16)**2)**.5
 contour=math.exp(-((r-.72)/.10)**2)
 gyri=.19*math.sin(x*12+1.8*math.sin(5*y))+.13*math.cos(y*13+x*5)
 grain=math.sin(i*117.081+j*175.33)*.055
 return np.clip(.05+shell*(.46+gyri)+.25*contour+grain,0,1)
CELLS=[(i,j,contrast(i,j))for j in range(-9,10)for i in range(12,-13,-1)]
HOT=[(3,-1),(4,-1),(4,0),(3,0)]
DISTRACT=[(-7,2),(-4,-4),(6,3),(1,-5),(-1,5),(8,-4),(-8,-2)]
F=(-2,0);PIV=pr(F[0]+.5,F[1]+.5)
def grid(t,mode='whole'):
 zoom=mode=='in'
 if not zoom:
  return static_grid().copy(),1.0,(360,544)
 # Ease the field of view in logarithmic space; a zoom is only used to explain scale.
 k=p(t,.035,.83);z=math.exp((1-k)*math.log(6.6));c=(PIV[0]+(360-PIV[0])*k,PIV[1]+(544-PIV[1])*k)
 image=bg().copy();obj=ImageDraw.Draw(image)
 project=lambda pt:transform(pt,z,c)
 context=p(t,.07,.36);range_cells=.15+22*p(t,.10,.90)
 if k>.63:
  # Thickness is presented by stack boundaries; this is the same section seen in the correction cut.
  draw_tray(obj,project,p(k,.63,.86))
 for i,j,q in CELLS:
  dist=math.hypot((i-F[0])*.86,(j-F[1]))
  if (i,j)==F:continue
  if dist>range_cells+2.8:continue
  fade=context*smooth((range_cells+2.9-dist)/2.2)
  if fade<.012:continue
  pts=[project(c)for c in shape(i,j,0,.045)]
  if max(v[0]for v in pts)<-5 or min(v[0]for v in pts)>W+5 or max(v[1]for v in pts)<0 or min(v[1]for v in pts)>900:continue
  cpoly(obj,pts,blend((30,48,58),cellcolor(q),fade))
 # Single cell is initially a dimensional object. It seats flush with the sampled slice.
 i,j=F;lift=1.40*(1-p(t,.16,.70));th=1.15*(1-k)+.095
 settle=p(t,.83,.985)
 draw_cube(obj,i,j,lift,th*(1-settle),project,blend((127,211,194),cellcolor(contrast(i,j)),settle),clamp(1-k*.5)*(1-settle))
 return image,z,c
def draw_tray(draw,project,alpha=1):
 if alpha<.005:return
 # Rear glass layers and depth edges start dark to keep data on the upper surface legible.
 for level in [-5,-4,-3,-2,-1,0]:
  g=[project(v)for v in bounds(level)]
  if level==-5:
   cpoly(draw,g,blend((25,45,54),(34,63,76),alpha))
  if level<0:
   hue=blend((30,52,62),(71,119,127),(.50+level*.044)*alpha)
   path(draw,g,hue,2,True)
   for i in range(-11,13,2):path(draw,[project(pr(i,9.53,level)),project(pr(i,9.53,level+.44))],hue,1)
  if level==0:
   cpoly(draw,g,blend((25,45,54),(30,58,65),alpha));path(draw,g,blend((30,52,62),(130,190,183),alpha),2,True)
 for i,j in [(12.54,9.55),(-12.54,9.55),(-12.54,-9.55)]:
  path(draw,[project(pr(i,j,0)),project(pr(i,j,-5))],blend((26,49,59),(89,140,149),alpha),2)
def cellcolor(v):return blend((38,68,74),(165,195,182),float(v))
def draw_cube(d,i,j,lift,height,project,c,bright):
 high=[project(pt)for pt in shape(i,j,lift,.04)];low=[project(pt)for pt in shape(i,j,lift-height,.04)]
 cpoly(d,[high[0],high[3],low[3],low[0]],blend((20,53,61),c,.38))
 cpoly(d,[high[3],high[2],low[2],low[3]],blend((29,56,67),c,.65));cpoly(d,high,c)
 if bright>.58:path(d,high,blend(c,(225,249,221),bright*.8),max(1,round(2*bright)),True)
@lru_cache(maxsize=1)
def static_grid():
 im=bg().copy();d=ImageDraw.Draw(im);identity=lambda q:q
 draw_tray(d,identity)
 for i,j,q in CELLS:cpoly(d,shape(i,j,0,.045),cellcolor(q))
 return im
def light_cells(im,hot,level,project=lambda a:a,dim=0):
 if level<=.002:return
 d=ImageDraw.Draw(im)
 for n,(i,j) in enumerate(hot):
  q=float(contrast(i,j));amt=level*(.70+.25*math.sin(n*4.1+1)**2)
  c=blend(cellcolor(q),(255,172+int(15*n)%36,83),amt)
  cpoly(d,[project(c)for c in shape(i,j,0,.032)],c)
def caption(im,words,sz,y,alpha,fill=WHITE,bold=True):
 if alpha<=.008:return
 d=ImageDraw.Draw(im)
 c=blend((17,32,42),fill,alpha)
 txt(d,(360,y),words,sz,c,bold=bold)
@lru_cache(maxsize=1)
def lower_mask():
 y=np.arange(H);v=np.clip((946-y)/145,0,1);v=v*v*(3-2*v)
 return Image.fromarray(np.repeat(np.uint8(255*v)[:,None],W,axis=1))
def voxels(t,ru):
 im,z,c=grid(t,'in');k=p(t,.035,.83);project=lambda a:transform(a,z,c)
 if k<.80:
  pos=project(pr(F[0]+.85,F[1]+.70,1.4*(1-p(t,.16,.70))))
  d=ImageDraw.Draw(im);a=(pos[0]+35,pos[1]-47);b=(a[0]+53,a[1]);col=blend((25,45,55),MINT,1-smooth((k-.46)/.32))
  path(d,[pos,a,b],col,2);d.ellipse((pos[0]-3,pos[1]-3,pos[0]+3,pos[1]+3),fill=col)
 # The transient glints appear only once as the illustrated field opens up.
 for i,h in enumerate(DISTRACT):
  start=.54+i*.041;amp=math.sin(math.pi*clamp((t-start)/.15))**2
  if amp>.01:light_cells(im,[h],amp*.73,project)
 light_cells(im,HOT,.83*p(t,.77,.96),project)
 im=Image.composite(im,bg(),lower_mask())
 a=1-p(t,.37,.57);b=p(t,.47,.66)
 caption(im,'Один воксель' if ru else 'One voxel',54,846,a)
 caption(im,'8 000+ проверок' if ru else '8,000+ tests',54,846,b)
 return im
def marker(im,level):
 if level<=.005:return
 d=ImageDraw.Draw(im);x,y=pr(4.2,-.4,.03);end=[x+61,y-63];fill=blend((32,50,58),AMBER,level);path(d,[(x+13,y-9),end,[end[0]+45,end[1]]],fill,2);d.ellipse((x-9,y-9,x+9,y+9),outline=fill,width=2)
def correction(t,ru,variant=None):
 im=static_grid().copy();d=ImageDraw.Draw(im)
 ramp=p(t,.26,.69)if variant is None else (0 if variant=='signal' else 1)
 pulse=1-ramp
 light_cells(im,HOT,pulse)
 marker(im,1-ramp)
 if variant=='signal':
  caption(im,'Без поправки' if ru else 'Uncorrected',53,846,1);return im
 if variant=='null':
  caption(im,'0 значимых участков' if ru else '0 significant regions',48,822,1)
  caption(im,'после поправки' if ru else 'after correction',31,876,1,MINT,False);return im
 # A moving selector identifies the statistical rule applied to the same dataset.
 a=1-p(t,.24,.44);b=p(t,.38,.65)
 caption(im,'Без поправки' if ru else 'Uncorrected',50,836,a)
 caption(im,'После поправки' if ru else 'After correction',50,836,b)
 caption(im,'0 значимых участков' if ru else '0 significant regions',34,895,p(t,.62,.86),MINT,False)
 return im
