from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageOps

sheets = {
    'G': ('form','plumber','fork','carpet','invoice_desk','release'),
    'H': ('phone','sofa','rating','booking','drillbrief','specimen'),
}
positions={'release':.45,'sofa':.54,'carpet':.51}
plate_keys={key:(s,i) for s,names in sheets.items() for i,key in enumerate(names)}

@lru_cache(None)
def revision_plate(key):
    sheet,index=plate_keys[key]
    with Image.open(Path(__file__).with_name(sheet+'.png')) as im:
        w,h=im.size; x,y=index%3,index//3
        tile=im.crop((x*w//3+4,y*h//2+4,(x+1)*w//3-4,(y+1)*h//2-4)).convert('RGB')
    return ImageOps.fit(tile,(720,1280),Image.Resampling.LANCZOS,centering=(positions.get(key,.5),.5))
