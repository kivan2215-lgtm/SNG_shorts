from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageOps
EXTRAS=('agent','bath','button','report','mapmaker','bow','pairing','menu','timeclock','temp','callback','catch')
@lru_cache(None)
def extra(key):
    idx=EXTRAS.index(key)
    p=Path(__file__).with_name('E.png' if idx<6 else 'F.png')
    idx=idx%6
    with Image.open(p) as sheet:
        w,h=sheet.size; col=idx%3;row=idx//3
        tile=sheet.crop((w*col//3+3,h*row//2+3,w*(col+1)//3-3,h*(row+1)//2-3)).convert('RGB')
    if key=='bow':
        w,h=tile.size
        result=Image.new('RGB',(720,1280),'#c7b38d')
        result.paste(tile.resize((720,720),Image.Resampling.LANCZOS),(0,0))
        face=tile.crop((int(w*.56),int(h*.13),w,int(h*.52)))
        result.paste(ImageOps.fit(face,(720,554),method=Image.Resampling.LANCZOS),(0,726))
        return result
    return ImageOps.fit(tile,(720,1280),method=Image.Resampling.LANCZOS)
