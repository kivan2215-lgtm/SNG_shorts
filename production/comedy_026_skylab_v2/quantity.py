"""Skylab on an Esperance counter scale. frame(t, ru) returns a vertical RGB image."""
import math
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 720, 1280
S = 1.5
SW, SH = int(W * S), int(H * S)
FONT_DIR = Path('/usr/share/fonts/truetype/dejavu')
TAU = 2 * math.pi


def ease(a, b, t):
    u = min(1., max(0., (t - a) / (b - a)))
    return u * u * (3. - 2. * u)


def sw(v):
    return max(1, round(S * v))


def points(seq):
    return [(round(x * S), round(y * S)) for x, y in seq]


def box(rect):
    return tuple(round(v * S) for v in rect)


def polygon(d, coords, fill, outline=None, width=1):
    p = points(coords)
    d.polygon(p, fill=fill)
    if outline:
        d.line(p + [p[0]], fill=outline, width=sw(width), joint='curve')


def line(d, coords, color, width=1):
    d.line(points(coords), fill=color, width=sw(width), joint='curve')


def oval(d, rect, fill, outline=None, width=1):
    d.ellipse(box(rect), fill=fill, outline=outline, width=sw(width))


def rr(d, rect, r, fill, outline=None, width=1):
    d.rounded_rectangle(box(rect), radius=sw(r), fill=fill, outline=outline, width=sw(width))


@lru_cache(maxsize=64)
def font(px, mono=False):
    name = 'DejaVuSansMono-Bold.ttf' if mono else 'DejaVuSansCondensed-Bold.ttf'
    return ImageFont.truetype(str(FONT_DIR / name), sw(px))


def label(d, xy, text, size, color, anchor='mm', mono=False):
    d.text(points([xy])[0], text, fill=color, font=font(size, mono), anchor=anchor, stroke_width=0)


def fastener(d, x, y, r=5, turn=-.55):
    oval(d, (x-r, y-r, x+r, y+r), '#302d25', '#b2a07b', .8)
    oval(d, (x-r+1, y-r+1, x+r-1, y+r-1), '#7d7c65')
    u = r * .61 * math.cos(turn); v = r * .61 * math.sin(turn)
    line(d, [(x-u,y-v),(x+u,y+v)], '#3d3a2f', 1.5)
    line(d, [(x-u,y-v+.9),(x+u,y+v+.9)], '#b7ad93', .7)


def pegboard(d):
    # A timber-handled try square, a feeler gauge and a bent wire hook, deliberately out of focus.
    for x in range(18, 716, 26):
        for y in range(17, 378, 27):
            oval(d,(x-1.3,y-1.1,x+1.3,y+1.2),'#332f26')
    line(d,[(596,-15),(608,20),(608,55)],'#212d29',4)
    polygon(d,[(586,42),(607,46),(566,181),(549,176)],'#403e31','#827e60',1.2)
    polygon(d,[(561,162),(660,188),(652,206),(553,182)],'#929486','#3b4138',1.2)
    for i in range(11):
        x=568+i*7
        line(d,[(x,166+(x-561)*.26),(x-2,172+(x-561)*.26)],'#4a5046',1)
    line(d,[(650,0),(658,24),(653,51)],'#2a3530',4)
    polygon(d,[(646,52),(660,55),(641,120),(635,124),(630,119)],'#57594b','#848875')
    # Side profile of an early anglepoise lamp as practical lighting, not a title card.
    line(d,[(-5,82),(53,50),(126,98)],'#151d1a',11)
    line(d,[(5,71),(52,43),(127,89)],'#92947a',3)
    line(d,[(0,86),(51,58),(124,107)],'#38463e',4)
    oval(d,(42,39,64,61),'#46534a','#ac9f80',2)
    fastener(d,53,50,4)
    polygon(d,[(116,86),(136,88),(157,117),(173,128),(170,139),(94,157),(87,152),(106,126)],'#546256','#24342c',2)
    line(d,[(90,151),(100,151),(165,136),(172,132)],'#d1b68a',3)


