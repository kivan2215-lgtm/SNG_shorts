"""Position from the Baguio game-two score, before White's 25th. No hypothetical move is recorded here."""
from functools import lru_cache
from PIL import Image,ImageDraw,ImageFont
from visuals import paper,font,txt,ease,sel,fitted
FEN='r2r2k1/6pp/p4p2/1p2n3/8/1P2B2P/P4PP1/R2R2K1'
pieces=dict(zip('KQRBNPkqrbnp','♔♕♖♗♘♙♚♛♜♝♞♟'))
@lru_cache(None)
def base(ru):
    img=paper((30,50,49)).copy();d=ImageDraw.Draw(img)
    txt(d,(58,162),sel(ru,'Партия 2','Game 2'),66,'#ffeab6','display')
    txt(d,(61,264),sel(ru,'Перед 25-м ходом','Before move 25'),29,'#c8d4bc','mono')
    x0,y0,sz=68,385,72
    d.rounded_rectangle((48,365,665,984),10,fill='#1c2728',outline='#ad8a55',width=3)
    for y,row in enumerate(FEN.split('/')):
        pos=0;rowpieces={}
        for char in row:
            if char.isdigit():pos+=int(char)
            else:rowpieces[pos]=char;pos+=1
        for x in range(8):
            xx=x0+x*sz;yy=y0+y*sz;bg='#d4ca9e' if (x+y)%2==0 else '#638276'
            d.rectangle((xx,yy,xx+sz-1,yy+sz-1),fill=bg)
            if x in rowpieces:
                char=rowpieces[x];glyph=pieces[char.lower()]
                d.text((xx+sz/2,yy+sz/2-1),glyph,font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',58),fill='#f7edce' if char.isupper() else '#273033',stroke_width=1,stroke_fill='#263735',anchor='mm')
    return img
def frame(t,ru):
    return base(ru)
def result(t,ru):
    img=fitted('inspection').copy()
    d=ImageDraw.Draw(img,'RGBA')
    left,top=56,658;w=607
    d.rounded_rectangle((left,top,left+w,top+205),15,fill=(28,34,32,235),outline=(224,202,158,200),width=2)
    small=sel(ru,'Подали йогурт','Yogurt was served')
    txt(d,(left+25,top+23),small,31,'#f4e5be','bold')
    d.line((left+528,top+47,left+540,top+58,left+566,top+29),fill='#abd0a7',width=6,joint='curve')
    d.line((left+25,top+91,left+w-25,top+91),fill='#586953',width=2)
    if t>.15:
        txt(d,(left+25,top+111),sel(ru,'Передали подсказку?','Did it signal a move?'),29,'#edd6e2','bold')
        txt(d,(left+25,top+157),sel(ru,'Доказательств нет','No evidence'),21,'#d8ced2','mono')
    return img
