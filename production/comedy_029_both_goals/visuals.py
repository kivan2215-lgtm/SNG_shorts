"""Editorial sports graphics built around the physical, rendered tabletop stadium."""
from functools import lru_cache
from pathlib import Path
import json, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageFilter
ROOT=Path(__file__).resolve().parent
W,H=720,1280
GOLD='#FFCC59';GREEN='#67E2AC';WHITE='#F6ECD5';MUTED='#A6BFBA';INK='#133430'
MONO='/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'
BOLD='/usr/share/fonts/truetype/open-sans/OpenSans-Bold.ttf'
COND='/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf'
SERIF='/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf'
F=Image.Resampling.LANCZOS
def tr(ru,a,b):return a if ru else b
@lru_cache(90)
def ft(n,f=BOLD):return ImageFont.truetype(f,n)
def txt(d,xy,s,n,fill=WHITE,kind=BOLD,anchor='lt'):
    d.text(xy,s,font=ft(n,kind),fill=fill,anchor=anchor,stroke_width=0)
def smooth(t):
    t=max(0,min(1,t));return t*t*(3-2*t)
def sub(t,a,b):return smooth((t-a)/(b-a))
def mix(a,b,t):return tuple(x+(y-x)*t for x,y in zip(a,b))
def centered(d,y,s,n,fill=WHITE,kind=BOLD):txt(d,(W/2,y),s,n,fill,kind,'mt')
def photo(key):
    with Image.open(ROOT/'art'/f'{key}.jpg') as src:return ImageOps.exif_transpose(src).convert('RGB')
@lru_cache(35)
def plate(key):
    im=ImageOps.fit(photo(key),(W,H),method=F,centering=(.50,.43))
    return im
@lru_cache(3)
def stock(name):
    y,x=np.mgrid[:H,:W]
    tex=np.random.default_rng(993).normal(0,1.25,(H,W))+.5*np.sin(y*.43)+.25*np.sin(x*.61)
    if name=='paper':
        color=np.array([236,226,196]);q=tex-17*((x-290)/860)**2-12*((y-470)/940)**2
    else:
        color=np.array([21,52,53]);q=tex+16*np.exp(-((x-35)/405)**2-((y-400)/600)**2)-15*((y-420)/950)**2-7*x/W
    im=Image.fromarray(np.clip(color+q[:,:,None],0,255).astype('uint8'))
    if name=='stadium':
        d=ImageDraw.Draw(im)
        for i in range(-9,27):
            d.line((0,120+i*72,W,120+i*72+168),fill=(28,56,54))
            d.line((0,155+i*72,W,155+i*72-130),fill=(27,53,52))
    return im
def sticker(d,xy,caption,ru=False,tone=GOLD,fs=24):
    x,y=xy;bb=ft(fs).getlength(caption)
    d.rounded_rectangle((x,y,x+bb+32,y+fs+21),9,fill='#132D31')
    txt(d,(x+16,y+9),caption,fs,tone)
@lru_cache(4)
def venue(ru):
    im=stock('paper').copy();d=ImageDraw.Draw(im);pad=47
    txt(d,(pad,175),'27.01.1994',56,INK,COND)
    txt(d,(pad,246),tr(ru,'Отбор Кубка Карибов','Caribbean Cup qualifier'),32,'#485956')
    d.line((pad,300,W-pad,300),fill='#59716B',width=3)
    src=ImageOps.contain(photo('venue'),(642,482),method=F)
    x=(W-src.width)//2;y=339;im.paste(src,(x,y))
    d=ImageDraw.Draw(im);d.line((pad,843,W-pad,843),fill='#8C9483',width=2)
    txt(d,(pad,861),tr(ru,'Стадион Барбадоса в 2022 году','Barbados National Stadium in 2022'),24,INK)
    txt(d,(pad,906),'xrevbc  ·  CC BY-SA 4.0',19,'#617065',MONO)
    return im