@lru_cache(maxsize=1)
def background():
    # Single, repeatable tabletop grain; the background does not crawl between frames.
    rng = np.random.default_rng(1979)
    y,x = np.mgrid[0:SH,0:SW] / S
    spot = np.exp(-((x-321)/430)**2 - ((y-344)/541)**2)
    vign=np.clip(np.abs((x-360)/392)**1.7+np.maximum((y-958)/490,0)**1.6,0,1)
    wall=np.stack([31+54*spot-6*vign,37+53*spot-7*vign,31+38*spot-6*vign],-1)
    wood=np.exp(-((y-540)/560)**2)*np.exp(-((x-316)/570)**2)
    vein = 1.55*np.sin(y*.29+.86*np.sin(x*.009+y*.015))+.68*np.sin(y*1.4+x*.007)
    desk=np.stack([36+58*wood+vein,30+43*wood+vein*.81,24+29*wood+vein*.75],-1)
    horizon = np.clip((y-405)/8,0,1)[...,None]
    rgb=wall*(1-horizon)+desk*horizon+rng.normal(0,.92,(SH,SW,1))
    base=Image.fromarray(np.clip(rgb,0,255).astype('uint8'))
    d=ImageDraw.Draw(base)
    pegboard(d)
    line(d,[(0,404),(720,404)],'#38382d',3)
    line(d,[(0,414),(720,414)],'#a58d63',1)
    # Workbench front joins. Empty foreground remains readable under subtitles.
    for yp in [590,798,1045]:
        line(d,[(0,yp),(720,yp+5)],'#332c23',1.7)
        line(d,[(0,yp+2),(720,yp+7)],'#665840',.8)
    # A discreet clipped construction sketch on the wall.
    polygon(d,[(478,72),(613,91),(595,210),(461,193)],'#756c52','#353c31',1)
    for yt in [99,106,114,123,135,143,155,169,182]:
        line(d,[(476,yt),(596,yt+17)],'#908469',.7)
    for xx in range(482,600,15):
        line(d,[(xx,94+(xx-475)*.14),(xx-14,190+(xx-475)*.14)],'#898068',.7)
    pts=[(497,150),(520,139),(541,140),(558,131),(573,131)]
    line(d,pts,'#444e44',2)
    oval(d,(520,121,548,151),None,'#4e564a',1)
    line(d,[(512,154),(552,120)],'#50594b',1.5)
    polygon(d,[(525,75),(555,79),(552,93),(522,89)],'#3d4c40','#9e9a79',1)
    # Back-wall elements are background; the model in front remains sharply resolved.
    base=base.filter(ImageFilter.GaussianBlur(S*.9))
    return base


def metal_pan(d):
    # Cast-iron base and enamel front, in shallow cabinet perspective.
    shadow=[(75,904),(108,852),(570,845),(683,892),(654,936),(111,941)]
    polygon(d,shadow,'#2f2e24')
    polygon(d,[(93,771),(154,723),(565,721),(628,764),(615,890),(103,896)],'#303e37','#232a25',3)
    for yy in range(768,890):
        k=(yy-768)/122
        col=(round(89-35*k),round(104-38*k),round(84-30*k))
        line(d,[(93+(yy-768)*.077,yy),(628-(yy-768)*.103,yy-3)],col,1.2)
    line(d,[(104,892),(615,887),(614,878)],'#232a24',5)
    line(d,[(102,883),(614,880)],'#99957a',1.6)
    for x in (115,593):
        rr(d,(x,892,x+26,903),3,'#242d28','#827958',1)
    polygon(d,[(94,767),(151,727),(567,727),(630,764),(590,777),(126,780)],'#737a64','#3a463e',2)
    line(d,[(116,769),(149,745),(572,743),(609,763)],'#a29f82',1.5)
    # Platform linkage and a brass balance pivot.
    polygon(d,[(264,716),(454,716),(441,742),(284,747)],'#5f6450','#333c32',2)
    for xx in [281,429]:
        rr(d,(xx,692,xx+14,740),4,'#8c947d','#38463c',2)
        for yy in [701,709,717]:line(d,[(xx+2,yy),(xx+12,yy)],'#bcb598',1)
    oval(d,(289,728,430,751),'#3c4840','#a49d7c',2)
    # Upright rear rim of the scale plate.
    oval(d,(51,632,662,743),'#686c5b','#292e29',3)
    oval(d,(50,622,661,728),'#b4ae8c','#4e5549',2)
    oval(d,(55,620,657,713),'#b2b094','#d9cfac',2)
    oval(d,(68,629,646,703),'#919682','#ded6ae',1.5)
    # Etched scale pan lines reflect the overhead lamp.
    d.arc(box((64,621,651,717)),10,166,fill='#ece2bd',width=sw(2))
    d.arc(box((78,635,638,697)),195,336,fill='#b6b79d',width=sw(1.3))
    for xx in (112,610):
        for yy in (788,865):fastener(d,xx,yy,4.2)


