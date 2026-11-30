"""A comic insert: a dinner group quietly reads the caller's split-the-bill message."""
from functools import lru_cache
from PIL import Image,ImageDraw,ImageFont,ImageOps,ImageFilter
import math
W,H=720,1280
@lru_cache(None)
def ff(size,bold=False):
    name='OpenSans-Bold' if bold else 'OpenSans-Regular'
    return ImageFont.truetype('/usr/share/fonts/truetype/open-sans/'+name+'.ttf',size)
@lru_cache(None)
def back():
    im=ImageOps.fit(Image.open('newart/pizzachat.jpg').convert('RGB'),(W,H),centering=(.45,.5))
    # Darken the dining room so the foreground phone and its story read on a small display.
    im=Image.blend(im,Image.new('RGB',im.size,'#152020'),.43).filter(ImageFilter.GaussianBlur(2))
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((71,158,649,1144),61,fill='#121819',outline='#a6a5a0',width=4)
    d.rounded_rectangle((83,170,637,1132),50,fill='#eae5db')
    d.rounded_rectangle((289,184,431,207),12,fill='#101518')
    d.ellipse((108,245,174,311),fill='#bd7352');d.polygon([(122,259),(159,264),(136,298)],fill='#ffe0a1')
    for x,y in [(134,268),(145,275),(136,284)]:d.ellipse((x-2,y-2,x+2,y+2),fill='#a83425')
    d.text((189,246),'Пицца у меня',font=ff(30,True),fill='#233b3b')
    d.text((189,286),'4 участника',font=ff(19),fill='#647772')
    d.line((84,331,637,331),fill='#c4c9bd',width=2)
    d.rounded_rectangle((112,379,449,474),24,fill='white')
    d.text((133,394),'Макс',font=ff(18,True),fill='#96593f')
    d.text((133,426),'Берём четыре сыра?',font=ff(24),fill='#23393a')
    d.rounded_rectangle((234,506,604,591),24,fill='#cee5ce')
    d.text((270,528),'Да, закажу на всех',font=ff(25),fill='#23393a')
    return im
def frame(t):
    im=back().copy();d=ImageDraw.Draw(im)
    u=min(1,max(0,t/.21));offset=round((1-u)**2*40)
    if u:
        y=633+offset
        d.rounded_rectangle((154,y,604,y+103),23,fill='#9fcbb4')
        d.text((177,y+15),'Ребят, скинемся?',font=ff(34,True),fill='#162b2a')
        d.text((180,y+62),'Вот чек за пиццу.',font=ff(24),fill='#263e3b')
    if t>.32:
        n=min(3,1+int((t-.32)/.17))
        d.text((400,752),f'Прочитали: {n}',font=ff(21),fill='#526963')
        d.ellipse((163,822,211,870),fill='#bf795b');d.text((177,828),'М',font=ff(23,True),fill='white')
        if t<.77:
            for i in range(3):
                y=848-round(4*math.sin(t*21+i))
                d.ellipse((228+14*i,y-3,234+14*i,y+3),fill='#819088')
    return im
