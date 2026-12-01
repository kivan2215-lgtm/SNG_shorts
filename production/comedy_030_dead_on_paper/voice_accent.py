"""Transfer local accent cues without using the reference speaker's timbre.
Run after anchors.py and before punctuate.py. Writes separate WAVs/landmarks.
"""
from pathlib import Path
import argparse,json,re,copy
import numpy as np
from scipy.integrate import cumulative_trapezoid
from scipy.ndimage import uniform_filter1d
from scipy.io import wavfile
import parselmouth as pm
from parselmouth.praat import call

ROOT=Path(__file__).resolve().parent
VOWELS=set('аеёиоуыэюя')
def clean(s):return ''.join(re.findall('[а-яё]+',s.lower()))
def envelope(t,c,w):
 return np.exp(-.5*((t-c)/w)**2)
def features(x,sr):
 snd=pm.Sound(x,sr);p=snd.to_pitch(time_step=.005,pitch_floor=65,pitch_ceiling=480)
 times=p.xs()
 f=p.selected_array['frequency'];env=np.sqrt(np.maximum(0,uniform_filter1d(x*x,int(sr*.019))))
 return times,f,env
def find_nuclei(term,letters,x,sr):
 ts,f,env=features(x,sr);a=np.asarray(letters);nucs=[]
 for j,ch in enumerate(term):
  if ch not in VOWELS:continue
  cc=a[j]
  prev=a[j-1] if j else cc-.10
  nextc=a[j+1] if j+1<len(a) else cc+.10
  lo=max(.001,cc-.065,cc-(cc-prev)*.65)
  hi=min((len(x)-1)/sr,cc+.07,cc+(nextc-cc)*.72)
  if hi<=lo:lo=max(0,cc-.018);hi=min((len(x)-1)/sr,cc+.018)
  candidates=np.linspace(lo,hi,31)
  eng=np.interp(candidates,np.arange(len(x))/sr,env)
  # Prefer a periodic energetic nucleus, with a bias toward the forced letter alignment.
  hz=np.interp(candidates,ts,f)
  score=eng*(.78+.22*(hz>65))*np.exp(-.5*((candidates-cc)/.035)**2)
  center=candidates[np.argmax(score)]
  width=np.clip(.26*(nextc-prev),.026,.052)
  use=(ts>center-width)&(ts<center+width)&(f>60)
  f0=np.median(f[use]) if use.any() else 0.
  level=20*np.log10(max(.0001,np.mean(env[int(sr*max(0,center-width*.70)):max(1,int(sr*min(len(x)/sr,center+width*.70)))])))
  nucs.append(dict(ch=ch,j=j,c=center,w=width,hz=float(f0),db=float(level),vlen=.5*(nextc-prev)))
 return nucs
def prominence(n,target):
 others=[p for p in n if p['j']!=target];focus=next(p for p in n if p['j']==target)
 if not others:return np.zeros(3)
 db=focus['db']-max(p['db'] for p in others)
 hz=[p['hz'] for p in others if p['hz']>60]
 pitch=12*np.log2(focus['hz']/max(hz)) if focus['hz']>60 and hz else 0.
 dur=np.log2(max(.007,focus['vlen'])/max(.007,max(p['vlen'] for p in others)))
 return np.array([db,pitch,dur])
def wav(path):
 rate,x=wavfile.read(path)
 if x.dtype!=np.int16:raise ValueError(f'{path}: expected signed 16-bit WAV')
 return rate,x.astype(float)/32768
def shift_anchors(row,fn):
 for a in row:
  if a:
   a['letters']=[float(fn(t)) for t in a['letters']]
   a['first']=a['letters'][0];a['last']=a['letters'][-1]
