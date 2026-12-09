"""Artwork and motion plates for the London Necropolis Railway satire."""
from functools import lru_cache
from pathlib import Path
from math import cos, pi, sin

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps

BASE = Path(__file__).resolve().parent
W, H = 720, 1280
INK = '#112e2e'
CREAM = '#fff0cd'
BRASS = '#deb77a'
RED = '#81372f'
GREEN = '#244c43'
DYNAMIC = {'route', 'booking', 'classes', 'stations', 'review', 'tips'}
ARCHIVES = {
    'archive1': ('Вокзал в Лондоне', '1890 год', 'Wikimedia Commons'),
    'archive2': ('Билет для гроба', 'III класс · апрель 1925 года', 'Southern Railway'),
    'archive3': ('Объявление в газете', '7 ноября 1854 года', 'The Times'),
}

@lru_cache(None)
def font(n, face='sans'):
    faces = {'sans':'DejaVuSansCondensed-Bold','roman':'DejaVuSerifCondensed-Bold',
             'light':'DejaVuSansCondensed', 'italic':'DejaVuSerifCondensed-Italic'}
    return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/'+faces[face]+'.ttf', n)

def text(d, xy, value, n, color=CREAM, face='sans', anchor='lm'):
    d.text(xy, value, font=font(n,face), anchor=anchor, fill=color, stroke_width=0)

@lru_cache(None)
def photo(key):
    return Image.open(BASE/'art'/(key+'.jpg')).convert('RGB')

@lru_cache(None)
def still(key):
    return ImageOps.fit(photo(key),(W,H),Image.Resampling.LANCZOS,centering=(.5,.43))

@lru_cache(None)
def backdrop(key):
    # Keep the scene visible behind the paper forms and retain the visual field under subtitles.
    im = still(key)
    return Image.blend(im, Image.new('RGB', im.size, INK), .32)

def ease(t):
    u=max(0.,min(1.,t))
    return u*u*(3.-2.*u)

def stars(cx,cy,r):
    return [(cx+cos(-pi/2+i*pi/5)*(r if i%2==0 else .43*r),
             cy+sin(-pi/2+i*pi/5)*(r if i%2==0 else .43*r)) for i in range(10)]

@lru_cache(None)
def paper(w,h,sh):
    # Stationery with a quiet uneven stock texture; fixed noise seed prevents shimmer.
    rng=np.random.default_rng(w+h+sh)
    base=[(238,219,180),(195,214,194),(218,183,172),(232,221,194)][sh]
    y,x=np.mgrid[0:h,0:w]
    surface=rng.normal(0,.95,(h,w)) + 2.5*np.cos(y/h*pi) + 1.3*np.sin(x/w*pi)
    return Image.fromarray(np.uint8(np.clip(np.array(base)+surface[:,:,None],0,255)))

def ticket(im, xy, size, shade):
    x,y=xy; w,h=size
    sh=ImageDraw.Draw(im)
    sh.rounded_rectangle((x+3,y+6,x+w+4,y+h+7),radius=8,fill='#172421')
    cut=Image.new('L',(w,h),0);m=ImageDraw.Draw(cut)
    m.rounded_rectangle((0,0,w-1,h-1),radius=8,fill=255)
    for yy in (h*.5,):
        m.ellipse((-9,yy-9,9,yy+9),fill=0);m.ellipse((w-9,yy-9,w+9,yy+9),fill=0)
    im.paste(paper(w,h,shade),(x,y),cut)
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((x+14,y+12,x+w-15,y+h-13),radius=4,outline='#807b63',width=1)
    return d

def plaque(im,box):
    d=ImageDraw.Draw(im);x0,y0,x1,y1=box
    d.rounded_rectangle((x0+3,y0+6,x1+4,y1+6),10,fill='#15201e')
    d.rounded_rectangle(box,10,fill=INK,outline=BRASS,width=3)
    d.rounded_rectangle((x0+9,y0+9,x1-9,y1-9),5,outline='#67877a',width=1)
    for x in (x0+17,x1-17):
        for y in (y0+17,y1-17): d.ellipse((x-2,y-2,x+2,y+2),fill=BRASS)
    return d

def locomotive(d,x,y):
    d.rounded_rectangle((x-28,y-14,x+5,y+4),4,fill=RED)
    d.rectangle((x+5,y-25,x+22,y+4),fill=RED)
    d.rectangle((x+10,y-20,x+17,y-13),fill=CREAM)
    d.rectangle((x-24,y-24,x-18,y-13),fill=RED)
    d.line((x-32,y+5,x+25,y+5),fill=INK,width=4)
    for a in (-19,-6,13): d.ellipse((x+a-5,y+3,x+a+5,y+13),fill=INK)