@lru_cache(2)
def cmap(ru):
    im=stock('stadium').copy();d=ImageDraw.Draw(im)
    def pos(lon,lat):return ((lon+62.36)*169+8,772-(lat-11.42)*164)
    for lat in [12,13,14]:
        y=pos(-62,lat)[1];d.line((34,y,680,y),fill='#37615D')
        txt(d,(40,y-22),f'{lat}°N',15,'#67918A',MONO)
    for lon in [-62,-61,-60,-59]:
        x=pos(lon,13)[0];d.line((x,245,x,777),fill='#37615D')
    for poly in json.loads((ROOT/'research/islands.json').read_text()):
        pts=[pos(x,y) for x,y in poly['outline']]
        if not pts or max(p[0] for p in pts)<0 or min(p[0] for p in pts)>720:continue
        if max(p[1] for p in pts)<243 or min(p[1] for p in pts)>778:continue
        geom=[(min(2500,max(-2200,x)),min(2700,max(-2300,y))) for x,y in pts]
        d.polygon(geom,fill={'Barbados':'#E5B44C','Grenada':'#77C8A4'}.get(poly['name'],'#77958B'))
    back=stock('stadium');im.paste(back.crop((0,778,W,H)),(0,778));im.paste(back.crop((0,0,W,217)),(0,0))
    a=pos(-59.55,13.17);b=pos(-61.68,12.10)
    for point,word,off,c in [(a,tr(ru,'Барбадос','Barbados'),(-39,-70),GOLD),(b,tr(ru,'Гренада','Grenada'),(27,15),GREEN)]:
        x,y=point;d.ellipse((x-13,y-13,x+13,y+13),outline=c,width=3);d.ellipse((x-4,y-4,x+4,y+4),fill=c)
        txt(d,(x+off[0],y+off[1]),word,35,c)
    d.line((43,799,677,799),fill='#57746D',width=2)
    return im,a,b
def draw_map(t,ru):
    base,a,b=cmap(ru);im=base.copy();d=ImageDraw.Draw(im)
    # Sweep between the two labelled teams without implying a travel route.
    u=sub(t,.05,.62);a=(a[0]-17,a[1]+12);b=(b[0]+16,b[1]-12)
    for k in range(19):
        if k/19>=u:break
        x,y=mix(a,b,k/19);d.ellipse((x-2,y-2,x+2,y+2),fill='#D2C6A3')
    txt(d,(45,835),tr(ru,'Для выхода Барбадосу нужно','Barbados need a winning margin of'),25,MUTED)
    if t>.64:txt(d,(45,879),tr(ru,'+2 мяча','+2 goals'),45,GOLD,COND)
    return im
TABLEBOX=(0,398,720,439)
@lru_cache(1)
def projected():
    co=json.loads((ROOT/'field/projection.json').read_text())
    return {k:np.array((TABLEBOX[0]+x*TABLEBOX[2],TABLEBOX[1]+y*TABLEBOX[3])) for k,(x,y) in co.items()}
def project(x,y,z=0):
    p=projected();v=p['origin']+(p['right']-p['origin'])*x+(p['far']-p['origin'])*y+(p['up']-p['origin'])*z
    return tuple(v)
@lru_cache(1)
def table():
    src=Image.open(ROOT/'field/table.png').convert('RGBA').resize(TABLEBOX[2:],F)
    im=stock('stadium').copy()
    mask=src.getchannel('A');shadow=Image.new('L',(W,H));shadow.paste(mask,(TABLEBOX[0]+4,TABLEBOX[1]+12))
    shadow=shadow.filter(ImageFilter.GaussianBlur(10)).point(lambda n:int(n*.70))
    im.paste('#091B20',(0,0,W,H),shadow);im.paste(src,TABLEBOX[:2],src)
    return im
@lru_cache(60)
def man(team,pose,h,flip):
    atlas=Image.open(ROOT/'field/players.png').convert('RGBA')
    pose=pose%4;box=atlas.crop((pose*200,team*200,(pose+1)*200,(team+1)*200))
    box=box.crop(box.getbbox());w=round(box.width*h/box.height)
    box=box.resize((w,h),F)
    if flip:box=ImageOps.mirror(box)
    return box
def piece(im,x,y,team,pose=0,live=False,flip=False):
    px,py=project(x,y);h=43 if live else 34
    a=man(team,pose,h,flip);d=ImageDraw.Draw(im)
    d.ellipse((px-7,py-2,px+10,py+2),fill='#406C42');im.paste(a,(round(px-a.width/2),round(py-a.height+2)),a)
