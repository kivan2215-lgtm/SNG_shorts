"""Editorial plates and original indicators for the Lake Peigneur short."""
from functools import lru_cache
from math import pi, sin
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parent
SIZE = (720, 1280)
SHEETS = {
    "A": ("rig_hook", "fisher", "shore", "drill", "mine", "seep"),
    "B": ("profile", "vortex", "sinking", "barge", "tug", "captain"),
    "C": ("alert", "escape", "headcount", "canal", "falls", "gulf"),
    "D": ("rise", "returned", "clerk", "adjuster", "trophy", "fishing"),
}
PLATES = {key: (sheet, i) for sheet, keys in SHEETS.items() for i, key in enumerate(keys)}
animated = {"loss", "refund", "claims", "headcount", "claims_all", "rig_hook", "fishing"}
CREAM, GOLD, SALMON = "#fff1cd", "#f5c775", "#ed936f"
DARK, SEA, PALE = "#122c30", "#80cabd", "#cebfa1"
FOCUS = {"fisher": .24, "sinking": .80, "mine": .32, "canal": .20, "rise": .70, "adjuster": .37, "returned": .70}


@lru_cache(None)
def font(size, kind="bold"):
    family = {"bold": "DejaVuSans-Bold", "mono": "DejaVuSansMono-Bold",
              "plain": "DejaVuSans", "serif": "DejaVuSerif-Bold"}[kind]
    return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/" + family + ".ttf", size)


