"""Portrait edit for Lal Bihari. Scene progress is driven by the language's spoken beats."""
from pathlib import Path
from functools import lru_cache
import math, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT=Path(__file__).resolve().parent
W,H=720,1280
PAPER='#F2E5C4'; INK='#1A312E'; MOSS='#126455'; RED='#AA432D'; PALE='#ABC3AE'; GOLD='#F4C36C'
SER='/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf'
SERB='/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'
SANS='/usr/share/fonts/truetype/open-sans/OpenSans-Semibold.ttf'
BOLD='/usr/share/fonts/truetype/open-sans/OpenSans-Bold.ttf'
COND='/usr/share/fonts/truetype/open-sans/OpenSans-CondBold.ttf'
ITAL='/usr/share/fonts/truetype/open-sans/OpenSans-Italic.ttf'
MONO='/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'
L=Image.Resampling.LANCZOS
def say(ru,a,b):return a if ru else b
def ease(x,a=0,b=1):
    p=min(1,max(0,(x-a)/(b-a)))
    return p*p*(3-2*p)
def lin(x,a=0,b=1):return min(1,max(0,(x-a)/(b-a)))
@lru_cache(200)
def font(size,fam):return ImageFont.truetype(fam,size)
def label(d,xy,text,size,fill,family=SANS,anchor='lt',width=None):
    if width:
        while size>12 and font(size,family).getlength(text)>width:size-=1
    d.text(xy,text,font=font(size,family),fill=fill,anchor=anchor)
@lru_cache(50)
def original(key):
    with Image.open(ROOT/'art'/f'{key}.jpg') as f:return ImageOps.exif_transpose(f).convert('RGB').copy()
@lru_cache(48)
def plate(key):
    # Only the short edges are trimmed. Keep the illustrated face and gestures in the actual frame.
    im=ImageOps.fit(original(key),(W,H),L,centering=(.5,.47))
    return im
@lru_cache(3)
def stock(dark=False):
    y,x=np.mgrid[:H,:W]
    rng=np.random.default_rng(30301)
    grain=rng.normal(0,1.4,(H,W))+.4*np.sin(y*.48)+.38*np.cos(x/19)
    if dark:
        color=np.array([27,60,52]);light=grain+14*np.exp(-((x-185)/515)**2-((y-350)/570)**2)-11*((y-480)/990)**2
    else:
        color=np.array([235,220,184]);light=grain+10*np.exp(-((x-160)/540)**2-((y-350)/550)**2)-14*((y-550)/900)**2
    im=Image.fromarray(np.uint8(np.clip(color+light[:,:,None],0,255)))
    return im
def rule(d,x,y,x1,color):d.line((x,y,x1,y),fill=color,width=2)
def editorial(d,y,title,ru=False,dark=False):
    label(d,(46,y),title,26,PALE if dark else MOSS,BOLD)
    rule(d,46,y+42,674,'#55776A' if dark else '#ADA586')
@lru_cache(2)
def film(name):
    path=ROOT/'studio'/(name+'.mp4')
    if path.exists():
        raw=subprocess.check_output(['ffmpeg','-nostdin','-v','error','-threads','1','-i',str(path),'-filter_threads','1','-f','rawvideo','-pix_fmt','rgb24','-'])
        frames=np.frombuffer(raw,np.uint8).reshape((-1,600,668,3))
        assert len(frames)==43
        return [Image.fromarray(row).resize((720,646),Image.Resampling.BICUBIC) for row in frames]
    paths=sorted((ROOT/'studio'/(name+'_frames')).glob('f*.png'))
    assert len(paths)==43,(name,len(paths))
    return [Image.open(p).convert('RGB').resize((720,646),Image.Resampling.BICUBIC) for p in paths]
def filmframe(name,t):
    ix=round(lin(t)*42)
    return film(name)[ix]
def practical(name,t,ru):
    im=stock(True).copy();d=ImageDraw.Draw(im);clip=name=='paperclip'
    # Unity between the wood tabletop and the surrounding letterpress caption.
    editorial(d,160,say(ru,'Личное дело','Case file') if clip else say(ru,'Земельная книга','Land register'),ru,True)
    if clip:
        top=say(ru,'Приложение','Attachment')
        bottom=say(ru,'Заявитель целиком','The entire applicant')
        unit=say(ru,'1 экз.','1 copy')
        f=ease(t,.05,.86)
    else:
        top=say(ru,'Владелец участка','Owner on record')
        bottom=say(ru,'Лал Бихари','Lal Bihari')
        unit='1976'
        # The stamp hits on the spoken word identifying the status.
        f=float(np.interp(t,[0,.46,.50,.68,1],[0,.30,.415,.66,1]))
    label(d,(46,238),top,55,PAPER,SERB,width=630)
    im.paste(filmframe('clip' if clip else 'land',f),(0,338))
    d=ImageDraw.Draw(im);d.rectangle((0,885,W,993),fill='#1B3D35')
    rule(d,45,900,675,'#779178')
    label(d,(46,922),bottom,34,PAPER,BOLD,width=410)
    if clip:label(d,(674,929),unit,26,GOLD,MONO,'rt')
    else:
        unit=say(ru,'УМЕР','DEAD') if t>=.49 else '1976'
        d.rounded_rectangle((525,913,675,966),radius=4,fill=RED if t>=.49 else '#3E6558')
        label(d,(600,927),unit,27,PAPER,BOLD,'mt')
    return im
