"""Select performances and splice only at coherent grammatical boundaries when requested."""
from pathlib import Path
import json
import numpy as np
import soundfile as sf
from scipy.ndimage import uniform_filter1d
root=Path(__file__).resolve().parents[1]
sel=json.loads((root/'voice/selection.json').read_text()) if (root/'voice/selection.json').exists() else {}
grades=json.loads((root/'proncheck/takes_grade.json').read_text())
def take(item):
    name=item['src'];x,sr=sf.read(root/'takes'/name,dtype='float32');assert sr==24000
    if 'words' not in item:return x
    a=grades[name]['positions'];st,en=item['words']
    def boundary(j,start):
        if j==0:return 0
        if j>=len(a):return len(x)
        left=max(0,round(a[j-1][-1]*sr));right=min(len(x),round(a[j][0]*sr))
        env=np.sqrt(np.maximum(0,uniform_filter1d(x*x,round(.009*sr))))[left:right]
        rr=np.flatnonzero(np.diff(np.r_[False,env<.006,False].astype(int))).reshape(-1,2)
        if len(rr):
            l,r=max(rr,key=lambda p:p[1]-p[0]);n=r-l
            return left+(max(l,r-round(.024*sr)) if start else min(r,l+round(.040*sr)))
        return left+int(np.argmin(env)) if len(env) else left
    y=x[boundary(st,True):boundary(en,False)].copy();n=min(80,len(y));y[:n]*=np.linspace(0,1,n);y[-n:]*=np.linspace(1,0,n)
    return y
def remove_dead_air(x):
    sr=24000
    env=np.sqrt(np.maximum(0,uniform_filter1d(x*x,round(.012*sr))))
    runs=np.flatnonzero(np.diff(np.r_[False,env<.006,False].astype(int))).reshape(-1,2)
    cuts=[]
    for l,r in runs:
        if r-l<.90*sr:continue
        left=l+round(.105*sr);right=r-round(.105*sr)
        if l==0:left=0;right=r-round(.035*sr)
        if r==len(x):left=l+round(.095*sr);right=r
        cuts.append((left,right))
    a=0;parts=[]
    for l,r in cuts:
        y=x[a:l].copy();n=min(60,len(y))
        if n:y[-n:]*=np.linspace(1,0,n)
        n=min(60,len(x)-r)
        if n:x[r:r+n]*=np.linspace(0,1,n)
        parts.append(y);a=r
    return np.concatenate(parts+[x[a:]]) if cuts else x
for i in range(6):
    spec=sel.get(str(i),[{'src':f'b{i}.wav'}])
    if any(not (root/'takes'/t['src']).is_file() for t in spec):continue
    xs=[]
    for item in spec:
        if xs:xs.append(np.zeros(round(.04*24000),np.float32))
        xs.append(remove_dead_air(take(item)))
    p=root/f'dry/ru{i}.part.wav';sf.write(p,np.concatenate(xs),24000);p.replace(root/f'dry/ru{i}.wav')