@lru_cache(None)
def tile_image(key):
    sheet, i = PLATES[key]
    with Image.open(ROOT / (sheet + ".png")) as pic:
        w, h = pic.size
        col, row = i % 3, i // 3
        panel = pic.crop((col*w//3+4, row*h//2+4,
                          (col+1)*w//3-4, (row+1)*h//2-4)).convert("RGB")
    return panel


@lru_cache(None)
def plate(key):
    return ImageOps.fit(tile_image(key), SIZE, Image.Resampling.LANCZOS,
                        centering=(FOCUS.get(key, .5), .5))


@lru_cache(None)
def pan_source(key):
    return tile_image(key).resize((1280,1280), Image.Resampling.LANCZOS)


def pan(key,t):
    # A single motivated pan reveals what the onlooker sees, at fixed focal length.
    start,end=(.09,.96) if key=="rig_hook" else (.04,.90)
    u=smooth((t-.10)/.76)
    left=round(560*(start+(end-start)*u))
    return pan_source(key).crop((left,0,left+720,1280))


def smooth(x):
    x = min(1., max(0., x))
    return x*x*(3.-2.*x)


def word(d, pos, text, size, fill=CREAM, kind="bold", anchor="lm"):
    d.text(pos, text, font=font(size, kind), fill=fill, anchor=anchor)


def hull(d, x, y, water, body, outline=None):
    """Small open deck barge, proportioned like an inland flat-bottom hull."""
    d.polygon([(x-31,y-5),(x+28,y-5),(x+34,y-2),(x+27,y+5),
               (x-25,y+5),(x-34,y)], fill=body, outline=outline)
    d.line((x-19,y-8,x+20,y-8), fill=body, width=2)
    for px in (x-17,x-5,x+7,x+18):
        d.line((px,y-4,px,y+1), fill=water, width=1)


def inventory(im, t, ru, returns):
    d = ImageDraw.Draw(im)
    x0,y0,x1,y1 = 41, 594, 679, 888
    d.rounded_rectangle((x0+2,y0+6,x1+2,y1+6),10,fill="#18201d")
    d.rounded_rectangle((x0,y0,x1,y1),10,fill=DARK,outline=PALE,width=2)
    d.line((67,y0+66,651,y0+66),fill="#536b65",width=2)
    if returns:
        title = "ВЕРНУЛОСЬ НАВЕРХ" if ru else "BACK ON THE SURFACE"
    else:
        title = "БАРЖИ В ВОРОНКЕ" if ru else "BARGES IN THE WHIRLPOOL"
    word(d,(67,629),title,25,CREAM)
    n = 9 if returns else 11
    # By 78% of each shot the viewer sees the complete result.
    progress = smooth(t/.78) * n
    count = int(progress + .00001)
    word(d,(649,630),str(count) + " / 11",32,GOLD,"mono","rm")
    for i in range(11):
        row,col = divmod(i,6)
        x = 116+col*96
        y = 710+row*79
        phase=smooth(progress-i)
        water_y = y+5
        for j in range(2):
            points=[(u,water_y+4*j+sin((u-x)/9 + t*2*pi)*1.3)
                    for u in range(x-38,x+39,3)]
            d.line(points,fill="#507e79",width=2)
        if returns:
            # Inactive berth positions stay outlined below water.
            hull(d,x,y+12,"#26484b","#315356")
            if phase>0:
                yy = round(y+12-25*phase + 1.3*sin(t*9+i))
                hull(d,x,yy,DARK,SEA)
        else:
            # Crop the hull below water rather than letting it drift off-screen.
            obj=Image.new("RGBA",(80,32))
            hd=ImageDraw.Draw(obj)
            hull(hd,40,13,DARK,GOLD)
            dy=round(24*phase)
            remain=max(0,25-dy)
            if remain:
                vis=obj.crop((0,0,80,remain))
                im.paste(vis,(x-40,y-14+dy),vis)
        word(d,(x,y+31),f"{i+1:02}",15,"#c5c3aa","mono","mm")
    d.line((67,853,651,853),fill="#536b65",width=1)
    for x in (53,667):
        for y in (y0+12,y1-12):
            d.ellipse((x-2,y-2,x+2,y+2),fill=PALE)
    return im


def rescue(im,t,ru):
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((44,672,675,861),8,fill="#f1ddad",outline="#7c563b",width=3)
    d.rounded_rectangle((228,660,489,685),6,fill="#938870",outline="#464a42")
    word(d,(73,721),"ЭВАКУАЦИЯ ИЗ ШАХТЫ" if ru else "MINE EVACUATION",27,DARK)
    d.line((73,747,640,747),fill="#9c8e6f",width=2)
    # Sources give different crew totals. Show only the confirmed evacuation outcome.
    word(d,(76,795),"Все спаслись" if ru else "All accounted for",37,DARK,"bold")
    path=[(544,805),(563,824),(603,772)]
    p=smooth((t-.07)/.60)*2
    for i in range(2):
        u=min(1,max(0,p-i));a,b=path[i:i+2]
        if u:
            d.line((a,(a[0]+u*(b[0]-a[0]),a[1]+u*(b[1]-a[1]))),fill="#236253",width=9)
    return im


def claim(im,t,ru,all_items=False):
    d=ImageDraw.Draw(im)
    d.polygon(((47,657),(662,642),(669,857),(55,872)),fill="#352d25")
    d.polygon(((44,646),(660,635),(667,849),(51,863)),fill="#f1dfb7",outline="#876a45")
    ink="#3a3831"
    word(d,(79,681),"Что пропало?" if ru else "What went missing?",30,ink,"serif")
    d.line((79,714,632,707),fill="#a68b62",width=2)
    if all_items:
        text = "Выбрать всё" if ru else "Select everything"
    else:
        text = "Озеро" if ru else "The lake"
    d.rectangle((81,754,121,794),outline=ink,width=3)
    word(d,(151,774),text,34,ink)
    p=smooth((t-.08)/.57)*2
    path=[(85,774),(99,792),(132,740)]
    for i in range(2):
        u=min(1,max(0,p-i));a,b=path[i:i+2]
        if u:
            d.line((a,(a[0]+u*(b[0]-a[0]),a[1]+u*(b[1]-a[1]))),fill="#b84835",width=6)
    return im


def draw(key,t,ru):
    t=min(1., max(0.,float(t)))
    if key in ("rig_hook","fishing"):
        return pan(key,t)
    if key=="map":
        return map_sheet(bool(ru)).copy()
    if key=="archive":
        return archive(bool(ru)).copy()
    if key=="loss" or key=="refund":
        return inventory(plate("returned" if key=="refund" else "barge").copy(),t,ru,key=="refund")
    if key in ("claims","claims_all"):
        return claim(plate("adjuster" if key=="claims" else "clerk").copy(),t,ru,key=="claims_all")
    im=plate(key).copy()
    return rescue(im,t,ru) if key=="headcount" else im

@lru_cache(None)
def map_sheet(ru):
    """A full map extract, preserving both banks of the lake."""
    with Image.open(ROOT/"map1963.jpg") as source:
        image=ImageOps.fit(source.convert("RGB"),(720,891),Image.Resampling.LANCZOS,
                           centering=(.82,.50))
    im=Image.new("RGB",SIZE,"#e4dec7")
    d=ImageDraw.Draw(im)
    for y in range(0,1280,8):
        d.line((0,y,720,y),fill="#e8e2cc")
    im.paste(image,(0,19))
    d.line((0,911,720,911),fill="#385e56",width=3)
    word(d,(36,946),"Озеро Пеньёр" if ru else "Lake Peigneur",34,DARK,"serif")
    word(d,(681,946),"1963",32,DARK,"mono","rm")
    word(d,(36,981),"Луизиана  ·  USGS" if ru else "Louisiana  ·  USGS",22,DARK,"plain")
    return im


@lru_cache(None)
def archive(ru):
    with Image.open(ROOT/"lake_real.jpg") as source:
        image=ImageOps.fit(source.convert("RGB"),(720,898),Image.Resampling.LANCZOS,
                           centering=(.5,.5))
    im=Image.new("RGB",SIZE,"#142726")
    im.paste(image,(0,0))
    d=ImageDraw.Draw(im)
    d.line((0,898,719,898),fill=PALE,width=2)
    word(d,(30,932),"Озеро Пеньёр" if ru else "Lake Peigneur",34,CREAM,"serif")
    word(d,(687,932),"2023",31,GOLD,"mono","rm")
    credit="Аэрофотосъёмка · USDA/FSA, NAIP" if ru else "Aerial survey · USDA/FSA, NAIP"
    word(d,(31,969),credit,21,CREAM,"plain")
    return im