@lru_cache(2)
def city(ru):
    im=stock().copy();d=ImageDraw.Draw(im)
    editorial(d,170,say(ru,'Уттар-Прадеш, Индия','Uttar Pradesh, India'),ru)
    label(d,(45,242),say(ru,'Азамгарх','Azamgarh'),71,INK,SERB)
    src=ImageOps.contain(original('archive_station'),(628,473),L)
    x=(W-src.width)//2;y=344
    d.rectangle((x-6,y-6,x+src.width+6,y+src.height+6),fill='#FCF2D8')
    im.paste(src,(x,y));d=ImageDraw.Draw(im)
    label(d,(46,839),say(ru,'Вокзал города в 2010 году','The town’s railway station in 2010'),28,INK,BOLD,width=625)
    label(d,(46,890),'Durgesh angel98 · CC BY-SA 3.0',23,'#565F51')
    return im
@lru_cache(2)
def campaign(ru):
    im=stock(True).copy()
    # Show the candidate addressing a crowd, then the actual destination of his campaign.
    upper=ImageOps.fit(original('candidate'),(W,700),L,centering=(.51,.28))
    im.paste(upper,(0,0));d=ImageDraw.Draw(im)
    d.rectangle((0,653,W,968),fill='#1B3C33')
    old=ImageOps.fit(original('archive_assembly'),(310,197),L)
    im.paste(old,(42,692));d=ImageDraw.Draw(im)
    label(d,(377,705),say(ru,'Парламент','Parliament'),33,PAPER,SERB,width=305)
    label(d,(377,755),say(ru,'Дели, 1926','Delhi, 1926'),26,GOLD,BOLD)
    label(d,(43,903),'National Archives, Government of India · CC0',19,PALE,width=624)
    return im
def signature(t,ru):
    im=stock(True).copy();d=ImageDraw.Draw(im)
    # Vellum, a postal seal and a fountain pen on an office blotter.
    d.polygon([(18,318),(638,276),(704,750),(72,809)],fill='#BD945A',outline='#897048',width=5)
    d.line([(19,319),(348,572),(639,277)],fill='#A67B46',width=4)
    d.polygon([(473,346),(605,337),(614,423),(483,433)],fill='#A44D35')
    d.line([(487,358),(592,352),(599,412),(492,420),(487,358)],fill='#EBD7A4',width=2)
    for j in range(5):
        d.arc((390+j*4,372,535+j*4,439),14,141,fill='#564D3E',width=2)
    d.line((86,474,318,399),fill='#122521',width=19)
    d.line((91,468,312,398),fill='#315B4D',width=5)
    d.polygon([(316,389),(351,384),(322,408)],fill='#DBB665')
    d.line((320,400,342,389),fill='#695332',width=2)
    # A two-layer correspondence detail. Keep the original photograph of the writing surface visible.
    x,y=45,540
    d.polygon([(x+9,y+10),(669,y+3),(675,839),(45,857)],fill='#745735')
    d.polygon([(x,y),(659,y-6),(666,831),(39,847)],fill='#EADFC3',outline='#B0A07E',width=3)
    label(d,(71,578),say(ru,'Обратный адрес','Return address'),29,MOSS,BOLD)
    rule(d,71,631,632,'#C2A77C')
    text=say(ru,'Покойный Лал Бихари','The late Lal Bihari')
    layer=im.copy();ld=ImageDraw.Draw(layer);label(ld,(70,677),text,44,'#303B3A',SERB,width=568)
    edge=70+round(566*ease(t,0,.77));im.paste(layer.crop((68,660,max(69,edge),746)),(68,660));d=ImageDraw.Draw(im)
    end=70+round(350*ease(t,.42,.92))
    if end>70:d.line((70,765,end,759),fill='#325A56',width=2)
    return im
def choice(t,ru):
    im=stock().copy();d=ImageDraw.Draw(im)
    editorial(d,165,say(ru,'Заявление о пенсии','Pension application'),ru)
    label(d,(46,240),say(ru,'Два ответа','Two answers'),61,INK,SERB)
    avatar=ImageOps.fit(original('comparison'),(648,350),L,centering=(.48,.27))
    im.paste(avatar,(36,336));d=ImageDraw.Draw(im)
    for idx,(title,result,color) in enumerate((
        (say(ru,'Жив','Alive'),say(ru,'Исправить запись','Correct the record'),MOSS),
        (say(ru,'Мёртв','Dead'),say(ru,'Пенсия жене','Pension for his wife'),RED))):
        x=37+idx*332;y=702
        active=idx==0 or t>=.51
        d.rounded_rectangle((x,y,x+312,882),radius=9,fill=(color if active else '#D3C9AC'))
        if active:
            label(d,(x+18,y+20),title,43,PAPER,SERB)
            rule(d,x+18,y+88,x+285,'#D0D1AC')
            label(d,(x+18,y+112),result,25,PAPER,BOLD,width=275)
        else:label(d,(x+155,y+51),'?',58,'#9D987D',SER,'mt')
    return im
