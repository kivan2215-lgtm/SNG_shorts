"""Native 720×1280 data-driven T1 anatomy inserts. t=normalized shot progress (0–1)."""
from pathlib import Path
from functools import lru_cache
import math
from PIL import Image, ImageDraw, ImageFont

P=Path(__file__).resolve().parent/'anatomy_slices'
FONT='/usr/share/fonts/truetype/dejavu/'
TEXT=(226,238,232)
MINT=(122,201,183)
MUTED=(157,179,172)
PALE=(180,209,198)

@lru_cache(maxsize=40)
def font(size, style='regular'):
    face={'mono':'DejaVuSansMono.ttf','bold':'DejaVuSans-Bold.ttf','regular':'DejaVuSans.ttf'}[style]
    return ImageFont.truetype(FONT+face,size)

@lru_cache(maxsize=8)
def background(ru,alt):
    frame=Image.new('RGB',(720,1280),(5,17,19))
    d=ImageDraw.Draw(frame)
    for y in range(1280):
        strength=max(0,1-abs(y-450)/920)
        d.line((0,y,720,y), fill=(int(5+3*strength),int(16+11*strength),int(18+12*strength)))
    d.text((44,62),'АНАТОМИЯ   /   МРТ' if ru else 'ANATOMY   /   MRI',font=font(21,'mono'),fill=MINT)
    d.text((669,62),'T1',anchor='ra',font=font(21,'mono'), fill=MINT)
    d.line((45,109,671,109),fill=(57,92,89),width=2)
    if ru:
        title=('Голова в разрезе','Три поперечных среза') if alt else ('МР-срез лосося','из эксперимента')
    else:
        title=('Inside the head','Three cross-sections') if alt else ('The salmon’s MRI','from the experiment')
    for i,line in enumerate(title):
        d.text((41,131+i*53),line,font=font(43 if i==0 else 37,'bold' if i==0 else 'regular'),fill=TEXT if i==0 else PALE)
    # Full scan plate; all text and imagery sit above the subtitle area.
    d.rounded_rectangle((36,280,683,866),radius=10,fill=(1,8,10),outline=(51,78,79),width=2)
    d.text((46,895),'Данные  ·  Craig Bennett и соавт.' if ru else 'Source data  ·  Craig Bennett et al.',font=font(21),fill=MUTED)
    return frame

@lru_cache(maxsize=36)
def scan(key,width,height):
    raw=Image.open(P/(key+'.png')).convert('L').resize((width,height),Image.Resampling.BICUBIC)
    # Neutral light for anatomy, gently blue-green black matching the image field.
    bands=[raw.point([round(a+(b-a)*i/255) for i in range(256)]) for a,b in ((1,240),(8,246),(10,242))]
    return Image.merge('RGB',tuple(bands))

def frame(t, ru=True, variant='signal_tease'):
    p=max(0.0,min(1.0,float(t)))
    alt=variant in ('t1','cross')
    im=background(ru,alt).copy()
    d=ImageDraw.Draw(im)
    if not alt:
        # Six adjacent measured planes shown in native acquisition order.
        k=48+min(6,int(p*7))
        im.paste(scan(f'long{k}',435,575),(154,286))
        d.text((58,309),('СРЕЗ ' if ru else 'SLICE ')+str(k+1).zfill(3),font=font(17,'mono'),fill=MINT)
        # 435 screen pixels / 158 original columns / .9375 mm per column.
        width=round((435/158)*20/.9375)
        d.line((59,826,59+width,826),fill=PALE,width=3)
        d.line((59,820,59,828),fill=PALE,width=2)
        d.line((59+width,820,59+width,828),fill=PALE,width=2)
        d.text((59,788),'20 мм' if ru else '20 mm',font=font(17,'mono'),fill=PALE)
    else:
        # A true longitudinal localizer and three true transverse images at marked planes.
        im.paste(scan('long50',285,377),(48,402))
        planes=[(99,105,111),(123,129,135),(147,153,159)]
        q=min(2,int(p*3));d.text((59,307),'Т1  /  2005',font=font(17,'mono'),fill=MINT)
        for row,opts in enumerate(planes):
            k=opts[q]; y=317+row*176
            # Cross-section pixel spacings are 0.9375 mm × 1.2 mm.
            im.paste(scan(f'cross{k}',235,175),(416,y))
            native_y=round(402+(k-36)*377/209)
            d.line((110,native_y,279,native_y),fill=(91,171,156),width=2)
            d.line((280,native_y,318,native_y), fill=(91,171,156),width=1)
            d.text((327,native_y-12),str(row+1).zfill(2),font=font(16,'mono'),fill=MINT)
            d.text((400,y+68),str(row+1).zfill(2),font=font(16,'mono'),fill=MINT)
        d.line((378,343,378,817),fill=(39,66,66),width=1)
    return im
