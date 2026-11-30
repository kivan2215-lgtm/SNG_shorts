"""Mild bilateral cleanup of low-sample path-traced plates; preserve scale detail and edges."""
import numpy as np
from PIL import Image
from pathlib import Path
P=Path(__file__).resolve().parent
for name in ['base','fish','front','award']:
 is_rgb=name in ('base','award');ext='jpg' if is_rgb else 'png'
 im=Image.open(P/f'{name}.{ext}');arr=np.asarray(im.convert('RGB'),dtype='float32')
 a=np.pad(arr,((2,2),(2,2),(0,0)),mode='edge');v=arr.copy();den=np.ones(arr.shape[:2],dtype=np.float32)
 for y in range(-2,3):
  for x in range(-2,3):
   if x==0 and y==0:continue
   s=a[y+2:y+2+im.height,x+2:x+2+im.width]
   w=np.exp(-((s-arr)**2).sum(axis=2)/(2*39**2)-(x*x+y*y)/(2*1.44**2))
   v+=s*w[:,:,None];den+=w
 img=Image.fromarray(np.uint8(np.clip(.18*arr+.82*v/den[:,:,None],0,255)))
 if not is_rgb:img.putalpha(im.getchannel('A'))
 img.save(P/f'{name}_final.{ext}',**({'quality':94}if is_rgb else{}))