def route(t):
    im=backdrop('london').copy();d=ticket(im,(37,367),(646,476),0)
    text(d,(75,417),'ЛОНДОНСКАЯ ПОХОРОННАЯ ДОРОГА',25,GREEN)
    d.line((73,454,647,454),fill='#a59675',width=2)
    x0,x1,y=122,596,607
    text(d,(x0-52,y-94),'Лондон',46,INK,'roman')
    text(d,(650,y-94),'Бруквуд',46,INK,'roman','rm')
    for yy in (y-4,y+4): d.line((x0,yy,x1,yy),fill='#7f8472',width=3)
    for x in range(x0+10,x1,16):d.line((x,y-8,x,y+8),fill='#7f8472',width=2)
    px=round(x0+(x1-x0)*ease(t*1.45));d.line((x0,y,px,y),fill=GREEN,width=4)
    for xx in (x0,x1):
        d.ellipse((xx-10,y-10,xx+10,y+10),fill=CREAM,outline=GREEN,width=4)
    locomotive(d,px,y-23)
    text(d,(73,689),'Вокзал у Ватерлоо',26,GREEN)
    text(d,(647,689),'Кладбище',29,GREEN,anchor='rm')
    d.line((73,742,647,742),fill='#a59675',width=1)
    text(d,(360,791),'Из города на кладбище',35,INK,'italic','mm')
    return im

def classes(t):
    im=backdrop('luggage').copy()
    d=plaque(im,(40,208,680,325));text(d,(360,266),'Классы для гробов',45,CREAM,'roman','mm')
    for j,(rn,name,shade) in enumerate((('I','Первый класс',0),('II','Второй класс',1),('III','Третий класс',2))):
        p=ease((t-.105*j)/.32)
        x=round(46+(1-p)*(110+j*34));y=362+153*j
        d=ticket(im,(x,y),(624,131),shade)
        text(d,(x+78,y+65),rn,52,INK,'roman','mm')
        for a in range(14,122,13):d.line((x+145,y+a,x+145,y+a+6),fill='#716a58',width=2)
        text(d,(x+175,y+65),name,43,INK,'roman')
    return im

def arrow(d,x,y,reverse,color):
    end=x+226
    d.line((x,y,end,y),fill=color,width=5)
    d.polygon(((end,y),(end-14,y-9),(end-14,y+9)),fill=color)
    if reverse:
        d.line((x,y+16,end,y+16),fill=color,width=3)
        d.polygon(((x,y+16),(x+14,y+8),(x+14,y+24)),fill=color)

def booking(t):
    im=backdrop('class1').copy()
    d=plaque(im,(40,223,680,336));text(d,(360,279),'Первый класс',47,CREAM,'roman','mm')
    for j,(who,num,mode,shade) in enumerate((('Живой пассажир','6','Туда и обратно',0),('Покойник','20','В одну сторону',2))):
        p=ease((t-.17*j)/.31);x=round(44+(1-p)*(38 if not j else 76));y=365+j*227
        d=ticket(im,(x,y),(632,207),shade)
        text(d,(x+32,y+46),who,35,INK,'roman')
        text(d,(x+32,y+106),mode,29,GREEN)
        arrow(d,x+35,y+151,not j,GREEN)
        d.line((x+385,y+24,x+385,y+184),fill='#8e806b',width=1)
        text(d,(x+497,y+85),num,76,RED,'roman','mm')
        text(d,(x+497,y+154),'шиллингов',24,INK,'sans','mm')
    return im

def stations(t):
    im=backdrop('chapel').copy();d=plaque(im,(35,354,685,839))
    text(d,(359,411),'Две станции Бруквуда',40,CREAM,'roman','mm')
    d.line((70,454,650,454),fill=BRASS,width=1)
    d.line((110,544,110,735),fill='#6c9085',width=6)
    p=ease(t*1.65)
    d.line((110,544,110,544+round(191*p)),fill=BRASS,width=5)
    for j,(yy,name,group) in enumerate(((544,'Северная','Все остальные'),(735,'Южная','Англикане'))):
        d.ellipse((97,yy-13,123,yy+13),fill=INK,outline=BRASS,width=4)
        text(d,(152,yy-18),name,41,CREAM,'roman')
        text(d,(154,yy+33),group,31,BRASS)
    return im

def review(t):
    im=backdrop('critic').copy();d=ticket(im,(43,550),(634,276),0)
    text(d,(79,606),'Отзыв пассажира',40,INK,'roman')
    d.line((76,648,644,648),fill='#9f8d68',width=1)
    for i in range(5):
        active=i<4 and t>=(.08*i)
        d.polygon(stars(128+i*116,737,40), fill=RED if active else '#d9c9a6',outline=INK,width=3)
    return im

