"""Photographs, film inserts, and the desk close-ups for episode 026."""
from functools import lru_cache
from pathlib import Path
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageEnhance
from motion import frame as model_frame

W,H=720,1280
MOTION={'orbit','map','ticket','paid'}
DYNAMIC=MOTION|{'stamp','clock','form','broadcast'}
ASSETS={
 'hook':'art/bin','trashbin':'art/paper','ranger':'art/ranger','estimate':'art/calculator',
 'station':'archive/07_orbit_earth','crew':'archive/02_crew','shower':'archive/shower',
 'control':'archive/03_control','debris':'archive/04_fragment','orbitphoto':'archive/01_orbit',
 'astronaut':'archive/08_spacewalk','archivefile':'punch/deadfile',
 'ceiling':'art/ceiling','keys':'punch/keys','sky':'archive/01_orbit','witness':'art/witnesses',
 'handover':'editorial/handover','bathroom':'editorial/bathroom','pizza':'editorial/pizza',
 'office':'art/council','oversize':'art/scrub','dustpan':'punch/dustpan','sweeper':'punch/sweeper',
 'postie':'punch/postie','mail':'art/oldletter','listeners':'punch/radio_money','radio':'art/handsradio',
 'paddock':'art/scrub','roof':'punch/roof','coins':'art/listeners','song':'editorial/song','bins':'punch/bins',
}
CENTER={'astronaut':.53,'control':.59,'crew':.68,'shower':.49,'ranger':.43,'estimate':.52,'dustpan':.5}
@lru_cache(None)
def F(sz,style='bold'):
    files={'bold':'/usr/share/fonts/truetype/open-sans/OpenSans-ExtraBold.ttf','regular':'/usr/share/fonts/truetype/open-sans/OpenSans-Regular.ttf','mono':'/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf','narrow':'/usr/share/fonts/truetype/open-sans/OpenSans-CondBold.ttf'}
    return ImageFont.truetype(files[style],sz)
@lru_cache(None)
def original(name):
    with Image.open(name+'.jpg') as img:return ImageOps.exif_transpose(img).convert('RGB')
@lru_cache(None)
def plate(key,ru):
    img=original(ASSETS[key])
    if key=='crew':
        w,h=img.size
        canvas=Image.new('RGB',(W,H),'#152020')
        for box,top,high in [((0,.025,.49,.76),0,628),((.52,.13,1,.94),635,645)]:
            crop=img.crop(tuple(round(n*k) for n,k in zip(box,(w,h,w,h))))
            canvas.paste(ImageOps.fit(crop,(W,high),Image.Resampling.LANCZOS,centering=(.50,.41)),(0,top))
        return canvas
    if key in {'station','sky','debris'}:
        return exhibit(key,ru)
    return ImageOps.fit(img,(W,H),Image.Resampling.LANCZOS,centering=(CENTER.get(key,.5),.44))
def text(d,xy,s,size,fill,which='bold',anchor='la'):
    d.text(xy,s,font=F(size,which),fill=fill,anchor=anchor)
@lru_cache(None)
def paper(color):
    rng=np.random.default_rng(26)
    y,x=np.ogrid[:H,:W]
    field=4*np.sin(y/307+x/230)-6*np.sqrt(((x-290)/720)**2+((y-400)/1280)**2)
    a=np.asarray(color)[None,None,:]+(rng.normal(0,2,(H,W))+field)[:,:,None]
    return Image.fromarray(a.clip(0,255).astype('uint8'))
