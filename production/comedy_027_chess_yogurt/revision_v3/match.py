from measure import *
from parselmouth.praat import call
base=Path('/workspace/yog27v2')
b=json.loads((base/'ru.json').read_text())
old,sr=sf.read(base/'ru3.wav')
x,sr1=sf.read('natural.wav');assert sr==sr1
words=json.loads(Path('natural.words.json').read_text())
# Leave the consonants in place and reduce three out-of-character silent intervals.
intervals=[(1.57,3.574),(5.50,9.16),(9.53,10.55)]
sil=[.115,.065,0.]
parts=[];loc=[];now=5.132
for (l,r),gap in zip(intervals,sil):
 part=x[round(l*sr):round(r*sr)].copy()
 n=round(sr*.007);part[:n]*=np.linspace(0,1,n);part[-n:]*=np.linspace(1,0,n)
 loc.extend(now+on-l-.021 for _,on,_ in words if l<=on<r)
 parts.extend([part,np.zeros(round(sr*gap))]);now+=(len(part)+round(sr*gap))/sr
assert len(loc)==13
patch=np.concatenate(parts);before=old[:round(5.132*sr)]
m1=metrics(before,sr); m2=metrics(patch,sr)
s=pm.Sound(patch,sr)
s=call(s,'Change gender',65,450,1.,m1[1],1.,1.)
patch=s.values[0][:len(patch)]
patch*=10**((m1[-1]-metrics(patch,sr)[-1])/20)
final=np.r_[before,patch];sf.write('ru3.wav',final,sr)
b[3]['times']=b[3]['times'][:11]+loc+[len(final)/sr];b[3]['duration']=len(final)/sr
Path('ru.json').write_text(json.dumps(b,ensure_ascii=False))
print('Pitch and active rms before splice:',m1[[1,-1]],'old line:',metrics(old[round(5.15*sr):],sr)[[1,-1]],'replacement:',metrics(patch,sr)[[1,-1]],'duration',len(final)/sr)