def tips(t):
    im=backdrop('bed').copy()
    d=ticket(im,(34,283),(652,594),0)
    text(d,(79,344),'Чаевые под подушкой',37,INK,'roman')
    d.line((77,387,642,387),fill='#a19071',width=1)
    # A cutaway with a padded headrest and a brass catch, seen from the side.
    left,right=82,636
    d.rounded_rectangle((left,578,right,779),20,fill='#44362e',outline='#362920',width=4)
    d.rounded_rectangle((left+14,593,right-14,717),11,fill='#865b4e',outline='#c79775',width=4)
    d.line((left+19,690,right-19,690),fill='#62463e',width=3)
    for cy in (731,744,757):
        d.line([(x,cy+2*sin(x/35+cy)) for x in range(left+11,right-9,6)], fill='#765748',width=1)
    d.rounded_rectangle((329,723,393,756),7,fill=BRASS,outline='#775f40',width=3)
    d.line((343,739,379,739),fill='#775f40',width=2)
    for x,y,amount in ((314,663,3),(352,659,4),(392,669,2)):
        for j in range(amount):
            yy=y-j*6
            d.ellipse((x-17,yy-7,x+17,yy+8),fill='#905529',outline='#573b2c',width=1)
            d.ellipse((x-16,yy-8,x+16,yy+3),fill='#e2ac60',outline='#945e32')
        d.line((x-5,yy-3,x+5,yy-3),fill='#885123',width=2)
    lift=ease(t/.46)
    y0=622-round(120*lift)
    # As the top seam lifts, reveal the coins beneath it.
    cushion=Image.new('RGBA',(422,102));c=ImageDraw.Draw(cushion)
    poly=[(2,70),(15,42),(54,22),(116,11),(178,14),(224,20),(282,17),(335,8),(395,21),(417,43),(410,70),(367,86),(285,86),(223,79),(167,86),(100,94),(32,89)]
    c.polygon(poly,fill='#ead5a8',outline='#7a6d59',width=3)
    c.line([(17,69),(46,57),(93,48),(148,45),(213,49),(280,48),(342,39),(395,43)],
           fill='#fff0cf',width=6)
    c.line([(14,75),(51,81),(100,85),(163,77),(219,71),(275,78),(344,79),(404,67)],
           fill='#bb956d',width=4)
    for xx in (91,218,336):
        c.line((xx-12,51,xx,58,xx+13,51),fill='#b5936d',width=2)
        c.ellipse((xx-3,54,xx+3,60),fill='#997958')
    tilted=cushion.rotate(4.5*lift,resample=Image.Resampling.BICUBIC,expand=True)
    im.paste(tilted,(148,y0),tilted)
    # Soil spills across the lip as the rating is stamped onto the label.
    soil=ease((t-.53)/.39)
    if soil>0:
        end=round(221*soil);base=592
        points=[(101,base)]
        for xx in range(end+1):
            yy=base-round((11+5*sin(xx*.071)+3*cos(xx*.31))*(1-xx/(end+1))**.25*soil)
            points.append((101+xx,yy))
        points.append((101+end,base))
        d.polygon(points,fill='#63483a')
        for j in range(int(28*soil)):
            x=105+(31*j)%max(end,1)
            yy=base-3-(7*j%8)
            d.ellipse((x,yy,x+2,yy+1),fill='#b88d62')
    for i in range(5):
        x=264+i*47
        d.polygon(stars(x,819,15),fill=RED if i<4 and t>.59+.055*i else '#c7b595',outline='#8d7459')
    return im

@lru_cache(None)
def archive(k):
    name,date,credit=ARCHIVES[k]
    im=Image.new('RGB',(W,H),INK);d=ImageDraw.Draw(im)
    d.line((43,135,671,135),fill=BRASS,width=2)
    text(d,(47,202),name,46,CREAM,'roman')
    text(d,(49,268),date,32,BRASS)
    pic=ImageOps.contain(photo(k),(650,560),Image.Resampling.LANCZOS)
    x=(W-pic.width)//2;y=587-pic.height//2
    d.rectangle((x-4,y-4,x+pic.width+3,y+pic.height+3),fill='#e2d6b5');im.paste(pic,(x,y))
    text(d,(48,903),credit,26,CREAM,'light')
    return im

def draw(k,t,ru=True):
    if k in ARCHIVES:return archive(k)
    if k in DYNAMIC:return {'route':route,'booking':booking,'classes':classes,'stations':stations,'review':review,'tips':tips}[k](t)
    return still(k)
