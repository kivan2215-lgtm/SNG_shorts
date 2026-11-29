"""Episode 025 pickup shots. Individual keys expose each spoken reveal."""
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parent
SIZE = (720, 1280)
new_keys = {
    'claim_blank', 'claim_first', 'claim_second', 'claim_jammed',
    'invoice_drill', 'invoice_planet', 'invoice',
    'cross_ready', 'cross_warning', 'phone',
}
INK = '#302f2a'
BLUE = '#273d52'
TEAL = '#173b3e'
CREAM = '#ffefd4'
GOLD = '#e5bc7f'
RED = '#9f4639'


@lru_cache(None)
def font(size,kind='bold'):
    faces = {
        'bold':'/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',
        'type':'/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf',
        'plain':'/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf',
    }
    return ImageFont.truetype(faces[kind],size)


@lru_cache(None)
def plate(sheet, i):
    with Image.open(ROOT/(sheet+'.png')) as s:
        w,h=s.size
        x,y=i%3,i//3
        tile=s.crop((w*x//3+3,h*y//2+3,w*(x+1)//3-3,h*(y+1)//2-3)).convert('RGB')
    return ImageOps.fit(tile,SIZE,method=Image.Resampling.LANCZOS)


def clamp(x):
    return min(1.,max(0.,x))


def ease(x):
    u=clamp(x)
    return u*u*(3-2*u)


def label(d,pos,words,size,fill=INK,kind='bold',anchor='lm'):
    d.text(pos,words,font=font(size,kind),fill=fill,anchor=anchor)


def type_count(text,t):
    # First keystroke begins on the word-aligned cut, spend the last third on reading.
    return min(len(text),1+int(clamp(t/.66)*(len(text)-1))) if text else 0


def bezier(p0,p1,p2,p3,n=24):
    out=[]
    for j in range(n+1):
        t=j/n
        out.append(tuple((1-t)**3*p0[i]+3*(1-t)**2*t*p1[i]+3*(1-t)*t*t*p2[i]+t**3*p3[i] for i in range(2)))
    return out


def ribbon(im,t):
    # Ink ribbon from the machine at lower left. The slack twists once around itself.
    points=[(18,856)]
    for p1,p2,p3 in [((66,842),(128,930),(187,916)),((266,896),(195,817),(164,854)),
                     ((119,908),(205,961),(273,908)),((289,895),(330,908),(327,921))]:
        points+=bezier(points[-1],p1,p2,p3)[1:]
    shown=max(2,round((len(points)-1)*ease(t/.76))+1)
    vis=points[:shown]
    d=ImageDraw.Draw(im)
    d.line([(x+2,y+5) for x,y in vis],fill='#80705a',width=15,joint='curve')
    d.line(vis,fill='#2f2524',width=15,joint='curve')
    d.line([(x,y+3) for x,y in vis],fill='#953a3a',width=6,joint='curve')
    return im


def claim(key,t,ru):
    im=plate('G',0).copy()
    d=ImageDraw.Draw(im)
    # Directly print in the two boxes the clerk actually holds in the scene.
    # Neither the original illustrated form nor this overlay contains a third field.
    label(d,(218,714),'Что пропало?' if ru else 'What went missing?',25,BLUE,'plain')
    label(d,(218,919),'Где?' if ru else 'Where?',25,BLUE,'plain')
    first,second=('Озеро','Там, где было озеро') if ru else ('The lake','Where the lake was')
    if key!='claim_blank':
        n=type_count(first,t) if key=='claim_first' else len(first)
        label(d,(220,776),first[:n],38,INK,'type')
    if key in ('claim_second','claim_jammed'):
        n=type_count(second,t) if key=='claim_second' else len(second)
        label(d,(220,964),second[:n],32,INK,'type')
    if key=='claim_jammed':
        ribbon(im,t)
    return im


@lru_cache(None)
def invoice_base(ru):
    im=plate('G',4).copy();d=ImageDraw.Draw(im)
    # A continuous-feed bill, set on the calculator desk. Two line items, no invented price.
    d.polygon(((48,586),(645,601),(661,934),(38,921)),fill='#544536')
    d.polygon(((42,578),(641,592),(654,927),(31,912)),fill='#ecdbb5',outline='#a28b69')
    for y in range(611,907,25):
        d.ellipse((47,y,54,y+7),fill='#a69272')
        d.ellipse((628,y+10,635,y+17),fill='#a69272')
    d.line((68,593,58,901),fill='#baaa87',width=1)
    d.line((609,605,619,913),fill='#baaa87',width=1)
    for y in (662,742,821):
        d.line((77,y,602,y+3),fill='#b2a07f',width=2)
    label(d,(85,632),'СЧЁТ' if ru else 'INVOICE',28,BLUE,'type')
    return im


@lru_cache(None)
def tariff_stamp(ru):
    stamp=Image.new('RGBA',(408,67));d=ImageDraw.Draw(stamp)
    d.rounded_rectangle((3,3,404,63),6,outline=RED,width=4)
    d.rounded_rectangle((8,8,399,58),4,outline=RED,width=1)
    label(d,(204,33),'ОТДЕЛЬНЫЙ ТАРИФ' if ru else 'SEPARATE RATE',29,RED,'type','mm')
    return stamp.rotate(3.4,Image.Resampling.BICUBIC,expand=True)


def invoice(key,t,ru):
    im=invoice_base(ru).copy();d=ImageDraw.Draw(im)
    first='Скважина' if ru else 'Drilling a well'
    second='Редактирование планеты' if ru else 'Editing the planet'
    n=type_count(first,t) if key=='invoice_drill' else len(first)
    label(d,(87,706),first[:n],32,INK,'type')
    if key in ('invoice_planet','invoice'):
        n=type_count(second,t) if key=='invoice_planet' else len(second)
        label(d,(87,785),second[:n],30,INK,'type')
    if key=='invoice':
        stamp=tariff_stamp(ru)
        u=ease(t/.22)
        # A single downward stamp, not a full-frame jolt.
        at=(177,round(833-16*(1-u)))
        ink=stamp.getchannel('A').point(lambda alpha:round(alpha*max(.18,u)))
        im.paste(stamp,at,ink)
    return im


def marker(d,origin,point,text,highlight=False):
    x,y=origin
    face=font(29 if highlight else 25,'type')
    w=round(d.textlength(text,font=face))+34
    color='#f3be77' if highlight else '#d8d0ab'
    d.line((x+w,y,x+w+19,y,point[0],point[1]),fill='#283532',width=6)
    d.line((x+w,y,x+w+19,y,point[0],point[1]),fill=color,width=3)
    d.ellipse((point[0]-5,point[1]-5,point[0]+5,point[1]+5),fill=color,outline='#2b423e')
    d.rounded_rectangle((x,y-23,x+w,y+23),6,fill='#713b32' if highlight else TEAL,outline=color,width=2)
    d.text((x+17,y),text,font=face,fill=CREAM,anchor='lm')


def cross(key,t,ru):
    im=plate('B',0).copy();d=ImageDraw.Draw(im)
    marker(d,(55,328),(470,386),'ОЗЕРО' if ru else 'LAKE')
    marker(d,(52,857),(441,899),'СОЛЯНАЯ ШАХТА' if ru else 'SALT MINE')
    if key=='cross_warning':
        # The third tag points to the hairline of water entering the mine.
        popup=Image.new('RGBA',SIZE);pd=ImageDraw.Draw(popup)
        marker(pd,(212,651),(604,693),'ВОТ ДЕРЬМО' if ru else 'OH, SHIT',True)
        opacity=clamp(.15+t/.19)
        im.paste(popup,mask=popup.getchannel('A').point(lambda a:round(a*opacity)))
    return im


def draw_new(key,t,ru):
    t=clamp(float(t))
    if key.startswith('claim_') and key in new_keys:
        return claim(key,t,ru)
    if key.startswith('invoice') and key in new_keys:
        return invoice(key,t,ru)
    if key in ('cross_ready','cross_warning'):
        return cross(key,t,ru)
    if key=='phone':
        return plate('H',0).copy()
    raise KeyError(key)
