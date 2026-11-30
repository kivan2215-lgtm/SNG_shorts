from pathlib import Path
from PIL import Image,ImageDraw
import sys,json,hashlib,statistics,time
import numpy as np
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent));import motion
keys=['scan','voxels','correction','prize','signal','null']
times=[0,.33,.63,1.]
g=Image.new('RGB',(4*180,6*320));ge=Image.new('RGB',(4*180,6*320));rr={}
for j,lang in enumerate([True,False]):
 sheet=g if lang else ge
 for n,key in enumerate(keys):
  frames=[]
  for i,t in enumerate(times):
   im=motion.frame(key,t,lang);assert im.mode=='RGB'and im.size==(720,1280)
   a=np.array(im.resize((90,160)),dtype='int16');frames.append(a);sheet.paste(im.resize((180,320),Image.Resampling.LANCZOS),(180*i,320*n))
  dif=np.abs(np.diff(np.stack(frames),axis=0)).max(-1);rr['%s_%s'%(key,'ru'if lang else'en')]={'largest_pixel_change_lower_quarter':int(dif[:,120:,:].max())}
 sheet.save(P/('contact_'+('ru'if lang else'en')+'.jpg'),quality=93)
(P/'qa.json').write_text(json.dumps(rr,indent=1))
