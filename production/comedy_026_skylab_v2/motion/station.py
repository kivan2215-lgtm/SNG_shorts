"""Painter-sorted faceted Skylab illustration. Coordinates are in workshop diameters."""
import math
from functools import lru_cache
import numpy as np
from PIL import ImageDraw
N=np.array
def unit(v):return v/np.linalg.norm(v)
def tint(c,k):return tuple(round(max(0,min(255,v*k))) for v in c)
def rotz(a):return N([[math.cos(a),-math.sin(a),0],[math.sin(a),math.cos(a),0],[0,0,1.]])
def rotx(a):return N([[1.,0,0],[0,math.cos(a),-math.sin(a)],[0,math.sin(a),math.cos(a)]])
def roty(a):return N([[math.cos(a),0,math.sin(a)],[0,1,0],[-math.sin(a),0,math.cos(a)]])
silver=(200,200,173);pale=(222,222,197);dark=(62,77,85);gold=(207,151,62);glint=(247,210,127);cell=(45,73,115);frame=(176,160,122)
@lru_cache(None)
def parts():
 polys=[]
 def poly(v,c,grp):polys.append((N(v,dtype=float),c,grp))
 def rod(a,b,r,c,grp,segments=8,rb=None):
  a=N(a);b=N(b);axis=unit(b-a);helper=N((0.,0.,1.)) if abs(axis[2])<.87 else N((0.,1.,0.))
  u=unit(np.cross(axis,helper));v=np.cross(axis,u);rb=r if rb is None else rb
  vals=[u*math.cos(2*math.pi*i/segments)+v*math.sin(2*math.pi*i/segments) for i in range(segments)]
  aa=[a+r*q for q in vals];bb=[b+rb*q for q in vals]
  for i in range(segments):
   j=(i+1)%segments;poly([aa[i],aa[j],bb[j],bb[i]],c,grp)
  poly(aa[::-1],c,grp);poly(bb,c,grp)
 def panel(start,axis,across,length,width,rows,cgrp):
  # A complete visible grid, not a solid blue rectangle.
  start=N(start);axis=unit(N(axis));across=unit(N(across));normal=unit(np.cross(axis,across))
  def p(a,b,z=0):return start+axis*a+across*b+normal*z
  for j in range(rows):
   for k in range(2):
    l=j*length/rows;r=(j+1)*length/rows
    b=-width/2+k*width/2;v=b+width/2
    c=tint(cell,.93+.09*((j+2*k)%4))
    poly([p(l,b),p(r,b),p(r,v),p(l,v)],c,cgrp)
  for off in (-width/2,width/2):
   rod(p(0,off),p(length,off),.011,frame,cgrp,5)
  for l in (0,length):
   rod(p(l,-width/2),p(l,width/2),.009,frame,cgrp,5)
 # Spent S-IVB orbital workshop, external thermal cover and micrometeoroid shield.
 rod((-1.86,0,0),(.56,0,0),.465,silver,0,28)
 rod((-1.94,0,0),(-1.82,0,0),.453,dark,0,24)
 for x in (-1.77,-1.45,-1.13,-.78,-.44,-.1,.24,.46):
  rod((x-.014,0,0),(x+.014,0,0),.472,dark,0,26)
 # The replacement parasol drapes obliquely over the workshop.
 for i in range(9):
  th=.20+i*math.pi/11;th2=th+math.pi/11
  for j in range(3):
   l=-1.68+j*.64;r=l+.63
   def silk(xx,phi):return (xx,.49*math.cos(phi),.5*math.sin(phi))
   poly([silk(l,th),silk(r,th),silk(r,th2),silk(l,th2)],tint(gold,.86+.08*((i+j)%4)),0)
 rod((.55,0,0),(.81,0,0),.46,pale,0,24,rb=.32)
 rod((.79,0,0),(1.40,0,0),.32,silver,0,24)
 for x in (.81,.95,1.24,1.41):rod((x-.025,0,0),(x+.025,0,0),.333,dark,0,20)
 rod((1.41,0,0),(1.75,0,0),.32,silver,0,20,rb=.21)
 rod((1.75,0,0),(1.81,0,0),.19,dark,0,20)
 # One workshop solar wing. Opposite wing was lost at launch.
 rod((-.67,-.30,.05),(-.67,-.70,.05),.045,frame,1)
 panel((-.67,-.68,.05),(0,-.72,-.86),(1,0,-.04),2.44,.76,8,1)
 # Apollo Telescope Mount and its four independently recognisable cross-shaped arrays.
 hub=N((1.02,.07,.92));u=unit(N((.89,.44,.12)));v=unit(np.cross(N((-.51,.84,.41)),u))
 u,v=unit(.74*u+.67*v),unit(-.67*u+.74*v)
 n=unit(np.cross(u,v))
 for x in (.63,1.36):
  for y in (-.21,.21):
   rod((x,y,.19),hub+u*(.17 if x>1. else -.17)+v*(.15 if y>.0 else -.15),.026,frame,2,6)
 rod(hub-n*.16,hub+n*.18,.245,pale,2,9)
 for j,ax in enumerate((u,v,-u,-v)):
  across=unit(np.cross(n,ax))
  rod(hub+ax*.12,hub+ax*.34,.032,gold,2,6)
  panel(hub+ax*.30,ax,across,1.28,.37,6,2+j)
 rod(hub+n*.19,hub+n*.25,.117,dark,2,10)
 return polys

def draw(im,t,center,scale,breakup):
 d=ImageDraw.Draw(im)
 # The view is held steady; one gentle body rotation carries the shapes during entry.
 world=rotz(-.13+.23*t)@roty(.18)@rotx(-.19)
 viewdir=unit(N((.37,-.81,.52)));right=unit(np.cross(N((0,0,1.)),viewdir));up=unit(np.cross(viewdir,right))
 light=unit(N((-.48,-.32,.81)));items=[];shifts=[(0,0,0),(-.28,-.55,.15),(.35,.22,.58),(.10,.66,.86),(-.35,.17,.57),(.49,-.30,.67)]
 for vv,c,k in parts():
  q=vv@world.T+N(shifts[k])*breakup
  normal=unit(np.cross(q[1]-q[0],q[2]-q[0]))
  # Sheet solar arrays are two-sided; rib shading changes with geometry.
  if np.dot(normal,viewdir)<0:normal=-normal
  diffuse=.65+.34*max(0,np.dot(normal,light))+.09*max(0,np.dot(normal,viewdir))
  cc=tint(c,diffuse)
  if breakup>.5 and k:cc=tuple(round(a*(1-.20*breakup)+b*.20*breakup) for a,b in zip(cc,(244,158,71)))
  uv=np.column_stack((center[0]+scale*(q@right),center[1]-scale*(q@up)))
  is_cell=c[2]>c[1]>c[0] and c[0]<80 and c[2]>=95
  items.append((np.mean(q@viewdir),[tuple(p) for p in uv],cc,is_cell))
 for _,uv,c,is_cell in sorted(items,key=lambda q:q[0]):d.polygon(uv,fill=c,outline=(144,152,147) if is_cell else None)
