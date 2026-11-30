"""Hand-built pixel-art arcade gag for the Skylab recycling sequence."""
from functools import lru_cache
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFont


W, H = 360, 640
DARK = '#11182c'
AMBER = '#ffca72'


def _p(x, y):
    return round(x), round(y)


def _panel(d, a, b, w, gold=False):
    """A foreshortened row of solar cells, with a rail and visible stringers."""
    a = np.array(a, dtype=float)
    b = np.array(b, dtype=float)
    v = b - a
    v /= np.linalg.norm(v)
    normal = np.array([-v[1], v[0]]) * w
    pos = lambda f, k: _p(*(a + (b - a) * f + normal * k))
    d.polygon([pos(0,-1),pos(0,1),pos(1,1),pos(1,-1)],
              fill='#394161' if gold else '#244960', outline='#091d32', width=2)
    for j in range(9):
        f, g = (j + .12) / 9, (j + .9) / 9
        for row in (0, 1):
            k = (-.76 if row == 0 else .10)
            d.polygon([pos(f,k),pos(f,k+.62),pos(g,k+.62),pos(g,k)],
                      fill=(('#53718b','#415c77') if gold else ('#5289a1','#356379'))[(j+row)%2])
    d.line([pos(0,-1),pos(1,-1)],fill='#ffd88f' if gold else '#a4d8cc',width=2)
    d.line([pos(0,1),pos(1,1)],fill='#c19871' if gold else '#588a9b')
    d.line([pos(0,0),pos(1,0)],fill='#e5c991' if gold else '#9bcbd1')


@lru_cache(None)
def _station():
    # Telescope's four panels and the workshop's surviving single solar wing.
    im=Image.new('RGBA',(286,186))
    d=ImageDraw.Draw(im)
    _panel(d,(98,76),(80,10),11,True)
    d.line([(91,87),(97,75),(86,74)],fill='#bed9bd',width=3)
    hub=(199,96)
    # Rear pair sits behind the truss and telescope barrel.
    for root,tip,w in [((194,90),(159,39),5.3),((206,92),(257,58),5.3)]:
        d.line([hub,root],fill='#e8c79b',width=4)
        _panel(d,root,tip,w)
    # Perspective-lit cylindrical workshop. Cross-sections are elliptical,
    # with a shaded far side and warm gold micrometeoroid shielding.
    u=np.array([.925,.38])
    side=np.array([-.38,.925])
    start=np.array([61.,69.])
    def corner(axis, radial, angle):
        return _p(*(start+u*(axis+radial*.45*math.cos(angle))+side*(radial*math.sin(angle))))
    def band(lo,hi,ra,rb,colors):
        segs=len(colors)
        for j,fill in enumerate(colors):
            a=-math.pi/2+j*math.pi/segs;b=a+math.pi/segs
            d.polygon([corner(lo,ra,a),corner(hi,rb,a),corner(hi,rb,b),corner(lo,ra,b)],fill=fill)
    foil=['#ffe1a1','#e9bc74','#be8957','#967253','#624e49','#373b43']
    ivory=['#f2f0c7','#e0ddc5','#bbc5b3','#929f95','#697c7b','#435765']
    alloy=['#c4d5c3','#b8c1b2','#8daaa1','#69827c','#45646c','#344456']
    band(-12,0,13,22,alloy);band(0,67,22,22,foil);band(67,78,22,15,ivory)
    for lo,hi in [(2,5),(8,10),(29,31),(50,54),(62,66)]:
        band(lo,hi,22.5,22.5,ivory if lo in (2,62) else alloy)
    band(78,95,15,13,alloy);band(95,112,13,14,ivory);band(112,122,14,7,alloy)
    for axis in range(12,62,6):
        d.line([corner(axis,22,-.88),corner(axis+2,22,-.69),corner(axis+2,22,-.45)],fill='#ffe2a1')
    for axis in (81,88,96,104,114):
        d.line([corner(axis,14,-1.4),corner(axis,14,1.4)],fill='#586e71',width=1)
    # Axial telescope attached above the workshop with a light triangulated rack.
    for p,q in [((139,100),(168,73)),((145,109),(183,89)),((159,111),(181,91)),((157,81),(177,96))]:
        d.line([p,q],fill='#182e42',width=4);d.line([p,q],fill='#bed8bc',width=1)
    d.polygon([(160,72),(172,63),(201,77),(203,98),(188,107),(160,92)],fill='#728a8e',outline=DARK,width=2)
    d.polygon([(160,72),(172,63),(201,77),(187,85)],fill='#d1d6b6')
    d.polygon([(187,85),(201,77),(203,98),(189,106)],fill='#506b7b')
    d.ellipse((186,83,210,106),fill='#adc6b6',outline='#2e4654',width=2)
    d.ellipse((190,86,206,102),fill='#475971',outline='#f6dab3')
    d.ellipse((194,90,202,98),fill='#172d46',outline='#78a7a9')
    for root,tip,w in [((192,102),(154,148),5.4),((205,102),(245,149),5.4)]:
        d.line([hub,root],fill='#e1c8a4',width=4)
        _panel(d,root,tip,w)
    d.line([(195,98),(178,117)],fill='#cdcfba',width=2)
    return im


