from pathlib import Path
from functools import lru_cache
import math
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageOps,ImageFilter

ROOT=Path(__file__).resolve().parent
W,H=720,1280
ASSETS={}
for folder,names in {
    'art':'hook market bag scanner portraits subject console award',
    'gags':'interview couples therapist medium detectives review plate checkout emotion math',
    'inserts':'album cv skeptic forkmeal crisis expiry obit',
}.items():
    ASSETS.update({name:folder+'/'+name for name in names.split()})
DYNAMIC={'scan','voxels','correction','prize','signal','null','signal_tease','t1','noise','obit','expiry','firstspot'}
FONTS={'serif':'/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf','body':'/usr/share/fonts/truetype/open-sans/OpenSans-Regular.ttf','bold':'/usr/share/fonts/truetype/open-sans/OpenSans-Bold.ttf','mono':'/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'}
@lru_cache(None)
def font(size,style):return ImageFont.truetype(FONTS[style],size)
def text(d,x,y,s,size,fill,style='body'):
    d.text((x,y),s,font=font(size,style),fill=fill,anchor='lt')
@lru_cache(None)
def stock(which):
    shades={'paper':(223,218,193),'teal':(13,39,45)}
    y,x=np.ogrid[:H,:W]
    noise=np.random.default_rng(450).normal(0,2,(H,W))+1.3*np.sin(y/15)-6*(x/W-.4)**2-4*(y/H-.4)**2
    return Image.fromarray(np.clip(np.array(shades[which])[None,None,:]+noise[...,None],0,255).astype('uint8'))
@lru_cache(None)
def photo(path):
    with Image.open(ROOT/path) as img: return ImageOps.exif_transpose(img).convert('RGB')
def label(im,words):
    d=ImageDraw.Draw(im);f=font(30,'bold');bb=d.textbbox((0,0),words,font=f)
    d.rounded_rectangle((42,787,78+bb[2],849),radius=4,fill='#112d32')
    text(d,60,802,words,30,'#f3ebd2','bold')