def shade(rgb,k):
    return tuple(min(255,max(0,round(v*k))) for v in rgb)


# The model is assembled from six rigid components and small fasteners. Drawing order
# comes from real orthographic camera depth rather than flat sprite order.
L=np.array([-.42,-.69,.90]);L=L/np.linalg.norm(L)
EX=np.array([.945,.327,0.]);EY=np.array([.188,-.542,-.819]);EZ=np.cross(EX,EY)
# The nearest surfaces have positive Z and negative Y.
EDEP=-EZ
ORIG=np.array([354.,497.])
U=67.
parts=[]
def poly3(part,points_,color,edge=None,thick=1):
    parts.append((part,np.asarray(points_,float),color,edge,thick))
def line3(part,pts,color,thick=1):poly3(part,pts,color,'line',thick)
def cyl(part,cy,r,len_y,color,n=24,r2=None):
    cx,y,cz=cy;r2=r if r2 is None else r2;a=y-len_y/2;b=y+len_y/2
    ring1=np.array([(cx+r*math.cos(TAU*j/n),a,cz+r*math.sin(TAU*j/n)) for j in range(n)])
    ring2=np.array([(cx+r2*math.cos(TAU*j/n),b,cz+r2*math.sin(TAU*j/n)) for j in range(n)])
    for j in range(n):
        h=(j+1)%n
        p=[ring1[j],ring2[j],ring2[h],ring1[h]]
        mid=TAU*(j+.5)/n;nv=np.array([math.cos(mid),0,math.sin(mid)])
        k=.68+.34*np.dot(nv,L)+.16*abs(math.sin(mid)*math.cos(mid*2))
        poly3(part,p,shade(color,k))
    poly3(part,ring1[::-1],shade(color,.81));poly3(part,ring2,shade(color,1.11))
def rod(part,a,b,r,co,n=7):
    a=np.array(a,float);b=np.array(b,float);v=b-a;v/=np.linalg.norm(v)
    q=np.array([0.,1.,0.]) if abs(v[1])<.83 else np.array([1.,0.,0.])
    q=np.cross(v,q);q/=np.linalg.norm(q);w=np.cross(v,q)
    ra=np.array([a+r*(q*math.cos(TAU*j/n)+w*math.sin(TAU*j/n)) for j in range(n)])
    rb=ra+(b-a)
    for j in range(n):
        h=(j+1)%n;normal=q*math.cos(TAU*(j+.5)/n)+w*math.sin(TAU*(j+.5)/n)
        poly3(part,[ra[j],rb[j],rb[h],ra[h]],shade(co,.76+.29*np.dot(normal,L)))
    poly3(part,rb,shade(co,1.07));poly3(part,ra[::-1],shade(co,.82))