def exhibit(key,ru):
    img=original(ASSETS[key])
    # Float the whole photograph on an archival mount. Both solar wings remain in view.
    if key=='sky':
        back=Image.new('RGB',(W,H),'#000000'); ph=ImageOps.contain(img,(790,790),Image.Resampling.LANCZOS)
        back.paste(ph,((W-ph.width)//2,180));return back
    if key=='station':
        # Full-bleed portrait crop retains all hardware; protect the outer edges of the arrays.
        w,h=img.size
        box=(int(w*.19),int(h*.0),int(w*.82),int(h*.99))
        return ImageOps.fit(img.crop(box),(W,H),Image.Resampling.LANCZOS,centering=(.5,.54))
    page=paper((209,206,181)).copy();d=ImageDraw.Draw(page)
    field=ImageOps.fit(img,(720,687),Image.Resampling.LANCZOS,centering=(.51,.49))
    page.paste(field,(0,168))
    d.rectangle((0,838,W,842),fill='#354e4d')
    text(d,(44,872),'Кислородный бак' if ru else 'Skylab oxygen tank',41,'#1c3534')
    text(d,(46,936),'Найден в Западной Австралии' if ru else 'Recovered in Western Australia',26,'#435651','mono')
    return page
def ease(t):return max(0,min(1,t))**2*(3-2*max(0,min(1,t)))
@lru_cache(None)
def folder(ru):
    im=paper((51,68,65)).copy();d=ImageDraw.Draw(im)
    for i in range(6):
        top=315-18*i
        d.rounded_rectangle((37+5*i,top,692-7*i,1110-7*i),radius=14,fill=['#89755a','#b09b70','#b2a280','#c7aa7a','#ab8b5d','#c2a977'][i],outline='#6e6a52',width=2)
    d.rounded_rectangle((86,194,301,295),15,fill='#d6b383')
    d.text((104,204),'ESPERANCE',font=F(22,'mono'),fill='#3c352a')
    d.rounded_rectangle((74,241,647,1065),10,fill='#e4d8b2',outline='#524e44',width=3)
    text(d,(110,319),'1979',69,'#2d4241','narrow')
    text(d,(115,435),'Штраф за мусор' if ru else 'Littering fine',37,'#263c39')
    d.line((114,511,609,511),fill='#877d63',width=3)
    text(d,(110,552),'$400',100,'#253f40','narrow')
    for y in range(720,1000,53):d.line((114,y,607,y),fill='#b9ad90',width=1)
    return im
@lru_cache(None)
def stamp_art(ru):
    chip=Image.new('RGBA',(494,137));d=ImageDraw.Draw(chip)
    d.rounded_rectangle((9,8,485,128),8,outline='#af432a',width=9)
    d.rounded_rectangle((18,17,476,119),3,outline='#af432a',width=2)
    text(d,(247,61),'СПИСАНО' if ru else 'WRITTEN OFF',64,'#af432a','narrow','mm')
    return chip.rotate(6,Image.Resampling.BICUBIC,expand=True)
def filing(t,ru):
    img=folder(ru).copy();r=ease((t-.31)/.23)
    if r>0:
        badge=stamp_art(ru);rot=badge.resize((int(badge.width*(1+.10*(1-r))),int(badge.height*(1+.1*(1-r)))),Image.Resampling.BICUBIC)
        img.paste(rot,(int((W-rot.width)/2),int(708-32*(1-r))),rot.getchannel('A').point(lambda v:round(v*r)))
    return img
@lru_cache(None)
def calendar_base(ru):
    im=paper((77,70,61)).copy()
    d=ImageDraw.Draw(im)
    for x in range(-H,900,35):d.line((x,0,x+H,H),fill='#504a41',width=1)
    for ofs,col in [(24,'#3b3b31'),(15,'#7c5a39'),(8,'#b78a56'),(0,'#e4d2ab')]:
        d.rounded_rectangle((44+ofs,297+ofs,661+ofs,915+ofs),17,fill=col)
    d.rounded_rectangle((44,297,661,443),16,fill='#943d2f');d.rectangle((44,415,661,448),fill='#943d2f')
    for xx in (110,216,486,592):
        d.ellipse((xx-9,318,xx+9,342),fill='#2e332e');d.rounded_rectangle((xx-4,263,xx+4,330),5,fill='#c0bbae')
    text(d,(352,387),'ЭСПЕРАНС' if ru else 'ESPERANCE',35,'#f6e1be','mono','mm')
    return im
def calendar(t,ru):
    im=calendar_base(ru).copy();d=ImageDraw.Draw(im)
    pr=ease((t-.07)/.68)
    yr=1979+round(30*pr)
    text(d,(349,621),str(yr),152,'#253a37','narrow','mm')
    d.line((107,745,600,745),fill='#a19677',width=2)
    d.line((110,745,110+int(486*pr),745),fill='#993e30',width=7)
    for xx,yr0 in ((110,1979),(596,2009)):
        d.ellipse((xx-5,740,xx+5,750),fill='#784c36');text(d,(xx,783),str(yr0),22,'#5b5b4e','mono','mm')
    return im
@lru_cache(None)
def formbase():
    im=paper((223,211,183)).copy();d=ImageDraw.Draw(im)
    d.rectangle((23,127,696,1052),outline='#334a47',width=2)
    text(d,(60,229),'Litter category',57,'#263b37','narrow')
    d.line((60,323,649,323),fill='#334a47',width=4)
    for i,label in enumerate(('Cigarette butt','Dog shit','Orbital laboratory')):
        y=420+151*i
        d.rounded_rectangle((62,y,123,y+61),6,outline='#566660',width=4)
        text(d,(149,y+2),label,40,'#293f3c','narrow')
        d.line((60,y+98,647,y+98),fill='#9b977e',width=2)
    return im
def form(t):
    im=formbase().copy();d=ImageDraw.Draw(im)
    index=0 if t<.40 else 1 if t<.69 else 2
    if t<.17:return im
    y=422+151*index
    if index<2:
        d.line((73,y+13,111,y+48),fill='#b34f31',width=6);d.line((109,y+13,75,y+50),fill='#b34f31',width=6)
    else:d.line((71,y+31,86,y+49,116,y+8),fill='#28785d',width=8,joint='curve')
    return im
@lru_cache(None)
def broadcast_base(ru):
    img=ImageOps.fit(original('punch/coins'),(W,H),Image.Resampling.LANCZOS)
    return img
def draw(key,t,ru):
    if key in MOTION:return model_frame(key,t,ru)
    if key=='form':return form(t)
    if key=='stamp':return filing(t,ru)
    if key=='clock':return calendar(t,ru)
    if key=='broadcast':
        im=broadcast_base(ru).copy();d=ImageDraw.Draw(im)
        x,y=52,759
        d.rounded_rectangle((x,y,x+187,y+47),9,fill='#243234',outline='#849084',width=1)
        for i in range(16):
            level=9+6*math.sin(t*17)+2*math.cos(t*31)
            col=('#9cae70' if i<10 else '#e9aa52') if i<level else '#46504b'
            d.rounded_rectangle((x+12+10*i,y+12,x+18+10*i,y+34),2,fill=col)
        return im
    return plate(key,ru)

ASSETS.update({key:'newart/'+key for key in ('wind','landlord','romantic','helmet','pizzachat','flowers','skillet','moveout','kitchen_crate','falling_kitchen')})
ASSETS.update({key:'englishart/'+key for key in ('solarbin','spaceparcel','mattress','tipjar','tote','no_tote','spacecrew')})
ASSETS['bathparcel']='newart/kitchen_crate'
DYNAMIC.update({'splitbill','boss','quantity'})
base_draw=draw
def draw(key,t,ru):
    if key=='splitbill':
        from splitbill import frame
        return frame(t)
    if key=='boss':
        from boss import frame
        return frame(t,ru)
    if key=='quantity':
        from quantity import frame
        return frame(t,ru)
    return base_draw(key,t,ru)
