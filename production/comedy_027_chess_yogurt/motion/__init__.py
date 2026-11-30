"""1978 chess-table inserts. frame('signal'|'rule'|'score', progress, ru_bool) -> 720x1280 RGB."""
import json, math
from pathlib import Path
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

P=Path(__file__).resolve().parent
W,H=720,1280
ivory=(247,230,185)
deep=(24,45,43)
violet=(133,74,135)
gold=(242,199,112)
@lru_cache
def font(size,face='bold'):
 p={'bold':'open-sans/OpenSans-Bold.ttf','normal':'open-sans/OpenSans-Regular.ttf','medium':'open-sans/OpenSans-Semibold.ttf','mono':'liberation/LiberationMono-Bold.ttf','serif':'dejavu/DejaVuSerifCondensed-Bold.ttf'}[face]
 return ImageFont.truetype('/usr/share/fonts/truetype/'+p,size)
@lru_cache
def coords():return json.loads((P/'coordinates.json').read_text())
@lru_cache
def plate(key):
 im=Image.open(P/(key+'.jpg')).convert('RGB')
 # Camera finish: restrained edge falloff and warm highlights. The physical
 # materials carry their own microtexture and shadows from the rendered scene.
 a=np.asarray(im).astype('float32');y,x=np.ogrid[0:H,0:W]
 edge=np.minimum(1,((x-348)/540)**2*.20+((y-578)/880)**2*.32)
 lower=np.clip((y-889)/350,0,1);mult=1-.27*edge-.25*lower
 a*=mult[:,:,None]
 return Image.fromarray(a.clip(0,255).astype('uint8'))
def clamp(z):return max(0.,min(1.,z))
def ease(v):
 v=clamp(v);return v*v*(3-2*v)
def phase(t,a,b):return ease((t-a)/(b-a))
def text(d,xy,value,sz,fill,face='bold',anchor='mm'):
 d.text(xy,value,font=font(sz,face),fill=fill,anchor=anchor)
def gradtext(im,xy,value,sz,fill,face,alpha,anchor='mm'):
 if alpha<.01:return
 if alpha>.995:
  text(ImageDraw.Draw(im),xy,value,sz,fill,face,anchor);return
 layer=Image.new('RGBA',im.size);d=ImageDraw.Draw(layer)
 text(d,xy,value,sz,(*fill,round(255*alpha)),face,anchor);im.paste(layer,mask=layer.getchannel('A'))
def over(im,paint):im.paste(paint,mask=paint.getchannel('A'))
def path_at(p,until):
 p0,p1,p2,p3=p
 def pt(v):
  q=1-v;return tuple(int(q*q*q*p0[i]+3*q*q*v*p1[i]+3*q*v*v*p2[i]+v*v*v*p3[i]) for i in (0,1))
 return [pt(v) for v in np.linspace(0,until,max(2,int(102*until)))]
def line(d,p,fill,width):d.line(p,fill=fill,width=width,joint='curve')
@lru_cache(maxsize=2)
def signal_plate(ru):
 im=plate('signal').copy();d=ImageDraw.Draw(im)
 title='А если это сигнал?' if ru else 'Could it be a signal?'
 # A discrete field-note tab points to the physical board. It poses a question
 # before any investigative line can be read as an actual move or code.
 f=font(40,'serif');bw=round(f.getlength(title))+68
 cx=368;cy=206;shadow=Image.new('RGBA',im.size);s=ImageDraw.Draw(shadow)
 s.rounded_rectangle((cx-bw/2+3,cy-32+5,cx+bw/2+3,cy+33+5),radius=4,fill=(0,0,0,110))
 shadow=shadow.filter(ImageFilter.GaussianBlur(4));over(im,shadow);d=ImageDraw.Draw(im)
 d.rounded_rectangle((cx-bw/2,cy-32,cx+bw/2,cy+33),radius=4,fill=(227,214,179),outline=(158,139,102),width=2)
 text(d,(cx,cy-1),title,40,deep,'serif')
 return im
def signal(t,ru):
 im=signal_plate(ru).copy();v=coords();x,y=v['cup'];px,py=v['piece'];px+=32;py-=23
 # Moving pearl on a curved line leads from the actual glass to the hypothetical
 # annotation. The mark floats in a ring, not on a destination square.
 progress=phase(t,.11,.78);op=phase(t,0,.22)
 lay=Image.new('RGBA',(W,H));d=ImageDraw.Draw(lay)
 rad=39
 d.arc((x-rad,y-rad*.72,x+rad,y+rad*.72),155,155+int(322*op),fill=(255,224,164,225),width=4)
 p=((x+rad*.83,y+12),(x+159,y-25),(px-138,py-104),(px-38,py-4))
 path=path_at(p,progress)
 if progress>.002:
  line(d,[(xx+1,yy+2)for xx,yy in path],(12,20,21,145),5)
  line(d,path,(255,219,145,246),3)
  lx,ly=path[-1];d.ellipse((lx-4,ly-4,lx+4,ly+4),fill=(*ivory,255))
 z=phase(t,.58,.87)
 if z:
  rr=round(17+19*z)
  d.ellipse((px-rr,py-rr,px+rr,py+rr),fill=(*deep,round(229*z)),outline=(*gold,round(245*z)),width=3)
  text(d,(px,py-1),'?',int(29+19*z),(*ivory,round(255*z)),'serif')
 over(im,lay)
 return im