def quiet_gap(x,sr,row,j,k):
 lo,hi=round(row[j]['last']*sr),round(row[k]['first']*sr)
 if hi<=lo:return 0.
 z=x[lo:hi];e=np.sqrt(np.maximum(0,uniform_filter1d(z*z,max(3,round(.008*sr)))))
 pairs=np.flatnonzero(np.diff(np.r_[False,e<.0065,False].astype(int))).reshape(-1,2)
 return max((r-l for l,r in pairs),default=0)/sr

def join_clitic(x,sr,row,j,k):
 # Only remove true low-energy gaps; never shorten a voiced consonant or the onset of ж.
 a=row[j]['last'];b=row[k]['first']
 lo,hi=round(a*sr),round(b*sr)
 if hi-lo<.075*sr:return x,0.
 z=x[lo:hi];e=np.sqrt(np.maximum(0,uniform_filter1d(z*z,max(3,int(.008*sr)))))
 pairs=np.flatnonzero(np.diff(np.r_[False,e<.0065,False].astype(int))).reshape(-1,2)
 if not len(pairs):return x,0.
 l,r=max(pairs,key=lambda pair:pair[1]-pair[0]);n=r-l
 if n<.065*sr:return x,0.
 keep=round(.020*sr);del_n=n-keep;start=lo+l+keep//2
 fade=int(.004*sr);fade=min(fade,start,len(x)-start-del_n)
 left=x[:start].copy()
 if fade:
  a0=np.linspace(0,1,fade)
  left[-fade:]=left[-fade:]*(1-a0)+x[start+del_n-fade:start+del_n]*a0
 x=np.r_[left,x[start+del_n:]]
 shift_anchors(row,lambda tt:tt-max(0,min(tt-start/sr,del_n/sr)))
 return x,del_n/sr
