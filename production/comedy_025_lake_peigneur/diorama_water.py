"""Animated water, gallery fill and canal current projected onto the Blender reliefs."""
from pathlib import Path
from math import sin,cos,pi
from functools import lru_cache
import json,random,math,subprocess,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFilter

OUT=Path(__file__).resolve().parent
W,H=720,1280
CAMS=json.loads((OUT/'diorama_camera.json').read_text())
FPS=30; N=120
def proj(cam,x,y,z):
 o,a,b,c=CAMS[cam]
 return (o[0]+a[0]*x+b[0]*y+c[0]*z,o[1]+a[1]*x+b[1]*y+c[1]*z)
def phase(t,start,end):
 u=min(1,max(0,(t-start)/(end-start)));return u*u*(3-2*u)
def rgb(a,b,t):
 return tuple(round(x+(y-x)*t) for x,y in zip(a,b))
@lru_cache(None)
def plate(name,mode='RGB'):
 return Image.open(OUT/(name+'.png')).convert(mode).resize((W,H),Image.Resampling.LANCZOS)
def poly(d,cam,verts,color):
 d.polygon([proj(cam,*pt) for pt in verts],fill=color)
def path(d,cam,verts,color,width=2):
 if len(verts)>1:d.line([proj(cam,*pt) for pt in verts],fill=color,width=width,joint='curve')
def ellipse(d,cam,x,y,z,rx,ry,color):
 pts=[(x+rx*cos(i*pi/30),y+ry*sin(i*pi/30),z) for i in range(60)]
 poly(d,cam,pts,color)
def shifted(frame,layer,dx,dy):
 frame.paste(layer,(round(dx),round(dy)),layer)
front=-2.00
def bank_y(x):return float(np.interp(x,[-4,-3.4,-2.65,-1.8,-.9,0,1.15,2.40,3.35,4],[1.02,1.21,1.36,1.20,1.38,1.33,1.45,1.22,1.39,1.10]))
def cut(t):
 base=plate('cut_base').copy();d=ImageDraw.Draw(base)
 turn=phase(t,.08,.78);sink=phase(t,.16,.97);h=.15-.215*sink
 # Shallow cut face and triangular facets follow the vector field of a contracting vortex.
 face=[(-4,front,-.09),(4,front,-.09),(4,front,h),(-4,front,h)]
 poly(d,'cut',face,(25,110,130))
 poly(d,'cut',[(4,front,h),(4,1.10,h),(4,1.10,-.09),(4,front,-.09)],(32,117,127))
 grid=[]
 cols,rows=39,13
 cx,cy=-.62,-1.50
 for i in range(cols+1):
  xx=-4+i*8/cols;rear=bank_y(xx)
  row=[]
  for j in range(rows+1):
   yy=front+(rear-front)*j/rows
   r=math.hypot(xx-cx,(yy-cy)*1.08)
   wave=.019*sin(xx*7.3+yy*6+r*.9-9*t)+.010*cos(yy*12.7-xx*.3-3*t)
   dep=.115*math.exp(-r*r/.16)*turn
   row.append((xx,yy,h+wave-dep))
  grid.append(row)
 for j in reversed(range(rows)):
  for i in range(cols):
   p,q,r,v=grid[i][j],grid[i+1][j],grid[i+1][j+1],grid[i][j+1]
   x,y,z=p
   spec=(.75*(r[2]-p[2])+.35*(v[2]-q[2]))*8
   deep=math.exp(-((x-cx)**2+(y-cy)**2)*1.9)*turn
   c=rgb((41,155,169),(13,80,101),.14+.82*deep)
   delta=round(np.clip(spec*11,-19,19))
   poly(d,'cut',[p,q,r],tuple(max(0,min(255,n+delta)) for n in c))
   poly(d,'cut',[p,r,v],tuple(max(0,min(255,n+delta+2)) for n in c))
 # Set the vessels into the surface with narrow wakes and broken hull contact shadows.
 for x,y,lo,hi in [(-.82,-.72,.77,.40),(2.1-.84*phase(t,.34,.97),-.03-.28*turn,.65,.27)]:
  ellipse(d,'cut',x+.13,y-.1,h+.004,lo,hi,(33,120,130))
  path(d,'cut',[(x-lo-.07,y-.04,h+.014),(x-lo+.08,y-hi-.05,h+.014),(x-.16,y-hi-.07,h+.014)],(95,181,175),2)
 # Fine crests circle the depressed water surface. Converging arcs follow the vortex direction.
 if turn>0.005:
  ellipse(d,'cut',cx,cy,h+.006,.09+.18*turn,.07+.12*turn,(16,67,81))
  for j in range(27):
   ang=j*.862+1.4*t;rad=(.13+.31*((j*.718)%1))*(.72+.28*turn)
   xx=cx+rad*cos(ang);yy=cy+.58*rad*sin(ang)
   if yy>front: path(d,'cut',[(xx,yy,h+.015),(xx+.022,yy-.018,h+.015)],(109,195,191),1)
  for k in range(5):
   verts=[]
   for step in range(68):
    u=step/67;ang=k*2*pi/5+u*4.2+1.7*t
    radius=(.16+u*.92)*(.20+.80*turn)
    xx=cx+radius*cos(ang);yy=cy+.67*radius*sin(ang)
    if yy>=front+.015: verts.append((xx,yy,h+.009))
    else:
     path(d,'cut',verts,rgb((42,150,159),(162,226,217),turn),2);verts=[]
   path(d,'cut',verts,rgb((42,150,159),(162,226,217),turn),2)
 # Bed-to-gallery connectivity is visible in the section plane, independent of the surface texture.
 arrival=phase(t,.11,.48)
 if arrival>.002:
  width=.032+.156*phase(t,.24,.86)
  down=h+(-2.09-h)*arrival
  vertices=[];right=[]
  for i in range(31):
   u=i/30;z=h+(down-h)*u
   xx=cx-.08*sin(u*3.8)+.051*u;w=width*(1-.35*sin(u*3))
   vertices.append((xx-w,front-.016,z));right.append((xx+w,front-.016,z))
  poly(d,'cut',vertices+right[::-1],(23,107,132))
  path(d,'cut',[(x-.009,y,z) for x,y,z in right],(97,196,189),2)
  for i in range(6):
   u=(i/6+t*3.1)%1
   z=h+(down-h)*u
   x=cx-.08*sin(u*3.8)+.051*u+.24*width*sin(7*i)
   path(d,'cut',[(x,front-.025,z),(x+.001,front-.025,z+.049*arrival)],(159,232,218),2)
 fill=phase(t,.40,.98)
 if fill:
  for l,r in [(-3.77,-2.87),(-2.53,-1.5),(-1.16,-.07),(.27,1.38),(1.72,2.75),(3.09,3.74)]:
   limit=3.49*fill
   l,r=max(l,cx-limit),min(r,cx+limit)
   if r<=l:continue
   def top(x):return -2.085+.46*max(0,fill-.20*abs(x-cx))+.016*sin(x*6.5-t*9)
   high=[(l+(r-l)*i/14,-1.955,top(l+(r-l)*i/14)) for i in range(15)]
   poly(d,'cut',[(l,-1.955,-2.085),(r,-1.955,-2.085)]+high[::-1],(23,117,135))
   path(d,'cut',high,(101,198,188),2)
 # The cargo barge moves toward the whirlpool independently of the derrick and rock.
 a=proj('cut',2.1,-.03,.15);bb=proj('cut',2.1-.84*phase(t,.34,.97),-.03-.28*turn,h)
 shifted(base,plate('cut_boat','RGBA'),bb[0]-a[0],bb[1]-a[1])
 r0=proj('cut',0,0,.15);r1=proj('cut',0,0,h)
 shifted(base,plate('cut_rig','RGBA'),0,r1[1]-r0[1])
 return base