def dial(im,t):
 C=coords();cx,cy=C['dial'];rx=C['dial_x'][0]-cx;ry=cy-C['dial_y'][1];d=ImageDraw.Draw(im)
 # Both arms sweep onto a single explicit time. No countdown or chess time control is implied.
 def point(ang,rad):return (cx+rx*rad*math.sin(ang),cy-ry*rad*math.cos(ang))
 for n in range(1,13):
  a=n*math.tau/12;text(d,point(a,.65),str(n),max(16,round(rx*.16)),(49,52,43),'serif')
 minute=11+4*phase(t,.01,.41);hour=7+minute/60
 for a,length,w in [(hour*math.tau/12,.47,10),(minute*math.tau/60,.72,7)]:
  sx,sy=point(a,-.105);ex,ey=point(a,length)
  line(d,[(sx+2,sy+2),(ex+2,ey+2)],(137,126,105),w+1)
  line(d,[(sx,sy),(ex,ey)],(40,45,43),w)
  line(d,[(cx,cy),point(a,length*.72)],(183,156,100),max(2,w//3))
 d.ellipse((cx-7,cy-7,cx+7,cy+7),fill=(160,125,66),outline=(72,65,48),width=2)
def rule(t,ru):
 im=plate('rule').copy();dial(im,t);d=ImageDraw.Draw(im);v=coords()
 # The type sits on the 3D paper in the desk blotter; headings, numbers and
 # corrections are in the actual language of the version and remain above the subtitle zone.
 left,top=v['paper_nw'];right,bottom=v['paper_se'];left+=17;right-=14
 darkink=(41,49,48);muted=(78,83,72);linecol=(156,143,114)
 head='Порядок подачи' if ru else 'Yogurt service'
 text(d,(left,top+16),head,35,darkink,'serif','lm')
 d.line((left,top+45,right,top+45),fill=linecol,width=2)
 y0=top+85
 gain=phase(t,0,.20)
 gradtext(im,(left,y0),'19:15',49,darkink,'mono',.5+.5*gain,'lm')
 gradtext(im,(left+174,y0+1),'время подачи' if ru else 'delivery time',26,muted,'normal',.5+.5*gain,'lm')
 y1=top+160;g=phase(t,.23,.47);d=ImageDraw.Draw(im)
 if g:
  layer=Image.new('RGBA',(W,H));dd=ImageDraw.Draw(layer);cx=left+14
  dd.ellipse((cx-12,y1-12,cx+12,y1+12),fill=(*violet,round(255*g)),outline=(76,50,72,round(255*g)),width=2)
  over(im,layer)
  gradtext(im,(left+39,y1),'Фиолетовый йогурт' if ru else 'Purple yogurt',30,darkink,'medium',g,'lm')
 d=ImageDraw.Draw(im);d.line((left,top+201,right,top+201),fill=linecol,width=1)
 g=phase(t,.47,.68)
 gradtext(im,(left,top+243),'Другой цвет?' if ru else 'Another color?',32,(102,56,76),'serif',g,'lm')
 g=phase(t,.62,.83)
 # The instruction was to notify the referee beforehand; no written form is assumed.
 for j,w in enumerate(['Сообщить арбитру','до начала партии.'] if ru else ['Tell the chief arbiter','before the game.']):
  gradtext(im,(left,top+291+j*37),w,28,darkink,'medium',g,'lm')
 return im
@lru_cache(maxsize=16)
def digit(number):
 im=Image.new('RGBA',(150,180));d=ImageDraw.Draw(im)
 text(d,(75,90),str(number),151,ivory,'mono');return im
def flip(im,x,y,value,g):
 # One blank mechanical leaf swings over to its final true value.
 flat=digit(value);w,h=flat.size
 if g<=0:return
 if g<.998:
  upper=flat.crop((0,0,w,h//2));lower=flat.crop((0,h//2,w,h));k=phase(g,.0,.65)
  if k:
   v=max(1,round(k*h/2));top=upper.resize((w,v),Image.Resampling.BICUBIC);im.paste(top,(round(x-w/2),round(y-v)),top)
  k=phase(g,.32,1)
  if k:
   v=max(1,round(k*h/2));down=lower.resize((w,v),Image.Resampling.BICUBIC);im.paste(down,(round(x-w/2),round(y)),down)
 else:im.paste(flat,(round(x-w/2),round(y-h/2)),flat)
 d=ImageDraw.Draw(im);d.line((x-w*.42,y,x+w*.42,y),fill=(26,31,28),width=3)
def score(t,ru):
 im=plate('score').copy();v=coords();d=ImageDraw.Draw(im)
 text(d,v['s_comp'],'ПОБЕДЫ' if ru else 'WINS',30,ivory,'medium')
 for k,label in [('l','КАРПОВ' if ru else 'KARPOV'),('r','КОРЧНОЙ' if ru else 'KORCHNOI')]:
  text(d,v['s_name_'+k],label,31,(51,53,47),'bold')
 pts=[v['s_num_l'],v['s_num_r']]
 for j,(value,pos) in enumerate(zip([6,5],pts)):
  flip(im,*pos,value,phase(t,-.1+j*.09,.39+j*.09))
 z=phase(t,.35,.62)
 gradtext(im,v['s_draws'],'21 НИЧЬЯ' if ru else '21 DRAWS',35,(44,55,50),'bold',z)
 z=phase(t,.50,.78)
 gradtext(im,v['s_games'],'32 партии' if ru else '32 games',31,ivory,'normal',z)
 return im
SCENES={'signal':signal,'rule':rule,'score':score}
def frame(key,t,ru=True):
 return SCENES[key](clamp(float(t)),ru in (True,'ru','RU'))
