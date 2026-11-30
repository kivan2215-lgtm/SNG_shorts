"""Photographic illustrations, original tournament graphics and genuine archive portraits."""
from functools import lru_cache
from pathlib import Path
import json,math
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageOps,ImageFilter

W,H=720,1280
FOLDER=Path(__file__).resolve().parent
@lru_cache(None)
def font(size,face='bold'):
    families={'bold':'open-sans/OpenSans-Bold','display':'open-sans/OpenSans-CondBold','regular':'open-sans/OpenSans-Regular','mono':'dejavu/DejaVuSansMono','serif':'dejavu/DejaVuSerif-Bold'}
    return ImageFont.truetype('/usr/share/fonts/truetype/'+families[face]+'.ttf',size)
def txt(d,pt,s,sz,col='#f7eace',face='bold',an='la'):
    d.text(pt,s,fill=col,font=font(sz,face),anchor=an)
ASSETS={k:'art/'+k for k in ('cup','server','team','protest','inspection','waiter','after','fridge')}
ASSETS['hall']='art/after'
ASSETS.update({k:'gags/'+k for k in ('phonefridge','wrongtray','spoon','insomnia','tower','camera','monitor','lemons','evidence_fridge','interrogation','expiry')})
ASSETS.update({k:'inserts/'+k for k in ('dictionary','intercept','berry','queen','director','samples','viewer','coach','snack','berries_solo','landing')})
ASSETS.update({'karpov':'archive/01_karpov_at_board','korchnoi':'archive/02_korchnoi_at_board','karpov_final':'archive/04_karpov_portrait'})
DYNAMIC={'knight','signal','rule','score','ledger','map','coldcase','unread','live','game2'}
def sel(ru,a,b):return a if ru else b
def ease(x):x=max(0,min(1,float(x)));return x*x*(3.-2*x)
@lru_cache(None)
def picture(name):
    with Image.open(FOLDER/(name+'.jpg')) as im:return ImageOps.exif_transpose(im).convert('RGB')
@lru_cache(None)
def fitted(k):
    img=picture(ASSETS[k]); fy={'berry':.48,'samples':.31,'queen':.51,'director':.4}.get(k,.47)
    return ImageOps.fit(img,(W,H),Image.Resampling.LANCZOS,centering=(.5,fy))
@lru_cache(None)
def still(k,ru):
    im=fitted(k)
    if k not in ('karpov','karpov_final','korchnoi'):return im
    im=im.copy();d=ImageDraw.Draw(im,'RGBA')
    who='Анатолий Карпов' if k.startswith('karpov') else 'Виктор Корчной'
    if not ru:who='Anatoly Karpov' if k.startswith('karpov') else 'Viktor Korchnoi'
    place={'karpov':('Тилбург','Tilburg',1977),'korchnoi':('Вейк-ан-Зее','Wijk aan Zee',1978),'karpov_final':('Ваддинксвен','Waddinxveen',1979)}[k]
    label=('Фото · '+place[0] if ru else 'Photo · '+place[1])+', '+str(place[2])
    w=round(max(font(36,'display').getlength(who),font(24,'mono').getlength(label)))+48
    d.rounded_rectangle((42,758,42+w,878),radius=6,fill=(14,31,31,224))
    d.rectangle((42,769,48,865),fill='#e6bb70')
    txt(d,(63,776),who,36,'#fff6db','display')
    txt(d,(63,830),label,23,'#dfd5be','mono')
    return im
@lru_cache(None)
def paper(base):
    y,x=np.ogrid[:H,:W];rng=np.random.default_rng(1978)
    pat=rng.normal(0,2.1,(H,W))+3*np.sin(x/81+y/235)-12*((x-300)/950)**2
    return Image.fromarray(np.uint8(np.clip(np.array(base)[None,None,:]+pat[:,:,None],0,255)))
@lru_cache(None)
def map_base(ru):
    im=paper((37,72,73)).copy();d=ImageDraw.Draw(im)
    def xy(lon,lat):return (round(355+(lon-122)*65.5),round(648-(lat-12.4)*72))
    for lo in (116,118,120,122,124,126,128):
        x,y=xy(lo,20.8);d.line((x,0,x,H),fill='#426263',width=1)
    for la in range(4,23,2):
        x,y=xy(116,la);d.line((0,y,W,y),fill='#48696a',width=1)
    for ring in json.loads((FOLDER/'inserts/philippines.json').read_text()):
        pts=[xy(x,y) for x,y in ring]
        if len(pts)>2:d.polygon(pts,fill='#c2bf93',outline='#e4dcb0',width=1)
    txt(d,(57,175),'1978',82,'#fff0ca','display')
    txt(d,(56,286),sel(ru,'Филиппины','Philippines'),44,'#fff0ca','serif')
    return im,xy(120.596,16.403)
