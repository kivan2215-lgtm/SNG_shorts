from pathlib import Path
import sys,json
import numpy as np,soundfile as sf
src=Path(sys.argv[1]);x,s=sf.read(src)
items=json.loads(Path(str(src)+'.json').read_text()); b=json.loads(Path('/workspace/yog27v3/ru.json').read_text())
assert len(b[3]['script'])==len(items)
hop=120
e=np.sqrt(np.mean(np.pad(x,(0,(-len(x))%hop)).reshape(-1,hop)**2,axis=1))
# Use one performance throughout, trimming only contiguous room tone.
q=e<.003
runs=np.flatnonzero(np.diff(np.r_[False,q,False].astype('i1'))).reshape(-1,2)
first=max(0,round((items[0][1]-.2)*s));last=min(len(x),round((items[-1][2]+.22)*s))
cuts=[(0,first)] if first else []
for left,right in runs:
 l=max(first,left*hop);r=min(last,right*hop)
 if (r-l)/s<.40:continue
 cuts.append((l+round(s*.112),r-round(s*.118)))
if last<len(x):cuts.append((last,len(x)))
def offset(t):return t-sum(max(0,min(t*s,r)-l) for l,r in cuts)/s
parts=[];prev=0
for l,r in cuts+[(len(x),len(x))]:
 part=x[prev:l].copy();n=min(len(part)//2,72)
 if n:part[:n]*=np.linspace(0,1,n);part[-n:]*=np.linspace(1,0,n)
 parts.append(part);prev=r
y=np.concatenate(parts)
sf.write('ru3.wav',y,s)
times=[max(0.,offset(w[1]-.026)) for w in items];times[0]=0
b[3]['times']=times+[len(y)/s];b[3]['duration']=len(y)/s
Path('ru.json').write_text(json.dumps(b,ensure_ascii=False))
print(src,'seconds',len(y)/s,'join',times[11], 'trim',cuts)