def _font(size):
    return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf',size)


@lru_cache(None)
def _back(ru):
    yy,xx=np.mgrid[0:H,0:W]
    radial=np.exp(-(((xx-166)/170)**2+((yy-300)/245)**2))
    horizon=np.exp(-((yy-349)/90)**2)
    rgb=np.stack((8+8*radial+29*horizon,15+15*radial+10*horizon,31+23*radial+18*horizon),2)
    im=Image.fromarray(np.uint8(rgb),'RGB');d=ImageDraw.Draw(im)
    # Crisp static phosphor dots and a faraway band of Australian mesas.
    rng=np.random.default_rng(793)
    for i in range(95):
        x=int(rng.integers(19,W-19));y=int(rng.integers(73,385))
        d.point((x,y),fill=('#7c849a','#eee2c3','#4d697e')[i%3])
        if i%19==0:
            d.line((x-2,y,x+2,y),fill='#a2a9a4');d.point((x,y-2),fill='#e1d9be')
    d.ellipse((261,113,304,156),fill='#ad7b69');d.ellipse((269,111,307,150),fill='#333347')
    d.polygon([(9,395),(42,360),(57,359),(75,367),(100,347),(111,346),(120,354),(140,355),(164,378),
               (188,382),(214,371),(239,369),(258,342),(283,341),(294,357),(325,359),(354,383),(354,470),(8,470)],
              fill='#494455')
    d.polygon([(9,421),(42,397),(71,392),(99,381),(119,382),(143,399),(172,405),(198,400),(231,401),
               (262,378),(290,375),(316,378),(352,367),(352,473),(8,473)],fill='#2e3549')
    d.polygon([(9,437),(56,413),(107,426),(146,410),(196,419),(229,410),(263,405),(290,419),(353,407),
               (353,639),(9,639)],fill='#18283a')
    for ex in range(-440,820,100):
        d.line([(184,412),(ex,624)],fill='#2a3f4b')
    for y in (425,435,451,477,518,578):
        d.line((11,y,349,y),fill='#293b49')
    # Simple cabinet inset and an in-game boss gauge above the action.
    d.rounded_rectangle((7,5,352,629),19,outline='#34535d',width=3)
    d.rounded_rectangle((11,9,348,625),16,outline='#766653',width=1)
    d.rounded_rectangle((23,31,338,87),8,fill='#142539',outline='#5b777b',width=2)
    d.text((36,37),'СКАЙЛЭБ' if ru else 'SKYLAB',font=_font(17),fill='#fce0a5')
    d.text((325,40),'БОСС' if ru else 'BOSS',font=_font(11),fill='#ea907c',anchor='ra')
    d.rectangle((36,66,321,75),outline='#567077')
    for j in range(26):
        x=39+int(j*10.8)
        d.rectangle((x,69,x+7,72),fill='#f38b78' if j<18 else '#f3b473')
    return im


