"""Original bilingual science inserts. frame(key, normalized_time, russian) -> RGB 720 x 1280."""
import json,math
from pathlib import Path
from functools import lru_cache
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from . import lattice
from .lattice import p,smooth,txt
P=Path(__file__).resolve().parent;W,H=720,1280
@lru_cache(maxsize=8)
def plate(n):
 ext='jpg'if n in ['base','award']else'png'
 return Image.open(P/f'{n}_final.{ext}').copy()
@lru_cache(maxsize=2)
def settings(n):return json.loads((P/f'{n}.json').read_text())
@lru_cache(maxsize=1)
def fish_sprite():
 im=plate('fish').convert('RGBA');ab=im.getchannel('A');bounds=ab.point(lambda x:x if x>10 else 0).getbbox();bounds=(max(0,bounds[0]-7),max(0,bounds[1]-7),min(W,bounds[2]+8),min(H,bounds[3]+8))
 obj=im.crop(bounds)
 # Diffuse contact shadow, attached to the specimen carrier.
 a=obj.getchannel('A').filter(ImageFilter.GaussianBlur(2)).point(lambda v:round(v*.24))
 layer=Image.new('RGBA',(obj.width+6,obj.height+8));sh=Image.new('RGBA',obj.size,(13,34,40));sh.putalpha(a);layer.alpha_composite(sh,(2,4));layer.alpha_composite(obj)
 return layer,bounds
@lru_cache(maxsize=1)
def front():
 im=plate('front');a=im.getchannel('A');b=a.point(lambda v:v if v>8 else 0).getbbox();return im.crop(b),b
@lru_cache(maxsize=1)
def near_housing():
 # Reapply the opaque near lower quarter of the precisely modeled gantry.
 # An alpha sphere or approximate rectangle would hide the fish before it reaches the bore.
 loc=np.array([-6.15,-12,5.22]);look=np.array([-.18,0,1.75]);forward=look-loc;forward/=np.linalg.norm(forward)
 right=np.cross(forward,[0,0,1.]);right/=np.linalg.norm(right);up=np.cross(right,forward);scale=1280/8.75
 def project(x,a,r):
  world=np.array([x,r*math.cos(a),1.93+r*math.sin(a)])-look
  return (2*(360+np.dot(world,right)*scale),2*(640-np.dot(world,up)*scale))
 mask=Image.new('L',(W*2,H*2));d=ImageDraw.Draw(mask)
 for xa,xb,ri,ro in [(.52,2.48,1.055,1.84),(.44,.61,1.015,1.86),(.54,2.49,.995,1.075)]:
  prev=None
  for a in np.linspace(math.pi*1.01,1.5*math.pi,49):
   pts=[project(x,float(a),r) for x,r in [(xa,ri),(xa,ro),(xb,ro),(xb,ri)]]
   d.polygon(pts,fill=255)
   if prev:
    for j in range(4):d.polygon([pts[j],prev[j],prev[(j+1)%4],pts[(j+1)%4]],fill=255)
   prev=pts
 mask=mask.resize((W,H),Image.Resampling.LANCZOS);b=mask.getbbox()
 cover=plate('base').crop(b).convert('RGBA');cover.putalpha(mask.crop(b));return cover,b