def ink_card(image,txt,small,ru,phase):
    im=plate(image).copy();d=ImageDraw.Draw(im);dy=round(22*(1-ease(phase,0,.26)))
    d.rounded_rectangle((39,716+dy,677,889+dy),radius=6,fill='#EADFC0',outline='#9E997C',width=3)
    d.line((62,740+dy,62,863+dy),fill=MOSS,width=6)
    label(d,(88,745+dy),small,24,'#516257',BOLD)
    label(d,(86,797+dy),txt,43,INK,SERB,width=548)
    return im
def subscription(t,ru):
    return ink_card('monthly',say(ru,'Каждый месяц','Every month'),say(ru,'Пенсия для вдовы','Widow’s pension'),ru,t)
def roll(t,ru):
    im=stock(True).copy();d=ImageDraw.Draw(im)
    editorial(d,188,say(ru,'Ассоциация мёртвых','Association of Dead People'),ru,True)
    label(d,(46,263),say(ru,'Перекличка','Roll call'),61,PAPER,SERB)
    # Six attendee cards settle on the table one by one. No invented named members.
    for i in range(6):
        p=ease(t,-.22+i*.08,.25+i*.08)
        if not p:continue
        x=53+(i%3)*208;y=421+(i//3)*207+round((1-p)*26)
        d.rounded_rectangle((x+4,y+5,x+195,y+192),8,fill='#172F29')
        d.rounded_rectangle((x,y,x+190,y+185),8,fill=('#E9DDBA' if i%2==0 else '#D5DBBF'))
        fill=('#407361','#586D58','#B4734B')[i%3]
        d.ellipse((x+75,y+30,x+113,y+68),fill=fill)
        d.pieslice((x+47,y+64,x+143,y+145),180,360,fill=fill)
        d.line((x+28,y+135,x+161,y+135),fill='#A3A48D',width=3)
        d.line((x+46,y+151,x+144,y+151),fill='#A3A48D',width=2)
    return im
def restore(t,ru):
    im=plate('restored').copy();d=ImageDraw.Draw(im)
    d.rounded_rectangle((41,691,675,896),9,fill='#EBDDAD',outline='#948965',width=3)
    label(d,(62,718),'1994',52,INK,SERB)
    label(d,(64,797),say(ru,'Запись исправлена','Register corrected'),29,'#526553',BOLD)
    if t>=.49:
        end=round(280*ease(t,.48,.68))
        d.rectangle((358,731,358+end,809),fill=MOSS)
        if end>240:label(d,(495,750),say(ru,'ЖИВ','ALIVE'),37,'#FAEDD1',BOLD,'mt')
    return im
@lru_cache(2)
def press(ru):
    im=stock().copy();d=ImageDraw.Draw(im)
    editorial(d,204,say(ru,'Интервью с Лалом Бихари','An interview with Lal Bihari'),ru)
    label(d,(43,292),'TIME',137,RED,SERB)
    rule(d,48,460,670,INK)
    label(d,(47,492),'Plight of the',55,INK,SER)
    label(d,(47,565),'Living Dead',68,INK,SERB)
    rule(d,48,684,670,'#968C6F')
    label(d,(48,710),'Michael Fathers',33,INK,BOLD)
    label(d,(48,775),say(ru,'19 июля 1999','19 July 1999'),30,MOSS,MONO)
    return im
def years(t,ru):
    im=stock(True).copy();d=ImageDraw.Draw(im)
    editorial(d,193,say(ru,'Запись о смерти','The death entry'),ru,True)
    label(d,(40,293),'18',196,'#ECDCA6',SERB)
    label(d,(48,540),say(ru,'лет на бумаге','years on paper'),49,PAPER,SER)
    x,x1,y=63,651,737
    d.line((x,y,x1,y),fill='#839A84',width=3)
    end=round(x+(x1-x)*ease(t,0,.67));d.line((x,y,end,y),fill=GOLD,width=7)
    for i in range(19):
        a=round(x+i*(x1-x)/18);h=23 if i in (0,18) else 10;d.line((a,y-h,a,y+h),fill=GOLD if a<=end else '#839A84',width=3)
    label(d,(49,792),'1976',31,PALE,MONO)
    label(d,(671,792),'1994',31,PALE,MONO,'rt')
    return im
DYNAMIC={'paperclip','ledger','signature','choice','subscription','roll','restore','years'}
def draw(key,t,ru):
    if key in ('paperclip','ledger'):return practical(key,t,ru)
    if key=='city':return city(ru)
    if key=='candidacy':return campaign(ru)
    if key=='press':return press(ru)
    if key in DYNAMIC:return globals()[key](t,ru)
    return plate(key)