def _bin(d, x, y, squash, lid):
    """Perspective wheelie bin; the near front lip occludes the open top."""
    s=int(round(squash))
    for wx in (x-13,x+16):
        d.ellipse((wx-3,y+43,wx+4,y+50),fill='#0c1b27',outline='#486c69')
    d.polygon([(x-23,y+s),(x+13,y+4+s),(x+10,y+45),(x-15,y+41)],fill='#2f766a',outline='#122e37',width=2)
    d.polygon([(x+13,y+4+s),(x+26,y-2+s),(x+20,y+39),(x+10,y+45)],fill='#205551',outline='#142f39')
    for off in (-13,-7,-1,5):
        d.line([(x+off,y+11+s),(x+off+2,y+36)],fill='#69a38a')
    cyl=[(x-24,y-5+s),(x-10,y-12+s),(x+26,y-7+s),(x+13,y+1+s)]
    d.polygon(cyl,fill='#081e28',outline='#a0cdb1',width=2)
    rise=int(20+lid*5)
    d.polygon([(x-24,y-5+s),(x-10,y-12+s),(x-19,y-12-rise+s),(x-33,y-5-rise+s)],
              fill='#43887b',outline='#9fc6a6',width=2)


def _smooth(v):
    v=max(0.,min(1.,v));return v*v*(3-2*v)


def frame(t,ru=False):
    """Normalized shot time, returning a full-size RGB frame for the shared editor."""
    t=max(0.,min(1.,float(t)))
    im=_back(bool(ru)).copy()
    d=ImageDraw.Draw(im)
    # A single readable approach, brief contact, then a spring recoil.
    arrival=.52
    contact=_smooth(t/arrival)
    rebound=_smooth((t-.57)/.34)
    follow=.5-.5*math.cos(2*math.pi*max(0.,min(1.,(t-.57)/.43)))
    bx,by=267,393
    y=int(139+128*contact-81*rebound-10*follow)
    tilt=round(-9+6*contact-9*follow)
    sprite=_station().rotate(tilt,resample=Image.Resampling.NEAREST,center=(143,93))
    px=int(5+10*contact-4*rebound)
    # Pin collision to the rightmost telescope blade. Transparent bounds track its yaw.
    arr=np.asarray(sprite.getchannel('A'));sector=arr[:,201:];ls=np.where(sector>0)
    if ls[0].size:
        tip_y=int(ls[0].max())
        tip_x=int(np.median(np.where(sector[tip_y]>0)[0]))+201
        px=round(px+(bx-19-tip_x-px)*contact)
        y=round(135+(by-6-tip_y-135)*contact-81*rebound-10*follow)
    intensity=_smooth((t-.43)/.09)*(1-_smooth((t-.58)/.14))
    if t>=.50:
        d.rectangle((207,36,329,58),fill='#142539')
        d.text((325,40),'НЕ ВЛЕЗ' if ru else 'NO FIT',font=_font(11),fill='#f3a183',anchor='ra')
    d.ellipse((bx-46,by+44,bx+33,by+55),fill='#101f2d')
    _bin(d,bx,by,4.0*intensity,.6*intensity)
    im.paste(sprite,(px,y),sprite)
    if intensity>.05:
        xx=bx-19;yy=by-6
        for j,(vx,vy) in enumerate([(-15,-5),(-9,-14),(4,-17),(13,-10),(16,2)]):
            d.line([(xx+vx*.4,yy+vy*.4),(xx+vx*(.7+.5*intensity),yy+vy*(.7+.5*intensity))],
                   fill=AMBER if j%2 else '#fff2bf',width=2)
        if intensity>.58:d.ellipse((xx-3,yy-3,xx+3,yy+3),fill='#fff0a8')
    # Thin low-contrast scanlines and a mild CRT vignette keep the still readable.
    out=np.asarray(im,dtype=np.uint8).copy()
    out[1::3]=(out[1::3].astype(np.float32)*.93).astype(np.uint8)
    return Image.fromarray(out).resize((720,1280),Image.Resampling.NEAREST)