def panel(part,start,axis,span,length,z,columns=3,rows=6):
    axis=np.array(axis,float);axis/=np.linalg.norm(axis);su=np.array([-axis[1],axis[0]])
    st=np.array(start,float)
    def p(a,u,h):v=st+a*axis+u*su;return [v[0],v[1],z+h]
    poly3(part,[p(0,-span/2,.025),p(length,-span/2,.025),p(length,span/2,.025),p(0,span/2,.025)],(99,98,67),'#4c4d40',1)
    for i in range(rows):
        for j in range(columns):
            a0=.04+i*(length-.08)/rows;b0=.04+(i+1)*(length-.08)/rows-.014
            c0=-span/2+.026+j*(span-.052)/columns;d0=-span/2+.026+(j+1)*(span-.052)/columns-.013
            sh=((i*13+j*3)%10)/10
            co=(int(42+14*sh),int(68+16*sh),int(78+25*sh))
            poly3(part,[p(a0,c0,.037),p(b0,c0,.037),p(b0,d0,.037),p(a0,d0,.037)],co)
            line3(part,[p(a0+.007,c0+.005,.041),p(b0-.008,c0+.005,.041)],'#799295',.55)
    rod(part,p(-.27,0,.014),p(.025,0,.014),.047,(181,160,104))
for y,r,l,co in [(-1.20,.65,2.15,(172,133,75)),(-2.27,.625,.12,(151,155,128)),(-2.37,.51,.18,(162,166,145)),(-.07,.65,.21,(205,184,131))]:
    cyl('drum',(0,y,0),r,l,co,n=30)
for yy in [-2.17,-1.95,-1.44,-.92,-.40,-.19]:
    cyl('drum',(0,yy,0),.661,.028,(220,194,129),n=32)
for j in range(19):
    a=TAU*j/19; x=.658*math.cos(a);z=.658*math.sin(a)
    line3('drum',[(x,-2.19,z),(x,-.17,z)],'#aa9768',.8)
# Crumpled gold workshop thermal blanket, not a fictitious smooth rocket fuselage.
for i in range(27):
    a=.15+(.097*i)%2.7; y=-2.02+(i*.277)%1.74
    pts=[]
    for q in range(4):
        theta=a+.08*math.sin(i*2+q*.9);r=.675
        pts.append([r*math.cos(theta),y+.065*q,r*math.sin(theta)])
    line3('drum',pts,'#cfb077' if i%2 else '#7a6643',.9)
cyl('neck',(0,.38,0),.49,.74,(183,185,156),24)
cyl('neck',(0,.90,0),.52,.33,(173,175,157),24,.38)
cyl('neck',(0,1.23,0),.35,.38,(137,153,146),22)
for yy,r in [(.08,.50),(.42,.5),(.70,.49),(1.16,.36),(1.43,.31)]:
    cyl('neck',(0,yy,0),r,.045,(231,215,174),24)
for j in range(7):
    th=TAU*j/7
    rod('neck',(.49*math.cos(th),.08,.49*math.sin(th)),(.41*math.cos(th+.55),.77,.41*math.sin(th+.55)),.023,(128,132,110))
# Apollo Telescope Mount with the four recognizable X-array paddles.
cyl('atm',(-.36,.83,.54),.33,.67,(122,130,114),16)
cyl('atm',(-.36,.48,.54),.34,.075,(210,198,151),22)
for j,(ax,ay) in enumerate([(.66,.75),(-.66,.75),(-.66,-.75),(.66,-.75)]):
    cx=-.36;cy=.90
    rod('arm'+str(j),(cx+ax*.18,cy+ay*.18,.72),(cx+ax*.57,cy+ay*.57,.72),.052,(181,168,118))
    panel('arm'+str(j),(cx+ax*.56,cy+ay*.56),(ax,ay),.36,1.65,.72,2,7)