def accent(x,sr,word,letters,left,right,ref,force):
 # All coordinates passed to this function refer to the current dry block.
 start=max(0,round((left-.09)*sr));end=min(len(x),round((right+.10)*sr))
 part=x[start:end].copy();off=start/sr
 A=np.array(letters)-off;lo=max(.005,left-off);hi=min(len(part)/sr-.005,right-off)
 if not (len(part)>.15*sr and hi>lo):return x,lambda z:z,{'skipped':'short'}
 n=find_nuclei(word,A,part,sr);peak=ref['stressed'];actual=prominence(n,peak)
 expected=np.asarray(ref['prom'])
 if len(n)<2:return x,lambda z:z,{'skipped':'one vowel'}
 # The guide's pitch is centred on the speaker, then limited; its formants/spectrum never enter the output.
 want_db=np.clip(expected[0],.9,3.6)
 want_st=np.clip(expected[1],-.35,2.6)
 energy_def=max(0.,want_db-actual[0])
 tone_def=max(0.,want_st-actual[1])
 duration_def=max(0.,np.clip(expected[2],0,.65)-actual[2])
 if not force and not ((energy_def>4.0 and tone_def>2.5) or (duration_def>.65 and energy_def>3.0)):return x,lambda z:z,{'skipped':'already prominent','contrast':actual.tolist()}
 main=next(p for p in n if p['j']==peak)
 # Acoustic stress is carried by duration and energy as well as pitch. Modest guides keep the phrase conversational.
 boost=np.clip(.16+.34*energy_def,.16,2.3)
 pitch_up=np.clip(.14+.28*tone_def,.14,1.45)
 pitch_dn=np.clip(.13+.10*tone_def,.13,.64)
 extra_len=np.clip(.045+.012*energy_def+(.65 if force else .28)*duration_def,.045,.43 if force else .28)
 if not force:boost*=.8;pitch_up*=.8;extra_len*=.8
 if force=='gentle':
  # Let the in-character timing carry most of the stress.
  boost*=.82;pitch_up*=.42;pitch_dn*=.42;extra_len*=.90
 other=[p for p in n if p!=main]
 dur=len(part)/sr;grid=np.linspace(0,dur,max(3,round(dur/.002)+1))
 # A fixed integral preserves phrase endpoints, and PSOLA preserves the original glottal timbre.
 target_weight=envelope(grid,main['c'],main['w']*1.15)
 peak_other_db=max(p['db'] for p in other)
 other_weight=sum((.33+.67*10**((p['db']-peak_other_db)/20))*envelope(grid,p['c'],p['w']*1.15) for p in other)
 window=np.clip((grid-lo)/.018,0,1)*np.clip((hi-grid)/.020,0,1)
 target_weight*=window;other_weight*=window
 if other_weight.sum()<.001 or target_weight.sum()<.001:return x,lambda z:z,{'skipped':'narrow'}
 scale=target_weight.sum()/other_weight.sum()
 extra_len=min(extra_len,(.32 if force else .21)/max(scale,.65))
 stretch=1+extra_len*(target_weight-scale*other_weight)
 warped=np.r_[0,cumulative_trapezoid(stretch,grid)];warped*=dur/warped[-1]
 snd=pm.Sound(part,sr);man=call(snd,'To Manipulation',.005,65,480)
 pt=call(man,'Extract pitch tier');cnt=call(pt,'Get number of points')
 if not cnt:return x,lambda z:z,{'skipped':'unvoiced'}
 pts=[(call(pt,'Get time from index',i+1),call(pt,'Get value at index',i+1)) for i in range(cnt)]
 call(pt,'Remove points between',0,dur)
 for t,freq in pts:
  u=np.interp(t,grid,target_weight);v=np.interp(t,grid,other_weight)
  delta=pitch_up*u-pitch_dn*v
  call(pt,'Add point',t,freq*2**(delta/12))
 call([pt,man],'Replace pitch tier')
 tier=call('Create DurationTier','accent',0,dur)
 for t,val in zip(grid[::3],stretch[::3]):call(tier,'Add point',float(t),float(val))
 if (len(grid)-1)%3:call(tier,'Add point',dur,1.)
 call([tier,man],'Replace duration tier')
 y=call(man,'Get resynthesis (overlap-add)').values[0]
 if abs(len(y)-len(part))>sr*.010:raise ValueError(f'Duration conservation failed: {word} {len(part)} {len(y)}')
 if len(y)<len(part):y=np.pad(y,(0,len(part)-len(y)),mode='edge')
 y=y[:len(part)]
 t=np.arange(len(part))/sr;u=np.interp(t,warped,target_weight);v=np.interp(t,warped,other_weight)
 y*=10**((boost*u-.40*boost*v)/20)
 # Resynthesise only the vocal syllables. The input outside the two feathered word boundaries remains bit-exact.
 blend=np.clip((t-(lo-.032))/.033,0,1)*np.clip(((hi+.036)-t)/.036,0,1)
 blend=blend*blend*(3-2*blend)
 x[start:end]=part*(1-blend)+y*blend
 def reloc(z):return off+np.interp(z-off,grid,warped) if off<=z<=off+dur else z
 after=find_nuclei(word,[reloc(z)-off for z in letters],x[start:end],sr)
 return x,reloc,{'before_db_st':np.round(actual[:2],2).tolist(),'after_db_st':np.round(prominence(after,peak)[:2],2).tolist(),'guide_db_st':np.round(expected[:2],2).tolist(),'duration_ratio_before_after_guide':np.round(2**np.array([actual[2],prominence(after,peak)[2],expected[2]]),2).tolist(),'duration_scale':round(float(stretch.max()),3),'relative_gain_db':round(float(boost),2),'target_hz_change_st':round(float(pitch_up),2)}