def ball(d,x,y,r=6):
    d.ellipse((x-r,y-r,x+r,y+r),fill='#FFF2DC',outline='#424F49',width=1)
    d.polygon([(x,y-r*.54),(x+r*.53,y-r*.08),(x+r*.24,y+r*.46),(x-r*.4,y+r*.33),(x-r*.49,y-r*.19)],fill='#263733')
def arrow(d,a,b,u,c,thick=5):
    dx,dy=b[0]-a[0],b[1]-a[1];n=max(1,math.hypot(dx,dy));vx,vy=dx/n,dy/n
    q=mix(a,b,u)
    if u<.016:return
    d.line((a,q),fill='#193F36',width=thick+4);d.line((a,q),fill=c,width=thick)
    if n*u>18:
        p=(q[0]-15*vx,q[1]-15*vy)
        d.polygon([q,(p[0]-6*vy,p[1]+6*vx),(p[0]+6*vy,p[1]-6*vx)],fill=c)
def badge(d,x,y,color,word):
    d.rounded_rectangle((x,y+3,x+15,y+23),radius=4,fill=color)
    txt(d,(x+23,y),word,23,WHITE,COND)
def score_board(d,ru,score,subline):
    x0,y0=48,212
    d.rounded_rectangle((x0,y0,W-x0,397),radius=20,fill='#102C31',outline='#52716A',width=2)
    badge(d,78,251,GOLD,tr(ru,'БАРБАДОС','BARBADOS'));badge(d,483,251,GREEN,tr(ru,'ГРЕНАДА','GRENADA'))
    txt(d,(359,235),score,72,WHITE,COND,'mt')
    d.line((80,329,640,329),fill='#496963',width=2)
    centered(d,350,subline,24,MUTED)
def caption_in(d,ru,main,subtext,col=GOLD):
    centered(d,804,main,34,col,COND)
    if subtext:centered(d,858,subtext,22,WHITE)
def field_frame(key,t,ru):
    im=table().copy();d=ImageDraw.Draw(im)
    score='2 : 2';tag=tr(ru,'Основное время','Regulation time');main='';detail='';tone=GOLD
    if key=='score83':
        score='2 : 1';tag=tr(ru,'83-я минута','83rd minute')
        main=tr(ru,'Барбадосу всё ещё нужен гол','Barbados still need a goal');detail=tr(ru,'Для выхода нужна разница в два мяча','Qualifying margin: two goals')
    elif key=='owngoal':
        score='2 : 2' if t>.53 else '2 : 1';tag=tr(ru,'87-я минута','87th minute')
        main=tr(ru,'Барбадос забивает себе','Barbados score on themselves')
    elif key in ('toleft','toright'):
        left=key=='toleft';score=('2 : 3' if left else '3 : 2') if t>.42 else '2 : 2'
        tag=tr(ru,'Если Гренада забьёт до свистка','If Grenada score before the whistle')
        main=(tr(ru,'В чужие ворота → победа','At the far end → a win') if left else tr(ru,'В свои → поражение в один мяч','Own goal → lose by just one'))
        detail=tr(ru,'Гренада проходит дальше','Grenada still qualify');tone=GREEN
    elif key=='defend':
        main=tr(ru,'Барбадос защищает оба конца','Barbados defend both ends');detail=tr(ru,'До свистка остаются минуты','Minutes left in regulation')
    score_board(d,ru,score,tag)
    active=[];dot=None
    # Far, central and near figures are pasted in physical depth order.
    people=[(.18,.79,0),(.39,.72,0),(.69,.70,1),(.82,.29,1),(.27,.23,0),(.61,.24,1)]
    if key in ('toleft','toright','owngoal'):
        if key=='toleft':aa=(.50,.49);bb=(-.005,.5);team=1
        elif key=='toright':aa=(.50,.49);bb=(1.015,.5);team=1
        else:aa=(.29,.46);bb=(-.015,.50);team=0
        uu=sub(t,.06,.53 if key=='owngoal' else .48)
        pa,pb=project(*aa,.18),project(*bb,.19)
        ateam=GREEN if team else GOLD
        arrow(d,pa,pb,uu,ateam,6)
        # A small arcing pass finishes inside the correct net.
        dot=mix(pa,pb,uu);dot=(dot[0],dot[1]-8*math.sin(uu*math.pi))
        active.append((aa[0]-.02,aa[1]-.015,team,int(t*7)%4,True,bb[0]<aa[0]))
    if key=='defend':
        for j,(a,b) in enumerate([((.31,.56),(.07,.48)),((.72,.57),(.94,.48))]):
            g=sub(t,.03,.60)
            u,v=mix(a,b,g);arrow(d,project(*a),project(*b),g,GOLD,4)
            active.append((u,v,0,int(g*9)%4,True,j==0))
        for x in [.012,.989]:
            px,py=project(x,.50,.06)
            d.arc((px-20,py-9,px+20,py+9),0,360,fill=GOLD,width=2)
    if key=='score83':
        dot=project(.04,.49);active.append((.09,.48,1,2,True,True))
    for o in sorted([(*p,0,False,False) for p in people]+active,key=lambda a:-a[1]):piece(im,*o)
    if dot:ball(ImageDraw.Draw(im),*dot)
    d=ImageDraw.Draw(im)
    if main:caption_in(d,ru,main,detail,tone)
    return im
