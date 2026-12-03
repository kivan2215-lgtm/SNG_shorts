"""Our piano rendering of the introduction of Joplin's 1896 composition."""
from functools import lru_cache
import numpy as np
B=.43
# Pitch of lower right-hand octave, duration in quarter notes, optional chord.
intro=[(65,1),(64,.5),(62,.5),(61,.5),(58,.5),(57,1),(65,1),
       (64,.5),(62,.5),(61,.5),(58,.5),(57,1),(56,1),
       (57,1),(58,1),(57,1),((69,73,76,81),1),
       ((74,77,81,86),.5),(73,.5),((74,77,81,86),.5),(73,.5),((74,77,81,86),1),(65,1)]
def render(sr):
 total=int((sum(b for _,b in intro)*B+.5)*sr);y=np.zeros(total)
 @lru_cache(None)
 def strike(p,d):
  t=np.arange(int((d*B+.23)*sr))/sr;hz=440*2**((p-69)/12)
  env=(1-np.exp(-600*t))*np.exp(-2.1*t)*np.exp(-np.maximum(0,t-d*B+.055)*15)
  return env*sum(np.sin(2*np.pi*hz*k*(1+.00009*k*k)*t)*v*np.exp(-k*.8*t) for k,v in [(1,1),(2,.40),(3,.20),(4,.12),(6,.05)])
 at=0
 for i,(p,d) in enumerate(intro):
  chord=p if isinstance(p,tuple) else (p,p+12)
  bass=([50,52,53,52,50,None][i-17] if i>=17 else (57 if i==16 else chord[0]-24))
  part=sum(strike(k,d) for k in chord)*.45
  if bass is not None:part+=.32*(strike(bass,d)+strike(bass+12,d))
  j=round(at*B*sr);y[j:j+len(part)]+=part;at+=d
 return y
