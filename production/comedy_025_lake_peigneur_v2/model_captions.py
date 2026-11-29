"""Bilingual annotations pinned to the two scale models."""
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont, ImageOps
from pathlib import Path

@lru_cache(None)
def font(size,bold=True):
    name='DejaVuSans-Bold' if bold else 'DejaVuSans'
    return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/'+name+'.ttf',size)

def tag(d,at,text,endpoint,accent):
    x,y=at
    w=d.textlength(text,font=font(24))/2+14
    x2,y2=endpoint
    start_y=y+18 if y2>y else y-18
    d.line(((x,start_y),(x,(start_y+y2)//2),(x2,y2)),fill='#143132',width=5)
    d.line(((x,start_y),(x,(start_y+y2)//2),(x2,y2)),fill=accent,width=2)
    d.ellipse((x2-4,y2-4,x2+4,y2+4),fill=accent,outline='#203636')
    d.rounded_rectangle((x-w,y-21,x+w,y+21),7,fill='#1c3031',outline=accent,width=2)
    d.text((x,y),text,fill='#fff3d7',font=font(24),anchor='mm')

@lru_cache(None)
def strip(key):
    sheet_name,idx=('B',1) if key=='cutaway' else ('C',3)
    with Image.open(Path(__file__).with_name(sheet_name+'.png')) as sheet:
        w,h=sheet.size;x,y=idx%3,idx//3
        tile=sheet.crop((x*w//3+5,y*h//2+5,(x+1)*w//3-5,(y+1)*h//2-5)).convert('RGB')
    return ImageOps.fit(tile,(720,350),method=Image.Resampling.LANCZOS,centering=(.5,.35))

def annotate(img,key,t,ru):
    img.paste(strip(key),(0,0))

    d=ImageDraw.Draw(img)
    d.line((0,350,720,350),fill='#b9a077',width=4)
    if key=='cutaway':
        tag(d,(493,468),'Озеро' if ru else 'Lake',(425,597),'#94dfd6')
        tag(d,(184,886),'Соляная шахта' if ru else 'Salt mine',(221,783),'#f2d19c')
    else:
        tag(d,(142,457),'Озеро' if ru else 'Lake',(146,592),'#89e2d1')
        tag(d,(567,492),'Залив' if ru else 'Bay',(572,650),'#a1d2eb')
        if t<.40 or t>.50:
            phase=('Обычное течение' if ru else 'Normal flow') if t<.40 else ('Течение развернулось' if ru else 'Flow reversed')
            width=d.textlength(phase,font=font(25))/2+19
            d.rounded_rectangle((360-width,879,360+width,928),8,fill='#243738',outline='#f2d19c',width=2)
            d.text((360,904),phase,fill='#fff0d4',font=font(25),anchor='mm')