@lru_cache(None)
def still(key,ru):
    if key=='fish_archive':
        im=stock('paper').copy();d=ImageDraw.Draw(im)
        y=184
        text(d,47,y,'Атлантический' if ru else 'Atlantic',63,'#1b3937','serif')
        text(d,47,y+81,'лосось' if ru else 'salmon',86,'#1b3937','serif')
        d.line((50,413,670,413),fill='#668279',width=2)
        text(d,52,433,'Salmo salar',33,'#4d6258','mono')
        fish=photo('archive/01_species_plate.jpg')
        fish=ImageOps.contain(fish,(668,330),Image.Resampling.LANCZOS)
        area=np.asarray(fish).astype('float32')/255
        region=im.crop((24,554,24+fish.width,554+fish.height))
        im.paste(Image.fromarray((np.asarray(region)*area).astype('uint8')),(24,554))
        d=ImageDraw.Draw(im)
        d.line((50,839,670,839),fill='#668279',width=2)
        text(d,52,863,'Иллюстрация USFWS' if ru else 'Species plate · USFWS',21,'#354f49','mono')
        return im
    if key=='receipt':
        im=ImageOps.fit(photo('art/bag.jpg'),(W,H))
        receipt=stock('paper').crop((0,0,475,273));d=ImageDraw.Draw(receipt)
        text(d,27,25,'Кандидат' if ru else 'Job applicant',35,'#264344','bold')
        text(d,27,86,'Salmo salar',30,'#264344','mono')
        rng=np.random.default_rng(12);x=30
        while x<440:
            w=int(rng.integers(2,8));d.rectangle((x,154,x+w,232),fill='#172c31');x+=w+int(rng.integers(2,7))
        receipt=receipt.convert('RGBA').rotate(-6,Image.Resampling.BICUBIC,expand=True)
        im.paste(receipt,(174,570),receipt);return im
    if key in ('paper','casepaper'):
        im=stock('paper').copy();d=ImageDraw.Draw(im);ink='#1c3338';orange='#b14626'
        text(d,54,172,'2009',99,ink,'serif');d.line((51,303,669,303),fill=ink,width=3)
        text(d,53,332,'Постер исследования' if ru else 'Research poster',32,orange,'bold')
        text(d,53,424,'Мёртвый лосось' if ru else 'A dead salmon',55,ink,'serif')
        text(d,53,503,'в томографе' if ru else 'in the scanner',55,ink,'serif')
        text(d,54,625,'Bennett · Baird · Miller · Wolford',25,ink,'mono')
        d.line((54,692,658,692),fill='#8e998c',width=2)
        for i,s in enumerate((['Задача: определить эмоцию','людей на фотографии.'] if ru else ['Task: identify the emotion','of people in a photograph.'])):
            text(d,54,736+43*i,s,32,ink)
        return im
    if key=='rig_archive':
        im=stock('teal').copy();d=ImageDraw.Draw(im)
        text(d,45,198,'Томограф' if ru else 'Research MRI',54,'#f3e9cc','serif')
        a=ImageOps.contain(photo('archive/05_mri_nih_researchers.jpg'),(650,525),Image.Resampling.LANCZOS);im.paste(a,((W-a.width)//2,350))
        text(d,44,882,'NIH · Ohio · 2009',22,'#dbd9bb','mono')
        return im
    im=ImageOps.fit(photo(ASSETS[key]+'.jpg'),(W,H),method=Image.Resampling.LANCZOS)
    if key=='market':label(im,'Весна 2005 года' if ru else 'Spring 2005')
    return im

def noise(t,ru):
    im=stock('teal').copy();d=ImageDraw.Draw(im);paper='#e7e1c6';mint='#7ead9e';amber='#f1a956'
    text(d,43,229,'Как шум' if ru else 'How noise',68,paper,'serif')
    text(d,43,307,'проходит порог' if ru else 'clears a threshold',49,paper,'serif')
    x0,y0=56,790;h=290
    samples=np.random.default_rng(66).beta(2.8,4.3,38)*.97;samples[30]=.94
    count=min(len(samples),int(6+t*len(samples)*1.42))
    for i in range(5):
        y=y0-i*h/4;d.line((x0,y,662,y),fill='#34505a',width=1)
    for i,val in enumerate(samples[:count]):
        x=x0+16*i;d.rounded_rectangle((x,y0-val*h,x+10,y0),radius=3,fill=amber if i==30 else mint)
    threshold=y0-.79*h
    for x in range(51,662,14):d.line((x,threshold,x+8,threshold),fill=paper,width=2)
    text(d,51,threshold-43,'Порог' if ru else 'Threshold',24,paper,'mono')
    text(d,52,830,'Случайные колебания' if ru else 'Random fluctuations',24,paper,'mono')
    return im
def calendar(key,t,ru):
    im=still(key,ru).copy()
    if key=='expiry':
        if ru and t<.26:return im
        a=('Испытательный срок' if ru else 'Probation')
        b=('3 дня' if ru else '3 days')
        panel=stock('paper').crop((0,0,305,136))
        pen=ImageDraw.Draw(panel);text(pen,20,14,a,22,'#28514d','bold');text(pen,20,48,b,58,'#143d3b','serif')
        im.paste(panel,(48,728))
    else:
        if t<.22:return im
        weekday=(('Четверг','Thursday') if t<.61 else ('Пятница','Friday'))[not ru]
        panel=stock('paper').crop((0,0,248,105))
        pen=ImageDraw.Draw(panel);pen.rectangle((0,0,248,15),fill='#914d3e')
        text(pen,21,36,weekday,39,'#1e3940','serif')
        im.paste(panel,(50,752))
    return im
def draw(key,t,ru):
    if key=='firstspot':
        from motion import frame
        im=frame('scan',t,ru).copy()
        overlay=ImageDraw.Draw(im)
        overlay.rounded_rectangle((45,175,362,294),radius=9,fill='#10373a',outline='#809b91',width=2)
        text(overlay,62,191,'До поправки' if ru else 'Before correction',25,'#e9e3cf','bold')
        for i in range(14):
            for j in range(2):
                lit=i in (8,9) and j==1 and t>.20
                overlay.rectangle((65+i*19,240+j*17,80+i*19,252+j*17),fill='#efaa51' if lit else '#477575')
        return im
    if key in ('obit','expiry'):return calendar(key,t,ru)
    if key in ('t1','signal_tease'):
        from archive.anatomy import frame
        return frame(t,ru,key)
    if key=='noise':return noise(t,ru)
    if key in DYNAMIC:
        from motion import frame
        return frame(key,t,ru)
    return still(key,ru)