def map_scene(t,ru):
    base,(x,y)=map_base(ru);img=base.copy();d=ImageDraw.Draw(img)
    u=ease(t/.35);r=round(12+16*u)
    d.ellipse((x-r,y-r,x+r,y+r),outline='#873b45',width=4);d.ellipse((x-7,y-7,x+7,y+7),fill='#9a4357')
    if u>.22:
        reach=int(91*u);d.line((x+9,y+7,x+reach,y+58),fill='#1f3334',width=4)
        if u>.7:
            d.rounded_rectangle((x+63,y+46,x+212,y+103),4,fill='#172f34')
            txt(d,(x+77,y+53),sel(ru,'Багио','Baguio'),32,'#ffecc3','display')
    return img
@lru_cache(None)
def ledger_base(ru):
    im=paper((53,37,40)).copy();d=ImageDraw.Draw(im)
    for i in range(8):
        o=7-i
        d.rounded_rectangle((46+o*4,223+o*5,660+o*2,1023+o*3),9,fill='#d5ba86' if i%2==0 else '#bba179',outline='#70573d')
    d.rounded_rectangle((52,223,662,1000),7,fill='#f2e1bf',outline='#d4c29e',width=3)
    d.rectangle((91,253,94,954),fill='#be8775')
    for y in range(370,967,69):d.line((76,y,639,y),fill='#c6b99b',width=2)
    txt(d,(113,268),'BAGUIO',36,'#60564a','mono')
    txt(d,(599,275),'1978',23,'#60564a','mono','ra')
    txt(d,(111,437),sel(ru,'Правила матча','Match rules'),48,'#283b37','serif')
    return im
def ledger(t,ru):
    im=ledger_base(ru).copy();d=ImageDraw.Draw(im)
    strings=[sel(ru,'Подача йогурта','Serving yogurt'),sel(ru,'во время игры','during play')]
    pr=ease(min(1,t/.68))*(sum(map(len,strings))+1)
    for i,s in enumerate(strings):
        cap=max(0,min(len(s),round(pr)));pr-=len(s)
        txt(d,(110,624+i*72),s[:cap],37,'#55344c','mono')
    return im
def unread(t,ru):
    im=fitted('phonefridge').copy();d=ImageDraw.Draw(im,'RGBA')
    y=728-round(18*ease(t/.22));end=int(1+19*ease(t/.60))
    d.rounded_rectangle((60,y,650,y+150),26,fill=(26,27,38,232),outline=(250,229,223,178),width=2)
    d.rounded_rectangle((83,y+30,163,y+109),19,fill=(164,91,142,255))
    d.line((96,y+54,124,y+73,150,y+54),fill='#fff1df',width=4)
    d.rectangle((95,y+52,151,y+87),outline='#fff1df',width=4)
    txt(d,(189,y+24),sel(ru,'Холодильник','Refrigerator'),32,'#fff3de')
    txt(d,(189,y+77),sel(ru,'Непрочитанные','Unread messages'),23,'#d7c5ca','regular')
    d.ellipse((545,y+45,615,y+115),fill='#c4544b')
    txt(d,(580,y+79),str(end),33,'white','bold','mm')
    return im
def live(t,ru):
    # The imagined TV feed goes full screen on the final camera cut.
    base=fitted('monitor' if t<.32 else 'cup').copy();d=ImageDraw.Draw(base,'RGBA')
    for y in range(0,H,5):d.line((0,y,W,y),fill=(0,9,12,30),width=1)
    d.rounded_rectangle((52,202,258,256),4,fill=(76,22,35,224))
    d.ellipse((68,220,86,238),fill='#ee665a')
    txt(d,(98,214),sel(ru,'В ЭФИРЕ','ON AIR'),26,'#fff2dc','mono')
    for x,y,dx,dy in [(67,360,50,50),(653,360,-50,50),(67,877,50,-50),(653,877,-50,-50)]:
        d.line((x+dx,y,x,y,x,y+dy),fill='#fff1dd',width=2)
    return base
def draw(key,t,ru):
    if key=='knight':
        from knight_scene import frame
        return frame(t,ru)
    if key in ('signal','rule','score'):
        from motion import frame
        return frame(key,t,ru)
    if key=='game2':
        from gameboard import frame
        return frame(t,ru)
    if key=='coldcase':
        from gameboard import result
        return result(t,ru)
    if key=='map':return map_scene(t,ru)
    if key=='ledger':return ledger(t,ru)
    if key=='unread':return unread(t,ru)
    if key=='live':return live(t,ru)
    return still(key,ru)
