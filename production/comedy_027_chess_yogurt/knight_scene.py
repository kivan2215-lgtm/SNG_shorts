"""B1–C3. All coordinates come from the orthographic Blender scene."""
import json
import math
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
import numpy as np

ROOT=Path(__file__).resolve().parent/'knight'
def smooth(x):
    u=max(0.,min(1.,x))
    return u*u*(3.-2.*u)
def lerp(a,b,t):
    return tuple(x+(y-x)*t for x,y in zip(a,b))
def pt(a):
    return tuple(round(x) for x in a)
@lru_cache(None)
def source():
    data=json.loads((ROOT/'coordinates.json').read_text())
    base=Image.open(ROOT/'board.png').convert('RGB')
    # The playing area gradually leaves focus behind c3, as in a macro tabletop lens.
    y,x=np.mgrid[:1280,:720]
    focus=np.clip((355-y)/350,0,1)**1.35 + .30*np.clip((y-980)/300,0,1)
    base=Image.composite(base.filter(ImageFilter.GaussianBlur(5)),base,Image.fromarray(np.uint8(255*focus)))
    base=ImageEnhance.Contrast(base).enhance(1.10)
    edge=.90+.10*np.exp(-((x-345)/356)**2-((y-565)/560)**2)
    base=Image.fromarray(np.uint8(np.asarray(base)*edge[:,:,None]))
    layer=Image.open(ROOT/'figure.png').convert('RGBA')
    box=layer.getchannel('A').getbbox()
    return data,base,layer.crop(box),box

@lru_cache(maxsize=24)
def shadow(level):
    _,_,piece,_=source()
    u=level/20.
    rgba=Image.new('RGBA',(430,208),(0,0,0,0))
    shade=piece.getchannel('A').resize((round(piece.width*.89),round(piece.height*.19)),Image.Resampling.LANCZOS)
    silhouette=Image.new('L',rgba.size,0)
    silhouette.paste(shade,(98+round(33*u),66-round(22*u)))
    silhouette=silhouette.filter(ImageFilter.GaussianBlur(9+u*14)).point(lambda x:round(x*(.44-.18*u)))
    rgba.paste((39,23,16,255),(0,0,*rgba.size),silhouette)
    contact=Image.new('L',rgba.size,0)
    d=ImageDraw.Draw(contact)
    d.ellipse((70,118,277,154),fill=round((1-u)**2*123))
    contact=contact.filter(ImageFilter.GaussianBlur(5+u*8))
    rgba.paste((31,22,13,255),(0,0,*rgba.size),contact)
    return rgba

def frame(t,ru=True):
    data,base,piece,box=source()
    a,m,b=data['a'],data['bend'],data['b']
    t=min(1.,max(0.,t))
    route=smooth((t-.035)/.54)
    move=smooth((t-.14)/.70)
    lift=.70*math.sin(math.pi*move)
    foot=lerp(a,b,move)
    elevation=int((data['up'][1]-a[1])*lift)
    canvas=base.copy()
    # Brass paths and landing-square line are projected into board coordinates.
    wire=Image.new('RGBA',base.size,(0,0,0,0))
    d=ImageDraw.Draw(wire)
    dx=(data['a2'][0]-a[0],data['a2'][1]-a[1])
    dy=(data['y2'][0]-a[0],data['y2'][1]-a[1])
    corners=[(b[0]+cx*.45*dx[0]+cy*.45*dy[0],b[1]+cx*.45*dx[1]+cy*.45*dy[1]) for cx,cy in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    strength=smooth(t*3.5)
    if strength:
        d.polygon(corners,fill=(255,184,76,round(26*strength)))
        for i,corner in enumerate(corners):
            d.line([lerp(corner,corners[(i-1)%4],.15),corner,lerp(corner,corners[(i+1)%4],.15)],fill=(255,216,139,round(136*strength)),width=3)
    if route>0:
        if route<2/3:
            line=[pt(a),pt(lerp(a,m,1.5*route))]
        else:
            line=[pt(a),pt(m),pt(lerp(m,b,3*(route-2/3)))]
        d.line(line,fill=(99,59,21,215),width=10,joint='curve')
        d.line(line,fill=(227,167,72,255),width=7,joint='curve')
        d.line(line,fill=(255,230,154,255),width=3,joint='curve')
        head=line[-1]
        d.ellipse((head[0]-5,head[1]-4,head[0]+5,head[1]+4),fill=(255,232,170,255))
    canvas.paste(wire,(0,0),wire)
    shade=shadow(round(lift/.70*20))
    canvas.paste(shade,(round(foot[0]-174),round(foot[1]-136)),shade)
    dest=(box[0]+round(foot[0]-a[0]),box[1]+round(foot[1]-a[1])+elevation)
    canvas.paste(piece,dest,piece)
    return canvas