@lru_cache(maxsize=1)
def scanbase():return plate('base').convert('RGBA')
def scan(t,ru):
 im=scanbase().copy();v=settings('model');dx,dy=v['translation']
 k=p(t,.025,.90);dist=-.075+1.49*k
 spr,box=fish_sprite();x=box[0]+dx*dist;y=box[1]+dy*dist
 ix=math.floor(x);iy=math.floor(y);dx=x-ix;dy=y-iy
 if dx+dy>.02:spr=spr.transform(spr.size,Image.Transform.AFFINE,(1,0,-dx,0,1,-dy),Image.Resampling.BILINEAR)
 im.alpha_composite(spr,(ix,iy));cover,cb=near_housing();im.paste(cover,(cb[0],cb[1]),cover);f,b=front();im.alpha_composite(f,(b[0],b[1]))
 # A temporary leader identifies the copper windings in the cut wall. Nothing in the
 # scanner scene predicts or displays the later statistical result.
 a=p(t,.08,.35);lay=Image.new('RGBA',(W,H));d=ImageDraw.Draw(lay);xx,yy=629,477
 path=[(xx,yy),(577,353),(500,353)];d.line(path,fill=(20,35,39,round(160*a)),width=5,joint='curve');d.line(path,fill=(242,227,175,round(228*a)),width=2,joint='curve')
 d.ellipse((xx-4,yy-4,xx+4,yy+4),fill=(248,222,162,round(238*a)))
 lab='Катушки томографа'if ru else'Scanner coils'
 ft=lattice.font(31);size=ft.getlength(lab);r=502;l=r-size-22
 d.rounded_rectangle((l,330,r,375),6,fill=(25,50,57,round(217*a)))
 d.text((r-10,352),lab,font=ft,fill=(244,240,219,round(255*a)),anchor='rm')
 im.alpha_composite(lay);return im.convert('RGB')
@lru_cache
def awardplate():
 img=plate('award').convert('RGB');a=np.asarray(img).astype('float32')
 y,x=np.ogrid[:H,:W];v=np.maximum(0,1-(((x-350)/630)**2+((y-615)/900)**2))*.13+.85
 return Image.fromarray(np.uint8(np.clip(a*v[:,:,None],0,255)))
@lru_cache(maxsize=1)
def awardmask():
 # Matte from the existing colored surfaces in the bounded sculpture silhouette,
 # not a glow around the outside of the trophy.
 a=np.asarray(awardplate()).astype(float);y,x=np.mgrid[0:H,0:W]
 mask=np.clip((a[:,:,0]-a[:,:,2]-12)/30,0,1)*np.clip((a[:,:,0]-90)/45,0,1)
 mask*=np.clip((y-434)/24,0,1)*np.clip((741-y)/25,0,1)
 return mask.astype('float32')
def prize(t,ru):
 im=awardplate().copy();d=ImageDraw.Draw(im)
 # A single moving lamp passes over the folded paper silhouette during its reveal.
 a=p(t,.0,.84);x=np.arange(W)[None,:];sweep=np.exp(-((x-(-180+1120*a))/104)**2)*awardmask()
 if sweep.max()>.012:
  lum=np.int16(sweep*23);img=np.array(im,dtype='int16');img+=lum[:,:,None];im=Image.fromarray(img.clip(0,255).astype('uint8'));d=ImageDraw.Draw(im)
 # The material plaque receives the actual year. Stage typography identifies the prize.
 xx,yy=settings('award_coords')['inscr'];txt(d,(xx,yy-1),'2012',39,(68,54,46))
 if ru:main='Шнобелевская премия';sub='по нейронаукам'
 else:main='Ig Nobel Prize';sub='in Neuroscience'
 # All real identifying information is visible even on the earliest frames, growing
 # in local contrast as the paper catches light.
 g=.72+.28*p(t,0,.26);h=.49+.51*p(t,.12,.48);lay=Image.new('RGBA',(W,H));dd=ImageDraw.Draw(lay)
 txt(dd,(360,276),main,50,(255,239,194,round(255*g)))
 txt(dd,(360,344),sub,39,(237,227,212,round(255*h)),bold=False)
 im.paste(lay,mask=lay.getchannel('A'));return im
def frame(key,t,ru=True):
 t=max(0,min(1,float(t)));ru=ru in (True,'ru','RU')
 if key=='scan':return scan(t,ru)
 if key=='voxels':return lattice.voxels(t,ru)
 if key in ('correction','signal','null'):return lattice.correction(t,ru,key if key!='correction' else None)
 if key=='prize':return prize(t,ru)
 raise KeyError(key)