# Single remaining workshop wing, running sideways separately from the four telescope paddles.
rod('wing',(.54,-1.17,.04),(1.10,-1.17,.04),.074,(162,154,113))
panel('wing',(1.07,-1.17),(1,0),.87,1.78,.035,4,6)
# Mechanical fasteners are deliberately generic in the exploded joke, without assigning a debris count.
for j in range(6):
    nm='bolt'+str(j); xx=-.50+.16*j;yy=-1.46+.08*(j%2);zz=.15+.012*j
    rod(nm,(xx,yy,zz),(xx+.035,yy+.26,zz),.044,(169,172,149),9)
    rod(nm,(xx-.013,yy-.04,zz),(xx+.01,yy+.055,zz),.088,(194,180,134),6)
    for i in range(3):rod(nm,(xx+.015,yy+.10+i*.044,zz),(xx+.02,yy+.119+i*.044,zz),.050,(114,121,106),8)

# Relative offsets in the exploded view.
OFF={'drum':(-.68,-.64,-.13),'neck':(.29,1.20,.17),'atm':(-.49,.72,.32),
     'arm0':(.44,.98,.29),'arm1':(-.72,1.04,.20),'arm2':(-.92,-.15,.07),'arm3':(.60,-.34,.11),
     'wing':(1.00,-.96,.13)}
for j,(xx,yy,zz) in enumerate([(-2.50,-1.1,.08),(-2.40,-.45,.08),(-2.32,.14,.115),(.90,-1.15,-.06),(1.31,-1.62,-.08),(1.62,-2.0,-.1)]):
    OFF['bolt'+str(j)]=(xx,yy,zz)
GEOMETRY=[]
for part,verts,col,edge,thick in parts:
    uv=np.stack((verts@EX,verts@EY),axis=1)*U
    depth=float(np.mean(verts@EDEP))
    GEOMETRY.append((part,uv,depth,col,edge,thick))
def draw_model(im,t,exp):
    d=ImageDraw.Draw(im)
    nudges={}
    for k,off in OFF.items():
        v=np.array(off,float)*exp
        # The assembled unit rests as a single entity with a delicate gimbal rebound.
        bounce=math.sin(17*max(0,t-.83))*math.exp(-22*max(0,t-.83))*3. if .83<t<1 else 0.
        nudges[k]=(np.array([np.dot(v,EX)*U,np.dot(v,EY)*U+bounce]),float(np.dot(v,EDEP)))
    # Soft projected contact shadows on the platter.
    sh=Image.new('RGBA',im.size);sd=ImageDraw.Draw(sh)
    oval(sd,(182,650,515,687),(30,35,29,100))
    if exp>0.1:
        for i in range(3):oval(sd,(91+i*33,650+i*4,162+i*33,669+i*4),(34,38,31,int(60*exp)))
    sh=sh.filter(ImageFilter.GaussianBlur(sw(6)));im.paste(sh,(0,0),sh)
    d=ImageDraw.Draw(im);drawlist=[]
    for part,uv,depth,c,edge,w in GEOMETRY:
        shift,dz=nudges[part];p=uv+ORIG+shift
        if part.startswith('bolt') and exp<.13:continue
        drawlist.append((depth+dz+(.004 if edge=='line' else 0),p,c,edge,w))
    drawlist.sort(key=lambda item:item[0])
    for _,p,c,edge,w in drawlist:
        coords=[(round(a*S),round(b*S)) for a,b in p]
        if edge=='line':
            d.line(coords,fill=c,width=sw(w),joint='curve')
        else:
            d.polygon(coords,fill=c)
            if edge:d.line(coords+[coords[0]],fill=edge,width=sw(w),joint='curve')


