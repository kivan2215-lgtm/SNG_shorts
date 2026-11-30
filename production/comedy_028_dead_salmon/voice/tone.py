from pathlib import Path
import json,sys
import numpy as np,parselmouth as pm
from scipy.io import wavfile
def signature(p):
 sr,x=wavfile.read(p);z=x.astype(float)/32768
 snd=pm.Sound(z,sr);q=snd.to_pitch_ac(time_step=.01,pitch_floor=65,pitch_ceiling=430)
 t=q.xs();f=q.selected_array['frequency'];mask=f>65
 quartiles=[]
 for block in np.array_split(np.flatnonzero(mask),4):quartiles.append(round(float(np.median(f[block])),1))
 ks=[]
 for i in np.arange(.35,len(z)/sr-.34,.10):
  sel=mask&(np.abs(t-i)<.35)
  if sel.sum()>=12:ks.append((i,round(float(np.median(f[sel])),1)))
 stmax=max([abs(12*np.log2(b[1]/a[1])) for a,b in zip(ks,ks[1:]) if b[0]-a[0]<.20],default=0)
 e=20*np.log10(np.sqrt(np.mean(z[np.abs(z)>.014]**2)))
 return {'duration':round(len(z)/sr,3),'f0_quarters':quartiles,'f0_median':round(float(np.median(f[mask])),1),'active_dbfs':round(float(e),2),'max_neighbor_window_jump_st':round(float(stmax),2)}
if __name__=='__main__':
 paths=[Path('/workspace/voice_sample/v4/ref.wav')]+[Path(f'ru{i}.wav') for i in range(6)]
 data={str(p):signature(p) for p in paths}
 Path('proncheck/tone.json').write_text(json.dumps(data,indent=1))
 for k,v in data.items():print(k,v)