def formant_accent(x,sr,word,letters):
 # In a phrase-final surname, pitch can fall through a genuinely stressed /oy/.
 # Preserve that cadence, use small time-local resonance changes to distinguish the
 # reduced first vowel and rounded second one without changing the speaker.
 from scipy.signal import sosfiltfilt
 start=max(0,round((letters[0]-.12)*sr));end=min(len(x),round((letters[-1]+.13)*sr))
 part=x[start:end].copy();off=start/sr
 nuclei=find_nuclei(word,np.asarray(letters)-off,part,sr)
 t=np.arange(len(part))/sr
 for n,peaks in zip(nuclei,[((790,-2.2),(1190,2.0),(550,1.1)),((1540,-2.6),(1040,2.5),(480,1.0))]):
  y=part.copy()
  for hz,gain in peaks:
   a=10**(gain/80);w=2*np.pi*hz/sr;alpha=np.sin(w)/(2*2.3)
   b0,b1,b2=1+alpha*a,-2*np.cos(w),1-alpha*a
   a0,a1,a2=1+alpha/a,-2*np.cos(w),1-alpha/a
   y=sosfiltfilt([[b0/a0,b1/a0,b2/a0,1,a1/a0,a2/a0]],y)
  weight=envelope(t,n['c'],max(.023,min(.045,n['w'])))
  part+=weight*(y-part)
 x[start:end]=part
 return x
def main():
 parser=argparse.ArgumentParser()
 parser.add_argument('--project',type=Path,default=ROOT);parser.add_argument('--output',type=Path,default=ROOT/'stress_fixed')
 parser.add_argument('--include',default='',help='Comma-separated extra stressed words, only where corroborated by audit.')
 parser.add_argument('--at',action='append',default=[],metavar='BLOCK:WORD',help='Additional zero-based token position, may be repeated.')
 args=parser.parse_args();src=args.project;dest=args.output;dest.mkdir(parents=True,exist_ok=True)
 flags=ROOT/'proncheck/targeted_accents.json'
 focused=set(tuple(x) for x in json.loads(flags.read_text())) if flags.is_file() else set()
 focused.update(tuple(map(int,p.split(':'))) for p in args.at)
 gf=ROOT/'proncheck/gentle_accents.json';gentle=set(tuple(z) for z in json.loads(gf.read_text())) if gf.exists() else set()
 refs=json.loads((ROOT/'stress_work/guides.json').read_text());rows=json.loads((src/'anchors.json').read_text())
 report=[]
 targets=set(refs)
 for word,r in refs.items():
  rate,sound=wav(ROOT/'stress_work'/r['file'])
  ns=find_nuclei(word,r['letters'],sound,rate)
  r['prom']=prominence(ns,r['stressed']).tolist()
 for i,row in enumerate(rows):
  sr,x=wav(src/'dry'/f'ru{i}.wav')
  for j,it in enumerate(row):
   if not it:continue
   w=clean(it['word'])
   if w not in targets:continue
   group=w;k=j;gap=0;join=None
   letters=row[j]['letters']+(row[k]['letters'] if k!=j else [])
   bef=next((v['last'] for v in row[:j][::-1] if v),0.)
   aft=next((v['first'] for v in row[k+1:] if v),len(x)/sr)
   left=max(0.,letters[0]-.065,.5*(bef+letters[0]));right=min(len(x)/sr,letters[-1]+.085,.5*(aft+letters[-1]))
   x,reloc,info=accent(x,sr,group,letters,left,right,refs[w],'gentle' if (i,j) in gentle else (i,j) in focused)
   shift_anchors(row,reloc)
   if (i,j) in focused and w=='корчной':x=formant_accent(x,sr,w,row[j]['letters'])
   if join:info.update(boundary_quiet_ms_before=round(1000*prev_gap),boundary_quiet_ms_after=round(1000*quiet_gap(x,sr,row,*join)))
   report.append({'block':i,'word':it['word'],'index':j,'targeted':(i,j) in focused,'silence_trim_ms':round(gap*1000),**info})
  wavfile.write(dest/f'ru{i}.wav',sr,np.round(np.clip(x,-1,32767/32768)*32768).astype('int16'))
 (dest/'anchors.json').write_text(json.dumps(rows,ensure_ascii=False))
 (dest/'accent_report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
 for r in report:print(r)
if __name__=='__main__':main()
