"""Shorten only genuinely silent intervals. Preserve acting and natural stops."""
import json, re
from pathlib import Path
import numpy as np
from scipy.io import wavfile
from scipy.ndimage import uniform_filter1d

source=Path('stress_fixed')
anchors=json.loads((source/'anchors.json').read_text())
blocks=[]
reports=[]
for i,(text,words) in enumerate(zip(Path('ru.txt').read_text().strip().split('\n\n'),anchors)):
    if i==5:
        # This block's approved words and performance were not revised.
        import shutil
        old=Path('/workspace/yog27')
        temp=Path(f'ru{i}.part.wav');shutil.copyfile(old/f'ru{i}.wav',temp);temp.replace(f'ru{i}.wav')
        blocks.append(json.loads((old/'ru.json').read_text())[i])
        reports.append(json.loads((old/'proncheck/pauses.json').read_text())[i])
        continue
    sr,raw=wavfile.read(source/f'ru{i}.wav')
    x=raw.astype(float)/32768.
    envelope=np.sqrt(np.maximum(0,uniform_filter1d(x*x,round(.012*sr))))
    quiet=envelope<.0032
    runs=np.flatnonzero(np.diff(np.r_[False,quiet,False].astype(int))).reshape(-1,2)
    cuts=[]
    for l,r in runs:
        if l==0 and r>.12*sr:
            cuts.append((0,r-round(.045*sr)))
        elif r==len(x) and r-l>.20*sr:
            cuts.append((l+round(.090*sr),r))
        elif r-l>.470*sr:
            previous=next((w for w in reversed(words) if w and w['last']<r/sr),None)
            end=previous['word'].endswith(('.', '!', '?')) if previous else False
            keep=round((.266 if end else .182)*sr)
            # Preserve all speech reverb, breaths, and attacks at both ends.
            cuts.append((l+keep//2,r-(keep-keep//2)))
    # A parenthetic swear should carry on the same breath as the preceding noun.
    # Trim room tone only inside this particular word-to-word boundary.
    def key(word):return ''.join(re.findall('[а-яё]+',word.lower()))
    for j,word in enumerate(words):
        if j==0 or word is None:continue
        if key(word['word']) not in {'блядь','нахуй','сука','нихуя','хуй','хуйню','хуя','пиздец','охуенный'}:continue
        past=next((w for w in reversed(words[:j]) if w),None)
        if not past:continue
        left=max(0,round((past['last']-.012)*sr))
        right=min(len(x),round((word['first']+.010)*sr))
        if right<=left:continue
        subset=envelope[left:right]<.0052
        gaps=np.flatnonzero(np.diff(np.r_[False,subset,False].astype(int))).reshape(-1,2)
        for a,b in gaps:
            if b-a>.146*sr:
                keep=round(.095*sr)
                cuts.append((left+a+keep//2,left+b-(keep-keep//2)))
    merged=[]
    for left,right in sorted(cuts):
        if merged and left<=merged[-1][1]:
            merged[-1]=(merged[-1][0],max(merged[-1][1],right))
        else:merged.append((left,right))
    cuts=merged
    intervals=[];prev=0
    for left,right in cuts:
        part=x[prev:left].copy()
        if len(part):
            n=min(48,len(part))
            part[-n:]*=np.linspace(1,0,n)
        intervals.append(part)
        n=min(48,len(x)-right)
        if n:x[right:right+n]*=np.linspace(0,1,n)
        prev=right
    intervals.append(x[prev:])
    final=np.concatenate(intervals)
    duration=len(final)/sr
    def new_t(time):
        return time-sum(np.clip(time-l/sr,0,(r-l)/sr) for l,r in cuts)
    times=[]
    for j,w in enumerate(words):
        if not w:
            nxt=next((s for s in words[j+1:] if s),None)
            t=nxt['first']-.045 if nxt else duration-.065
        else:t=w['first']-.021
        times.append(max(0,min(duration,new_t(t))))
    times[0]=0.;times=list(np.maximum.accumulate(times))+[duration]
    assert len(times)==len(text.split())+1 and all(b>=a for a,b in zip(times,times[1:]))
    temp=Path(f'ru{i}.part.wav')
    wavfile.write(temp,sr,np.int16(np.round(np.clip(final,-1,32767/32768)*32768)))
    temp.replace(f'ru{i}.wav')
    blocks.append(dict(script=text.split(),times=times,duration=duration))
    reports.append(dict(block=i,seconds=duration,cuts=[(round(l/sr,3),round(r/sr,3)) for l,r in cuts],
                        dbfs=round(20*np.log10(np.sqrt(np.mean(final**2))+1e-12),2)))
Path('proncheck/pauses.json').write_text(json.dumps(reports,indent=2))
tmp=Path('ru.part.json');tmp.write_text(json.dumps(blocks,ensure_ascii=False));tmp.replace('ru.json')
print(reports)