def report(key,t,ru):
    im=stock('paper').copy();d=ImageDraw.Draw(im);red='#A44230';tone='#56695D'
    x,y=55,250
    d.line((x,y,665,y),fill=INK,width=6)
    txt(d,(x,281),tr(ru,'Акт об автоголе','Own goal incident report'),45,INK,COND)
    txt(d,(x,358),tr(ru,'87-я минута  /  Барбадос','87th minute  /  Barbados'),24,tone,MONO)
    d.line((x,421,665,421),fill=INK,width=2)
    rows=[(tr(ru,'Автор гола','Scored by'),tr(ru,'Мы','Us')),(tr(ru,'Пострадавшие','Injured party'),tr(ru,'Мы','Us')),(tr(ru,'Кому выгодно','Who benefits'),tr(ru,'Тоже мы','Also us'))]
    show=(3 if t>=.64 else 2) if key=='report3' else (2 if t>=.52 else 1)
    for j,(a,b) in enumerate(rows):
        yy=461+j*114
        d.line((x,yy+80,665,yy+80),fill='#A5AA94',width=2)
        txt(d,(x,yy+13),a,27,INK)
        if j<show:
            txt(d,(640,yy+7),b,37,red,COND,'rt')
    if key=='report3' and t>=.64:
        # A small mechanical stamp enters and settles on the baseline.
        yy=824+round(11*(1-sub(t,.64,.91)))
        d.rounded_rectangle((377,yy,661,yy+53),6,outline=red,width=3)
        txt(d,(519,yy+11),tr(ru,'Счёт сходится','Books balanced'),23,red,BOLD,'mt')
    return im
def rotate_runner(t,ru):
    im=table().copy();d=ImageDraw.Draw(im)
    score_board(d,ru,'2 : 2',tr(ru,'Выбор нападающего Гренады','The Grenada striker’s options'))
    cen=project(.5,.5)
    for b in [project(.025,.50),project(.975,.50)]:
        arrow(d,cen,b,sub(t,0,.36),GREEN,6)
    for x in (.14,.86):piece(im,x,.77,0,1)
    piece(im,.50,.48,1,int(t*8),True,t>.45)
    caption_in(ImageDraw.Draw(im),ru,tr(ru,'Гренаде подходят любые ворота','Either end works for Grenada'),' ',GREEN)
    return im
def tally(t,ru):
    im=plate('tallyphoto').copy();d=ImageDraw.Draw(im)
    # Five marks in a chalk tally. Each appears with an actual small stroke.
    d.rounded_rectangle((49,748,362,887),12,fill='#132E30')
    txt(d,(72,768),tr(ru,'Попаданий в сетку','Balls in the net'),23,WHITE)
    now=1+int(sub(t,.02,.65)*4)
    for j in range(min(4,now)):
        xx=82+j*34;d.line((xx,863,xx+6,820),fill=GOLD,width=6)
    if now==5:d.line((73,853,198,827),fill=GOLD,width=6)
    return im
