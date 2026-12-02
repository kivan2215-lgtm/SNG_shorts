"""Macro catalogue cutaway. Reveal the chinstrap detail on its spoken cue."""
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import numpy as np
root=Path(__file__).resolve().parent
@lru_cache(1)
def product():
    with Image.open(root/'art/soup.jpg') as src:
        pic=src.convert('RGB');pic=pic.resize((720,round(720*pic.height/pic.width)),Image.Resampling.LANCZOS)
    y=(1280-pic.height)//2-25
    work=Image.new('RGB',(720,1280));work.paste(pic.crop((0,0,720,1)).resize((720,y)),(0,0))
    work.paste(pic,(0,y));end=y+pic.height
    work.paste(pic.crop((0,pic.height-1,720,pic.height)).resize((720,1280-end)),(0,end))
    return work
@lru_cache(1)
def textfont():return ImageFont.truetype('/usr/share/fonts/truetype/open-sans/OpenSans-Semibold.ttf',29)
def soup(t):
    im=product().copy()
    if t<.56:return im
    d=ImageDraw.Draw(im)
    coords=[(360,867),(301,938),(98,938)]
    p=min(1,(t-.56)/.16)
    for i in range(2):
        q=min(1,max(0,2*p-i))
        if q:
            a,b=coords[i:i+2];d.line((a,(round(a[0]+(b[0]-a[0])*q), round(a[1]+(b[1]-a[1])*q))),fill='#152F53',width=3)
    d.ellipse((355,862,365,872),fill='#F0C57E',outline='#142C4C',width=2)
    if t>.71:
        d.text((98,898),'Застёжка',font=textfont(),fill='#1A3151',stroke_width=1,stroke_fill='#DDC8BE')
    return im
