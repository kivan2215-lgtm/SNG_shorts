"""Portrait Chicago travel-brochure cutaways. Local progress t runs from zero to one."""
from pathlib import Path
from functools import lru_cache
from math import cos, sin, pi, floor
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageFilter

ROOT = Path(__file__).resolve().parent
W,H=720,1280
L=Image.Resampling.LANCZOS
NAVY='#102f43'; BLUE='#24536a'; TEAL='#4094a0'; MINT='#9ad0c6'
CREAM='#f5ead0'; PAPER='#eee2c5'; GOLD='#f5b45b'; ORANGE='#dc602e'; INK='#17384a'
FONTS={
    'display':'/usr/share/fonts/truetype/noto/NotoSerifDisplay-BoldItalic.ttf',
    'serif':'/usr/share/fonts/truetype/noto/NotoSerifDisplay-Bold.ttf',
    'body':'/usr/share/fonts/truetype/open-sans/OpenSans-Regular.ttf',
    'bold':'/usr/share/fonts/truetype/open-sans/OpenSans-Bold.ttf',
    'cond':'/usr/share/fonts/truetype/open-sans/OpenSans-CondBold.ttf',
    'mono':'/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf',
}
DYNAMIC={'rating','receipt','weight','plaque','bridge_model','camera_model','soup'}
ARCHIVE={
    'archive_boat': ('archive_little_lady','Chicago’s Little Lady','Chicago’s Little Lady','15.09.2017','Asher Heimermann','CC BY 3.0'),
    'archive_bridge': ('archive_kinzie_bridge','Мост Кинзи-стрит','Kinzie Street Bridge','15.05.2023','Antony-22','CC BY-SA 4.0'),
    'archive_grate': ('archive_kinzie_grate','Настил Кинзи-стрит','Kinzie Street grating','11.02.2020','LocusXovier','CC BY-SA 4.0'),
    'archive_band': ('archive_band_melbourne_2005','Dave Matthews Band','Dave Matthews Band','21.03.2005','David Iliff','CC BY-SA 3.0'),
}
def tr(ru,a,b):return a if ru else b
def sat(t):return min(1.,max(0.,float(t)))
def ease(t,a=0,b=1):
    x=sat((t-a)/(b-a));return x*x*(3-2*x)
def out(t):
    x=sat(t);return 1-(1-x)**3
@lru_cache(None)
def ft(name,size):return ImageFont.truetype(FONTS[name],size)
def write(d,x,y,s,size,color=INK,face='body',anchor='lt',width=None):
    font=ft(face,size)
    while width is not None and d.textlength(s,font=font)>width and size>13:
        size-=1;font=ft(face,size)
    d.text((round(x),round(y)),s,fill=color,font=font,anchor=anchor)
def ruled(d,x0,y,x1,ink,width=1):d.line((x0,y,x1,y),fill=ink,width=width)
def dashed(d,x0,y,x1,col,dash=10,gap=6):
    for x in range(x0,x1,dash+gap):d.line((x,y,min(x1,x+dash),y),fill=col,width=2)
@lru_cache(18)
def stock(size,base,seed=53):
    # Uncoated paper, not a blur derived from the adjoining photo.
    from PIL import ImageColor
    w,h=size;y,x=np.ogrid[:h,:w]
    noise=np.random.default_rng(seed).normal(0,1.8,(h,w))
    grain=noise+1.1*np.sin(y/3.5)+1.4*np.sin((x+y)/151)-3*((x-w*.48)/w)**2
    rgb=np.array(ImageColor.getrgb(base),dtype=float)[None,None,:]
    return Image.fromarray(np.uint8(np.clip(rgb+grain[...,None],0,255)))