DYNAMIC={'map','report','report3','tally','spin','score83','eliminate','rule','owngoal','toleft','toright','defend','finalscore'}
@lru_cache(1)
def ledger_base():
    im=stock('paper').copy();d=ImageDraw.Draw(im)
    for y in range(303,900,44):d.line((37,y,685,y),fill='#CBCAAC',width=1)
    d.line((103,235,103,900),fill='#CBA78C',width=1)
    return im
def margin(t,ru):
    im=ledger_base().copy();d=ImageDraw.Draw(im)
    txt(d,(53,231),tr(ru,'Цена победы','The price of winning'),47,INK,COND)
    d.line((50,316,666,316),fill=INK,width=4)
    txt(d,(53,368),tr(ru,'На табло','On the board'),30,'#506A5C')
    txt(d,(52,425),'2 – 1',106,INK,COND)
    txt(d,(53,599),tr(ru,'Разница','Goal margin'),30,'#506A5C')
    for j in range(2):
        xx=56+j*147;d.rounded_rectangle((xx,653,xx+124,736),12,outline='#4D7862',width=3)
        if j==0 or t<.12:
            d.rounded_rectangle((xx+6,659,xx+118,730),8,fill='#277052')
            txt(d,(xx+62,671),'+1',44,WHITE,COND,'mt')
        else:txt(d,(xx+62,676),'+1',34,'#958F76',COND,'mt')
    txt(d,(362,673),tr(ru,'Нужно +2','Need +2'),35,INK)
    if t>.30:txt(d,(54,826),tr(ru,'Победа есть. Выхода нет.','Winning. Still going out.'),35,'#9B422E',COND)
    return im
def rule_card(t,ru):
    im=stock('stadium').copy();d=ImageDraw.Draw(im)
    txt(d,(54,267),tr(ru,'Дополнительное время','Extra time'),45,WHITE,COND)
    d.line((54,346,665,346),fill='#6B8D80',width=2)
    centered(d,418,tr(ru,'Первый гол','First goal'),32,MUTED)
    # Tokens pass through a brass scoring gate. One becomes two.
    d.line((91,646,627,646),fill='#548675',width=4)
    for xpos in (327,393):
        d.rounded_rectangle((xpos-9,532,xpos+9,666),7,fill='#CC9354',outline='#FFE2A1',width=2)
    d.rounded_rectangle((310,510,409,542),7,fill='#F2BD62',outline='#FFE6A5',width=2)
    u=(.55*sub(t,.06,.61) if t<.61 else .55+.45*sub(t,.61,.87))
    if u<.55:
        q=u/.55;ball(d,105+254*q,612,24)
    else:
        q=(u-.55)/.45
        ball(d,357+202*q,612-43*q,24);ball(d,357+202*q,612+36*q,24)
    txt(d,(104,689),'1',60,WHITE,COND,'mt')
    if t>=.61:txt(d,(568,689),'2',60,GOLD,COND,'mt')
    if t>=.61:centered(d,805,tr(ru,'Один удар — два гола','One finish, two goals'),40,GOLD,COND)
    centered(d,871,tr(ru,'Первый гол сразу завершает матч','The first goal ends the match'),24,WHITE)
    return im
def result_photo(t,ru):
    im=plate('cheer').copy();d=ImageDraw.Draw(im)
    d.rounded_rectangle((41,656,674,876),17,fill='#112F31',outline='#CEAC63',width=3)
    centered(d,678,tr(ru,'По правилам турнира','Tournament score'),25,MUTED)
    badge(d,65,767,GOLD,tr(ru,'БАРБАДОС','BARBADOS'));badge(d,491,767,GREEN,tr(ru,'ГРЕНАДА','GRENADA'))
    txt(d,(356,734),'4 : 2',72,WHITE,COND,'mt')
    return im
def draw(key,t,ru):
    if key=='venue':return venue(ru)
    if key=='map':return draw_map(t,ru)
    if key=='eliminate':return margin(t,ru)
    if key=='rule':return rule_card(t,ru)
    if key=='finalscore':return result_photo(t,ru)
    if key in ('report','report3'):return report(key,t,ru)
    if key=='tally':return tally(t,ru)
    if key=='spin':return rotate_runner(t,ru)
    if key in DYNAMIC:return field_frame(key,t,ru)
    return plate(key)
