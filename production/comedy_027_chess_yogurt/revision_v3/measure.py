import sys,json
sys.path.insert(0,'deps')
import parselmouth as pm,numpy as np,soundfile as sf
from pathlib import Path
def metrics(x,sr):
 s=pm.Sound(x,sr);p=s.to_pitch_ac(time_step=.01,pitch_floor=62,pitch_ceiling=460)
 f=p.selected_array['frequency']; q=f>0
 form=s.to_formant_burg(maximum_formant=5300)
 F=np.array([[form.get_value_at_time(i,t) for i in (1,2,3,4)] for t in p.xs()[q]])
 return np.round(np.r_[np.percentile(f[q],[20,50,80]),np.nanmedian(F,axis=0),20*np.log10(np.sqrt(np.mean(x[x*x>.00035]**2)))],1)
if __name__=='__main__':
 root=Path('/workspace/yog27v2')
 for i in range(6):
  x,sr=sf.read(root/f'ru{i}.wav')
  seg=[0,5.24, len(x)/sr] if i==3 else [0,len(x)/sr]
  if i==4:seg=[0,8,15.63,len(x)/sr]
  for l,r in zip(seg,seg[1:]):print(i,l,r,metrics(x[int(l*sr):int(r*sr)],sr))
 for f in Path('.').glob('retake*.wav'):
  x,sr=sf.read(f);print(f,metrics(x,sr))