upper=np.array([(-3.66,.69),(-3.37,1.07),(-2.79,1.51),(-2.3,1.63),(-1.72,1.48),(-1.37,1.04),(-1,.54),(-.6,.34),(0,.27),(.6,.36),(1.2,.36),(1.64,.54),(1.98,.90),(2.15,1.38),(2.36,1.45),(2.65,1.27),(3,.89),(3.66,.66)])
lower=np.array([(-3.66,-.88),(-3.02,-1.37),(-2.43,-1.47),(-1.84,-1.28),(-1.52,-.87),(-1.22,-.55),(-.75,-.42),(-.1,-.37),(.50,-.40),(1.08,-.49),(1.39,-.71),(1.68,-1.11),(2.02,-1.50),(2.70,-1.57),(3.18,-1.28),(3.66,-.93)])
def bounds(x):return float(np.interp(x,lower[:,0],lower[:,1]))+.065,float(np.interp(x,upper[:,0],upper[:,1]))-.065
def canal(t):
 im=plate('canal_base').copy();d=ImageDraw.Draw(im)
 rev=phase(t,.36,.71)
 # Tinted salinity advances from the bay at right. The channel remains uninterrupted.
 n=99
 for i in range(n):
  l=-3.63+i*7.26/n;r=l+7.26/n;al,bl=bounds(l);ar,br=bounds(r)
  fraction=(l+3.63)/7.26
  salt=np.clip((fraction-.77+rev*.87)*3.4,0,1)
  a=rgb((51,152,167),(81,151,122),salt*.78)
  poly(d,'canal',[(l,al,.912),(r,ar,.912),(r,br,.912),(l,bl,.912)],a)
 for j in range(49):
  xx=-3.3+(j*1.413)%6.7
  lo,hi=bounds(xx);yy=lo+(hi-lo)*((j*.67)%1)
  xx+=.052*sin(t*9+j)
  path(d,'canal',[(xx-.044,yy,.928),(xx+.047,yy+.005,.928)],(140,195,173),1)
 # The arrows first flow east, shrink to rest, then return west. Warm accents differentiate the reversed current.
 direction=1 if t<.46 else -1
 strength=(1-phase(t,.32,.46)) if direction==1 else phase(t,.46,.63)
 for center in [-2.42,-1.18,.08,1.34,2.60]:
  wave=.23*(t/.46) if direction==1 else -.34*((t-.46)/.54)
  x=center+wave
  size=.82*strength
  if size<.02:continue
  xy=[(-.31,-.075),(.04,-.075),(.04,-.18),(.33,0),(.04,.18),(.04,.075),(-.31,.075)]
  verts=[(x+direction*a*size,b*size,.96)for a,b in xy]
  border=[(x+direction*a*size*1.12,b*size*1.23,.95)for a,b in xy]
  poly(d,'canal',border,(28,73,77))
  poly(d,'canal',verts,(239,251,225) if direction==1 else (254,211,119))
 return im
def render(which):
 f=cut if which=='cutaway' else canal
 target=OUT/(which+'.mp4');temp=OUT/(which+'.part.mp4')
 cmd=['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','720x1280','-r','30','-i','-','-an','-c:v','libx264','-threads','1','-preset','veryfast','-crf','17','-pix_fmt','yuv420p','-movflags','+faststart',str(temp)]
 p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
 for i in range(N):
  im=f(i/(N-1));p.stdin.write(im.tobytes())
 p.stdin.close()
 if p.wait():raise RuntimeError(cmd)
 temp.replace(target)
if __name__=='__main__':
 for name in sys.argv[1:] or ['cutaway','reversal']:render(name)