def rounded_paste(canvas,piece,xy,angle=0,shadow=True):
    lay=piece if piece.mode=='RGBA' else piece.convert('RGBA')
    if angle:lay=lay.rotate(angle,Image.Resampling.BICUBIC,expand=True)
    x,y=xy
    if shadow:
        m=lay.getchannel('A').filter(ImageFilter.GaussianBlur(6)).point(lambda q:q*43//100)
        canvas.paste('#082432',(x+6,y+10,x+6+lay.width,y+10+lay.height),m)
    canvas.paste(lay,(x,y),lay)
@lru_cache(maxsize=36)
def photo(key):
    with Image.open(ROOT/'art'/f'{key}.jpg') as f:return ImageOps.exif_transpose(f).convert('RGB')
def star(cx,cy,r):
    return [(round(cx+cos(-pi/2+i*pi/5)*r*(1 if i%2==0 else .44)),
             round(cy+sin(-pi/2+i*pi/5)*r*(1 if i%2==0 else .44))) for i in range(10)]

@lru_cache(maxsize=4)
def skyline(w,h,scheme):
    """An illustrated travel postcard. The skyline is intentionally an engraving."""
    r=2
    im=Image.new('RGB',(w*r,h*r))
    from PIL import ImageColor
    a,b=('#7cbec1','#f7db9e') if scheme=='day' else ('#233e54','#78afb2')
    top=np.array(ImageColor.getrgb(a));bottom=np.array(ImageColor.getrgb(b))
    for y in range(im.height):
        c=tuple((top+(bottom-top)*(y/im.height)).astype(int))
        ImageDraw.Draw(im).line((0,y,im.width,y),fill=c)
    d=ImageDraw.Draw(im)
    def point(x,y):return (round(x/720*im.width),round(y/360*im.height))
    def polygon(points,color):d.polygon([point(*p) for p in points],fill=color)
    def rect(x0,y0,x1,y1,c):d.rectangle((*point(x0,y0),*point(x1,y1)),fill=c)
    def line(p,c=BLUE,b=1):d.line([point(*xy) for xy in p],fill=c,width=max(1,round(b*r)),joint='curve')
    def oval(x0,y0,x1,y1,col):d.ellipse((*point(x0,y0),*point(x1,y1)),fill=col)
    oval(480,34,576,130,'#f4b565')
    for x,y,ln in [(18,68,105),(150,51,73),(318,88,140),(593,62,90),(70,119,78)]:
        for j in range(3):line([(x+j*9,y+j*4),(x+ln-j*15,y+j*4)],'#c9d7c5',1)
    rng=np.random.default_rng(31)
    for x in range(-12,736,20):
        ww=int(rng.integers(12,36));yy=int(rng.integers(132,201));rect(x,yy,x+ww,252,'#6d989c')
        for j in range(x+3,x+ww-2,5):line([(j,yy+4),(j,245)],'#80aaa8',1)
    # Willis Tower, corn-cob towers, and several riverfront rooflines.
    polygon([(7,253),(7,177),(29,177),(29,162),(54,162),(54,145),(88,145),(88,171),(105,171),(105,250)],BLUE)
    polygon([(107,246),(107,127),(123,127),(123,83),(141,83),(141,52),(168,52),(168,79),(180,79),(180,119),(202,119),(202,248)],NAVY)
    for x in (147,159):line([(x,52),(x,20)],NAVY,2)
    for x in (117,126,135,146,155,165,175,184,193):line([(x,155 if x<123 or x>179 else 87),(x,247)],'#547a84')
    for x,top in [(225,140),(267,129)]:
        for yy in range(top,250,8):
            oval(x,yy,x+38,yy+10,BLUE);rect(x+5,yy+4,x+34,yy+10,BLUE)
            line([(x+2,yy+5),(x+36,yy+5)],'#86a9a5',1)
    polygon([(316,252),(316,165),(328,165),(328,148),(343,148),(351,109),(360,148),(378,148),(378,164),(392,164),(392,251)],BLUE)
    oval(342,155,359,174,'#e9d2a1');line([(350,160),(350,165),(354,166)],NAVY,1)
    for xx in range(325,388,9):line([(xx,186),(xx,244)],'#6c98a0',2)
    polygon([(421,251),(421,162),(434,162),(438,124),(447,143),(455,108),(466,143),(477,124),(482,162),(493,162),(493,252)],NAVY)
    for xx in (433,445,458,472,484):line([(xx,170),(xx,245)],'#729398',2)
    for x,y,ww in [(512,162,29),(550,135,38),(597,174,51),(643,148,46),(684,120,50)]:
        rect(x,y,x+ww,250,BLUE)
        for xx in range(x+4,x+ww-2,7):line([(xx,y+7),(xx,241)],'#8eb1a9')
    rect(0,248,720,360,'#458d96' if scheme=='day' else '#346777')
    polygon([(0,248),(720,248),(720,257),(0,264)],'#244a59')
    for _ in range(85):
        xx=int(rng.integers(-10,720));yy=int(rng.integers(265,359));ln=int(rng.integers(4,52))
        line([(xx,yy),(xx+ln,yy)],'#7caeac' if yy%3 else '#b5c7af',1)
    # Low sightseeing boat in profile.
    polygon([(366,294),(555,293),(531,312),(396,313)],'#f5e6bd')
    polygon([(390,274),(502,274),(527,293),(389,293)],'#f4dfb4')
    rect(395,270,502,274,'#d96537')
    for xx in range(396,507,13):rect(xx,279,xx+8,288,NAVY)
    line([(391,313),(536,312)],NAVY,2)
    return im.resize((w,h),L)

@lru_cache(4)
def backing(flavor):
    base=stock((W,H),{'night':'#1b4458','sand':'#d6c6a6','lagoon':'#397782'}[flavor],117).copy()
    d=ImageDraw.Draw(base)
    # Overscale engraved river currents carry through the entire vertical ground.
    col={'night':'#254e60','sand':'#cbbb9f','lagoon':'#47828b'}[flavor]
    for z in range(-13,37):
        pts=[]
        for x in range(-10,740,8):
            pts.append((x,round(z*43 + 83*sin(x/228+.19*z)+26*sin(x/97+1.1))))
        d.line(pts,fill=col,width=2)
    return base
@lru_cache(16)
def archived(key,ru):
    code,title_ru,title_en,date,author,lic=ARCHIVE[key]
    im=backing('night').copy();d=ImageDraw.Draw(im)
    # A single documented photo, shown large in a physical photographic mount.
    if key=='archive_bridge':
        crop=(.13,.07,.91,.92); viewport=(0,156,720,837)
    elif key=='archive_boat':
        crop=(.17,.02,.88,.96); viewport=(0,128,720,842)
    elif key=='archive_band':
        crop=(0.,0.,1.,1.); viewport=(0,275,720,766)
    else:
        crop=(.04,.0,.95,1.0);viewport=(0,111,720,840)
    pic=photo(code);dw,dh=viewport[2]-viewport[0],viewport[3]-viewport[1]
    reg=pic.crop(tuple(round(v*(pic.width if n%2==0 else pic.height)) for n,v in enumerate(crop)))
    im.paste(ImageOps.fit(reg,(dw,dh),method=L),(viewport[0],viewport[1]))
    d=ImageDraw.Draw(im);bottom=viewport[3]
    d.rectangle((0,bottom,719,bottom+138),fill='#f1e6c9')
    d.rectangle((0,bottom,11,bottom+138),fill='#dc6b37')
    write(d,30,bottom+14,title_ru if ru else title_en,39,NAVY,'serif',width=650)
    place='Мельбурн' if ru else 'Melbourne'
    legend=(place+' · ' if key=='archive_band' else '')+date
    write(d,32,bottom+68,legend,22,BLUE,'mono')
    write(d,32,bottom+100,author+'  ·  '+lic,18,BLUE,'mono',width=648)
    return im

@lru_cache(2)
def rating_base(ru):
    im=backing('night').copy()
    # A dog-eared illustrated postcard and detachable paper comment slip.
    d=ImageDraw.Draw(im)
    d.polygon([(-24,227),(641,164),(739,823),(86,902)],fill='#778d86')
    d.polygon([(-24,218),(639,153),(738,810),(86,889)],fill='#c67442')
    card=stock((636,754),CREAM,23).copy()
    c=ImageDraw.Draw(card)
    c.rectangle((18,18,617,735),outline='#96a49a',width=2)
    card.paste(skyline(588,273,'day'),(24,25))
    c=ImageDraw.Draw(card)
    write(c,35,318,tr(ru,'Мой отзыв','My review'),58,NAVY,'display')
    ruled(c,35,400,600,'#b09f80',2)
    write(c,37,435,tr(ru,'Архитектура','Architecture'),36,NAVY,'bold')
    dashed(c,36,542,593,'#bcad93',6,6)
    rounded_paste(im,card,(42,180))
    return im
def rating(t,ru):
    im=rating_base(ru).copy();d=ImageDraw.Draw(im)
    if t>=.52:
        write(d,79,747,tr(ru,'Кухня','Cuisine'),36,NAVY,'bold')
    for row,y in enumerate([686,818]):
        if row==1 and t<.52:continue
        for k in range(5):
            cx=105+105*k;r=22
            polygon=star(cx,y,r)
            done=row==0 and ease(t, .025+.08*k,.14+.08*k)>.5
            d.polygon(polygon,fill=ORANGE if done else CREAM)
            d.line(polygon+[polygon[0]],fill=ORANGE if done else '#729097',width=3,joint='curve')
    if t>=.52:
        q=ease(t,.52,.75);x=555;y=793
        # A printer's slope on the zero is an editorial joke, not a forged review.
        d.line([(x+3,y+42),(x+3+int(49*q),y+42)],fill=ORANGE,width=3)
        write(d,604,807,'0/5',19,NAVY,'mono',anchor='rt')
    return im

@lru_cache(2)
def ticket_base(ru):
    im=backing('lagoon').copy()
    # A familiar perforated tour ticket protrudes from a period cash-desk tray.
    card=stock((630,524),CREAM,77).copy();c=ImageDraw.Draw(card)
    card.paste(skyline(598,205,'day'),(16,16))
    write(c,25,248,tr(ru,'Речная прогулка','River cruise'),49,NAVY,'serif',width=580)
    write(c,28,318,tr(ru,'Билет на экскурсию','Sightseeing ticket'),27,BLUE)
    dashed(c,22,377,605,'#879ba0',11,8)
    for i in range(36,606,10):
        c.line((i,413,i,466 if i%3==0 else 453),fill=BLUE,width=2+(i%4==0))
    rounded_paste(im,card,(42,272))
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((20,810,702,941),radius=19,fill='#163b50',outline='#84a19a',width=3)
    d.rounded_rectangle((39,826,680,860),radius=10,fill='#082b3c')
    d.line((53,859,665,859),fill='#a4b9ad',width=3)
    for x in [57,662]:d.ellipse((x-6,894,x+6,906),fill='#a4b9ad');d.line((x-3,902,x+3,898),fill=NAVY,width=2)
    write(d,360,881,tr(ru,'Касса на причале','Riverfront ticket desk'),22,'#c5d0b8','mono',anchor='mt',width=470)
    return im
@lru_cache(2)
def refund_stamp(ru):
    z=Image.new('RGBA',(459,130));d=ImageDraw.Draw(z)
    d.rounded_rectangle((4,5,451,122),radius=6,outline='#ad4828',width=8)
    d.rounded_rectangle((16,17,440,111),radius=3,outline='#ad4828',width=2)
    write(d,229,67,tr(ru,'ВОЗВРАТ','REFUNDED'),61,'#ad4828','cond','mm',width=403)
    # Worn rubber impression.
    rng=np.random.default_rng(8)
    for x,y in zip(rng.integers(0,459,900),rng.integers(0,130,900)):
        d.line((int(x),int(y),int(x)+1,int(y)),fill=(0,0,0,0))
    return z.rotate(8,Image.Resampling.BICUBIC,expand=True)
def receipt(t,ru):
    im=ticket_base(ru).copy()
    if t>=.22:
        stamp=refund_stamp(ru);q=ease(t,.22,.40)
        # Only the flexible paper imprint moves, never the camera.
        s=1+.085*(1-q);p=stamp.resize((round(stamp.width*s),round(stamp.height*s)),Image.Resampling.BICUBIC)
        if q<1:p.putalpha(p.getchannel('A').point(lambda x:round(x*q)))
        im.paste(p,(136,648-round(19*(1-q))),p)
    return im

@lru_cache(2)
def weight_base(ru):
    im=backing('night').copy();d=ImageDraw.Draw(im)
    # A cast-metal dock scale viewed straight on.
    for x in (44,676):
        d.line((x,135,x,934),fill='#426475',width=1)
        for y in (174,367,729,915):d.ellipse((x-3,y-3,x+3,y+3),fill='#759797')
    write(d,360,219,tr(ru,'Масса сброса','Estimated load'),34,MINT,'serif','mt')
    write(d,360,278,tr(ru,'≈ 360 кг','≈ 360 kg'),82,CREAM,'bold','mt',width=610)
    d.rounded_rectangle((115,696,608,871),radius=31,fill='#173344',outline='#74999d',width=3)
    d.rounded_rectangle((130,712,593,849),radius=25,fill='#638e90',outline='#9cb7a6',width=3)
    d.ellipse((182,711,541,880),fill='#193f50',outline='#355d68',width=3)
    d.ellipse((193,720,530,872),fill='#e3d1aa',outline='#e9e4c5',width=6)
    for j in range(21):
        ang=(190-j*8)*pi/180;rad=133;inner=rad-(15 if j%5==0 else 7)
        ax=361+rad*cos(ang);ay=826-83*sin(ang)
        bx=361+inner*cos(ang);by=826-(83-(12 if j%5==0 else 5))*sin(ang)
        d.line((ax,ay,bx,by),fill=INK,width=3 if j%5==0 else 2)
    write(d,230,824,'0',18,INK,'mono','mt')
    write(d,357,762,'200',18,INK,'mono','mt')
    write(d,477,806,'400',18,INK,'mono','mt')
    # Thick riveted weighing platform.
    d.polygon([(62,638),(646,638),(672,659),(37,659)],fill='#b0c1af')
    d.rounded_rectangle((38,655,672,689),radius=8,fill='#769a9a',outline='#b1c3b4',width=2)
    d.rectangle((57,683,652,703),fill='#264854')
    for x in (61,649):d.ellipse((x-4,665,x+4,673),fill='#d8d6b8')
    # Reading below the scale states what the pictured objects mean.
    write(d,360,902,tr(ru,'18 дисков по 20 кг','18 weight plates × 20 kg'),35,CREAM,'bold','mt',width=630)
    return im
@lru_cache(3)
def iron(color):
    # Broad aperture and three cast grip holes make this recognisable as a gym plate.
    palette=[('#3d7279','#2e555e','#a5c7b9'),('#527a7b','#31545d','#b4cabb'),('#667d77','#3b595d','#c8ccad')]
    top,edge,rim=palette[color]
    a=Image.new('RGBA',(171,51));d=ImageDraw.Draw(a)
    d.ellipse((4,12,168,48),fill=edge,outline='#193640',width=2)
    d.rectangle((5,22,166,30),fill=edge)
    d.ellipse((4,5,168,40),fill=top,outline=rim,width=2)
    d.ellipse((10,9,161,36),outline='#749994',width=2)
    for coords in [(73,17,98,24),(26,17,49,23),(121,17,143,23)]:
        d.ellipse(coords,fill='#233e47',outline='#76948c',width=1)
    return a
def weight(t,ru):
    im=weight_base(ru).copy();d=ImageDraw.Draw(im)
    # Three stacks of six, filled in rows; all eighteen can be counted.
    f=6+12*out((t-.02)/.65)
    for k in range(18):
        p=sat(f-k)
        if p<=0:continue
        stack=k%3;level=k//3
        off=round(31*(1-out(p)))
        x=83+176*stack;y=601-25*level-off
        disc=iron((stack+level)%3)
        if p<1:
            disc=disc.copy();disc.putalpha(disc.getchannel('A').point(lambda a:round(a*p)))
        im.paste(disc,(x,y),disc)
    # The pointer is coupled to the pictured load; 20 plates correspond to 400 kg.
    d=ImageDraw.Draw(im);ang=(190-(f/20)*160)*pi/180
    xx=361+105*cos(ang);yy=826-70*sin(ang)
    d.line((361,826,xx,yy),fill=ORANGE,width=5)
    d.ellipse((353,818,369,834),fill=INK,outline='#8e947e',width=2)
    return im

@lru_cache(2)
def plaque_base(ru):
    im=backing('sand').copy()
    panel=stock((636,638),CREAM,88).copy();d=ImageDraw.Draw(panel)
    d.rectangle((17,17,618,620),outline='#a99d81',width=2)
    # Stylised elevation of a Chicago river truss, in the language of an engraving.
    d.rectangle((28,27,607,241),fill='#1e4a5d')
    for y in (187,192,206,216,225):d.line((29,y,607,y-3),fill='#749898' if y%2==0 else '#578389',width=1)
    for x,h in [(50,36),(80,52),(113,35),(157,72),(194,55),(229,40),(457,55),(510,70),(542,60)]:
        d.rectangle((x,155-h,x+24,155),fill='#4f7980')
        for yy in range(158-h,151,7):d.line((x+3,yy,x+19,yy),fill='#7c9b97')
    for s0,s1 in [(43,303),(306,580)]:
        pts=[(s0,173),(s0+37,129),(s0+79,103),(s1-75,103),(s1-35,130),(s1,173)]
        d.line(pts,fill='#d4b182',width=8,joint='curve')
        d.line((s0,170,s1,170),fill='#bd8a62',width=7)
        for (x,y),(nx,ny) in zip(pts,pts[1:]):
            d.line((x,y,nx,169),fill='#bf916b',width=3)
            d.line((x,169,nx,ny),fill='#bf916b',width=3)
    d.line((28,178,607,178),fill='#cc996e',width=4)
    for x in [36,290,566]:
        d.polygon([(x,178),(x+22,178),(x+24,216),(x-2,216)],fill='#a99978')
    write(d,37,268,tr(ru,'Мост Кинзи-стрит','Kinzie Street Bridge'),40,NAVY,'serif',width=570)
    d.line((39,343,597,343),fill='#ada88f',width=2)
    write(d,40,372,'2004',42,BLUE,'mono')
    write(d,597,372,'2023',42,NAVY,'mono','rt')
    # Nineteen small rivets stand for the elapsed years shown on the same line.
    for j in range(20):
        x=45+j*(545/19);d.ellipse((x-3,440,x+3,446),fill='#8ea4a0')
    write(d,40,487,tr(ru,'Памятная табличка','A commemorative plaque'),39,NAVY,'serif',width=565)
    write(d,40,550,'Riot Fest',25,BLUE,'bold')
    rounded_paste(im,panel,(42,237))
    return im
def plaque(t,ru):
    im=plaque_base(ru).copy();d=ImageDraw.Draw(im)
    f=out((t+.04)/.67);end=87+round(545*f)
    d.line((87,680,end,680),fill=ORANGE,width=4)
    for j in range(20):
        x=round(87+j*(545/19))
        if x<=end:d.ellipse((x-3,677,x+3,683),fill=ORANGE)
    d.ellipse((end-6,674,end+6,686),fill=GOLD,outline=ORANGE,width=2)
    return im

@lru_cache(2)
def settlement_base(ru):
    import json
    im=backing('night').copy()
    card=stock((642,622),CREAM,64).copy();d=ImageDraw.Draw(card)
    d.rectangle((17,17,624,604),outline='#b0a58c',width=2)
    d.rectangle((22,22,619,101),fill=BLUE)
    write(d,40,48,tr(ru,'Соглашение','Settlement'),33,CREAM,'serif')
    write(d,595,56,'2005',25,CREAM,'mono','rt')
    # A geographic reference; no imitation of a court seal, signatures or a check.
    path=ROOT/'research/illinois_outline.json'
    if path.exists():
        xy=np.array(json.loads(path.read_text())['coordinates'],dtype=float)
        lon=xy[:,0];lat=xy[:,1]
        xx=73+(lon-lon.min())/(lon.max()-lon.min())*120
        yy=160+(lat.max()-lat)/(lat.max()-lat.min())*196
        d.polygon(list(zip(xx,yy)),fill='#578594',outline=BLUE,width=3)
    else:
        d.polygon([(99,161),(173,161),(186,195),(184,315),(166,339),(154,358),(132,337),(126,312),(97,291),(85,265),(89,246),(73,219),(91,196)],fill='#578594',outline=BLUE,width=3)
    write(d,231,198,tr(ru,'Штат','State of'),28,BLUE,'mono')
    write(d,229,247,tr(ru,'Иллинойс','Illinois'),48,NAVY,'serif',width=365)
    ruled(d,41,391,595,'#91a5a0',2)
    write(d,42,420,tr(ru,'Сумма соглашения','Settlement amount'),29,BLUE,'bold',width=560)
    write(d,38,479,tr(ru,'$200 000','$200,000'),75,NAVY,'bold',width=568)
    rounded_paste(im,card,(39,259))
    return im
def settlement(t,ru):
    im=settlement_base(ru).copy();d=ImageDraw.Draw(im);q=ease(t,.08,.70)
    if q:d.line((84,826,84+round(450*q),826),fill=ORANGE,width=5)
    return im

@lru_cache(45)
def full(key):
    return ImageOps.fit(photo(key),(W,H),method=L,centering=(.5,.48))
def draw(key,t=0.,ru=True):
    t=sat(t);ru=bool(ru)
    if key in ARCHIVE:return archived(key,ru)
    if key=='rating':return rating(t,ru)
    if key=='receipt':return receipt(t,ru)
    if key=='weight':return weight(t,ru)
    if key=='plaque':return plaque(t,ru)
    if key=='settlement':return settlement(t,ru)
    if key=='soup':
        from helmet_gag import soup
        return soup(t)
    if key in ('bridge_model','camera_model'):
        from studio import frame
        return frame(key,t,ru)
    return full(key)
DYNAMIC.add('settlement')
