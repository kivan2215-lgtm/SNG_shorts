"""Refresh only the approved final narrator block; keep other output samples verbatim."""
from pathlib import Path
import os,json,subprocess,sys,shutil,hashlib
from scipy.io import wavfile
from stress_correct import ROOT,quiet_gap
def dump(p,data):
 tmp=p.with_suffix('.fresh');tmp.write_text(json.dumps(data,ensure_ascii=False,indent=1));tmp.replace(p)
def update(p,f):
 orig=json.loads(p.read_text());f(orig);dump(p,orig)
def main():
 work=ROOT/'stress_work'/'final_u';work.mkdir(parents=True,exist_ok=True)
 old=ROOT/'stress_render'/'ru6.wav'
 if not (work/'previous.wav').exists():shutil.copy2(old,work/'previous.wav')
 for name in ['ru.txt','anchors.json','stress.txt','punctuate.py']:shutil.copy2(ROOT/name,work/name)
 if not (work/'dry').exists():(work/'dry').symlink_to(ROOT/'dry',target_is_directory=True)
 tmp=work/'new';tmp.mkdir(exist_ok=True)
 subprocess.run([sys.executable,str(ROOT/'stress_correct.py'),'--project',str(work),'--output',str(tmp),'--at','3:3','--at','3:11','--at','4:7','--at','5:5','--at','5:14'],check=True,stdout=(work/'correction.log').open('w'))
 fixed=ROOT/'stress_fixed';render=ROOT/'stress_render'
 a=json.loads((tmp/'anchors.json').read_text())[6]
 r=next(r for r in json.loads((tmp/'accent_report.json').read_text()) if r['block']==6)
 shutil.copy2(tmp/'ru6.wav',fixed/'ru6.wav')
 update(fixed/'anchors.json',lambda data:data.__setitem__(6,a))
 def replace_report(data):data[:]=[it for it in data if it['block']!=6]+[r]
 update(fixed/'accent_report.json',replace_report)
 # stage punctuate.py in a different directory to avoid touching existing complete blocks
 stage=work/'punctuated';stage.mkdir(exist_ok=True)
 if not (stage/'dry').exists():(stage/'dry').symlink_to(fixed,target_is_directory=True)
 import re
 done={re.sub('[^а-яё]','',it['word'].lower()) for it in json.loads((fixed/'accent_report.json').read_text()) if 'skipped' not in it}
 (stage/'stress.txt').write_text(' '.join(w for w in (ROOT/'stress.txt').read_text().split() if w.lower() not in done))
 shutil.copy2(fixed/'anchors.json',stage/'anchors.json')
 for name in ['ru.txt','punctuate.py']:shutil.copy2(ROOT/name,stage/name)
 subprocess.run([sys.executable,'punctuate.py'],cwd=stage,check=True,stdout=(work/'punctuate.log').open('w'))
 # Import just the re-timed word into the approved punctuated take. Re-selecting
 # pauses for all the other sentences can shift its end by milliseconds.
 import numpy as np
 before_sr,before=wavfile.read(work/'previous.wav');sr,dry=wavfile.read(fixed/'ru6.wav')
 if before_sr!=sr:raise ValueError('sample rates differ')
 finalrow=json.loads((render/'ru.json').read_text())[6]
 diff=finalrow['times'][7]+.03-a[7]['first']
 l=round(max(a[7]['last']+.008,a[8]['first']-.075)*sr)
 h=round(min(a[8]['last']+.050,a[9]['first']-.055)*sr)
 destl=l+round(diff*sr);desth=destl+h-l
 x=before.copy();span=before[destl:desth].astype(float);new=dry[l:h].astype(float)
 # Exact insertion from the dry V4 stem, with a 13 ms cosine-edge crossfade.
 f=round(sr*.013);weight=np.ones(len(span));edge=.5-.5*np.cos(np.linspace(0,np.pi,f))
 weight[:f]=edge;weight[-f:]=edge[::-1]
 x[destl:desth]=np.rint(span*(1-weight)+new*weight).astype(np.int16)
 wavfile.write(old,sr,x)
 print('before/after length',len(before),len(x),'samples',sr,'edit',destl,desth)
 shutil.copy2(fixed/'anchors.json',render/'anchors.json')
 subprocess.run([sys.executable,str(ROOT/'stress_timecodes.py')],cwd=ROOT,check=True)
 pair=json.loads(json.dumps(a[7:9]))
 for k in (0,1):
  diff=finalrow['times'][7+k]+.03-pair[k]['first']
  pair[k]['letters']=[v+diff for v in pair[k]['letters']]
  pair[k]['first']=pair[k]['letters'][0];pair[k]['last']=pair[k]['letters'][-1]
 import numpy as np
 z=x.astype(float)/32768
 def change_qc(data):
  hit=next(it for it in data if it['block']==6);hit.update(max_subthreshold_ms=round(quiet_gap(z,sr,pair,0,1)*1000,2),clipped_samples=int(np.count_nonzero(abs(z)>=1-1/32768)))
 update(render/'boundary_qc.json',change_qc)
 print(r)
 print(hashlib.sha256(old.read_bytes()).hexdigest())
if __name__=='__main__':main()