def roller(d,x,y,pos):
    # Each roller face moves behind a narrow aperture. No numerical count for fragments is suggested.
    ww=91;hh=76
    rr(d,(x-5,y-5,x+ww+5,y+hh+5),9,'#312d23','#aaa07f',2)
    sub=Image.new('RGB',(sw(ww),sw(hh)));q=ImageDraw.Draw(sub)
    for i in range(sw(hh)):
        yy=i/S;v=26+int(13*math.sin(math.pi*yy/hh))
        q.line((0,i,sw(ww),i),fill=(v,v+3,v-1))
    for idx,ch in enumerate(['1','?','1']):
        yy=hh/2+(idx-pos)*hh
        if -hh/2<yy<hh*1.5:
            label(q,(ww/2,yy-1),ch,61,'#f2dfaf',mono=True)
            line(q,[(5,yy+hh/2-1),(ww-5,yy+hh/2-1)],'#141c18',2)
    d._image.paste(sub,(round(x*S),round(y*S)))
    d.line(points([(x,y+1),(x+ww,y+1)]),fill='#72745c',width=sw(1))
    d.line(points([(x+3,y+hh-2),(x+ww-3,y+hh-2)]),fill='#101813',width=sw(2))


def fascia(d,exp,rollerpos,ru):
    rr(d,(136,777,582,871),7,'#303d34','#aca182',2)
    rr(d,(143,782,575,865),6,'#526151','#27352c',1.8)
    for xq,yq in [(148,788),(570,788),(148,860),(570,860)]:fastener(d,xq,yq,2.8)
    # A selector lamp and two etched legends explain what the counter is counting, in either language.
    items=[('СТАНЦИЯ' if ru else 'STATION',not(exp>.47)),('ДЕТАЛИ' if ru else 'PARTS',exp>.47)]
    for j,(text,on) in enumerate(items):
        yy=803+j*38
        oval(d,(162,yy-7,176,yy+7),'#262e26','#ad9d75',1.3)
        oval(d,(164,yy-5,174,yy+5),'#f5c878' if on else '#414b3d')
        if on:oval(d,(166,yy-3,170,yy+1),'#fff2ba')
        label(d,(185,yy),text,26,'#f1dfae' if on else '#b2b59b',anchor='lm')
    # Amber pointer engraving from legend to mechanical window.
    line(d,[(358,823),(381,823)],'#dacba0',1.7)
    polygon(d,[(381,818),(389,823),(381,828)],'#dacba0')
    roller(d,412,786,rollerpos)
    # Cast side knob with radially engraved ticks.
    oval(d,(533,805,568,840),'#29352c','#baad85',1.6);oval(d,(538,810,563,835),'#76816b','#303e33')
    th=-1.8+exp*1.55;cx,cy=550.5,822.5
    line(d,[(cx,cy),(cx+10*math.cos(th),cy+10*math.sin(th))],'#eadbb5',2.5)


def frame(t,ru):
    t=max(0.,min(1.,float(t)))
    exp=ease(.24,.51,t)*(1-ease(.69,.91,t))
    # Slight physical settle as the assembled model is put back on the pan.
    pos=ease(.29,.48,t)+ease(.73,.90,t)
    im=background().copy()
    d=ImageDraw.Draw(im);metal_pan(d)
    # A brass display stand is part of the miniature and explains the hovering stage.
    for x0,y0 in [(305,660),(405,653)]:
        polygon(d,[(x0-13,y0),(x0-4,y0-54),(x0+1,y0-54),(x0+12,y0)],'#9a8c65','#4e5346',1.3)
    draw_model(im,t,exp)
    fascia(ImageDraw.Draw(im),exp,pos,bool(ru))
    return im.resize((W,H),Image.Resampling.LANCZOS).convert('RGB')


if __name__=='__main__':
    dest=Path(__file__).resolve().parent
    contact=Image.new('RGB',(240*4,428*2),'#252a23')
    for row,ru in enumerate([True,False]):
        for j,t in enumerate([.07,.38,.60,.99]):
            shot=frame(t,ru)
            if ru and j==2:shot.save(dest/'quantity_check.jpg',quality=92)
            contact.paste(shot.resize((240,427),Image.Resampling.LANCZOS),(240*j,428*row))
    contact.save(dest/'quantity_contact.jpg',quality=93)
