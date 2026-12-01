"""A chamber-comedy score of plucked strings, brush, mallet and original office foley."""
from functools import lru_cache
from math import tau
import numpy as np
from scipy.signal import butter, sosfilt

def score(n, sr, shots, voice, ru):
    master=np.zeros(n,np.float32)
    random=np.random.default_rng(301976)
    cue=dict((name,t) for t,name in shots)
    beat=60/113
    def play(t,clip,volume):
        k=round(t*sr)
        if 0<=k<n:
            count=min(len(clip),n-k)
            master[k:k+count]+=volume*clip[:count]
    @lru_cache(maxsize=160)
    def string(midi,seconds,instrument):
        t=np.arange(round(seconds*sr))/sr
        radians=tau*440*2**((midi-69)/12)*t
        if instrument=='bass':
            ripple=.16*(1-np.exp(-37*t))
            y=sum(v*np.sin(h*(radians+ripple))*np.exp(-(3.7+2.5*h)*t) for h,v in ((1,1),(2,.54),(3,.26),(4,.08)))
        elif instrument=='pizz':
            y=sum(v*np.sin(h*radians)*np.exp(-(7+2.6*h)*t) for h,v in ((1,.82),(2,.53),(3,.28),(5,.13),(6,.04)))
        else:
            y=np.sin(radians)*np.exp(-7.8*t)+.24*np.sin(2.74*radians)*np.exp(-13*t)+.08*np.sin(4.15*radians)*np.exp(-24*t)
        return ((1-np.exp(-240*t))*np.minimum(1,(seconds-t)/.042)*y).astype(np.float32)
    def note(t,p,instrument,duration,g):play(t,string(p,duration,instrument),g)
    def sound(tag,seconds):
        t=np.arange(round(seconds*sr))/sr
        noise=random.normal(0,1,len(t))
        high=sosfilt(butter(2,[1200,5150],fs=sr,btype='bandpass',output='sos'),noise)
        if tag=='type':
            clip=(.74*np.sin(2*np.pi*721*t)+.37*np.sin(2*np.pi*1209*t)+.49*high)*np.exp(-105*t)
        elif tag=='stamp':
            clip=.7*np.sin(tau*(83*t+.47*(1-np.exp(-37*t))))*np.exp(-19*t)+.34*high*np.exp(-63*t)
        elif tag=='turn':
            clip=high*np.sin(np.pi*np.minimum(1,t/seconds))**1.7*.45
        else:
            clip=high*np.exp(-42*t)
        return np.asarray(clip*(1-np.exp(-680*t)),np.float32)
    key=sound('type',.10);thump=sound('stamp',.29);brush=sound('brush',.115);paper=sound('turn',.24)
    chords=((38,(53,57,62)),(43,(53,58,62)),(45,(55,61,64)),(38,(53,57,65)),(41,(53,57,60)),(46,(53,58,62)),(40,(55,58,64)),(45,(52,57,61)))
    for bar,t in enumerate(np.arange(.08,n/sr,4*beat)):
        if t>cue['press']-.2:break
        root,triad=chords[bar%len(chords)]
        sparse=cue['funeral']<=t<cue['postman'] or cue['restore']<=t
        note(t,root,'bass',.55,.65)
        note(t+(2.52 if bar%3 else 2.05)*beat,root+7,'bass',.35,.40)
        pattern=((1.48,0),(3.45,1)) if sparse else ((.77,0),(1.53,1),(2.76,2),(3.51,1))
        for when,k in pattern:note(t+when*beat,triad[k],'pizz',.27,.27)
        if not sparse:
            play(t+beat,key,.17);play(t+3*beat,brush,.21)
            if bar%4 in (0,2):
                for when,k in ((1.08,1),(1.76,2),(3.14,0)):note(t+when*beat,triad[k]+12,'wood',.31,.16)
    for name in ('claim','ledger','restore'):
        play(cue[name]+(.14 if name=='claim' else .55),thump,.48)
    for name in ('sign','roll','subscription','envelope'):
        play(cue[name]+.09,paper,.56)
    for name in ('clerk','attendance','press'):
        if name in cue:play(cue[name]+.11,key,.37)
    for name,first,last in (('paperclip',84,79),('shovel',76,65),('hands',65,74)):
        t=cue[name]+.22
        note(t,first,'wood',.43,.42);note(t+.18,last,'pizz',.38,.36)
    note(cue['gift']+.06,62,'wood',.59,.33)
    note(cue['years']+.08,38,'bass',.64,.47);play(cue['years']+.12,thump,.37)
    note(cue['shrug']+.12,45,'pizz',.38,.26)
    hop=round(sr*.04);padding=(-n)%hop
    def levels(x):return np.sqrt(np.mean(np.pad(x,(0,padding)).reshape(-1,hop)**2,axis=1))
    energy=levels(voice);active=energy>.014
    hold=0;ducks=[]
    for rms in energy:
        hold=max(rms,.89*hold);ducks.append(1-.30*min(1,hold/.090))
    master*=np.interp(np.arange(n)/hop,np.arange(len(ducks)),ducks).astype(np.float32)
    # Approximately twenty decibels behind speech while leaving a short, audible comic pulse.
    master*=min(.11*np.sqrt(np.mean(energy[active]**2))/max(.0001,np.sqrt(np.mean(levels(master)[active]**2))),.099/max(.0001,abs(master).max()))
    k=min(n,round(sr*.16));master[-k:]*=np.linspace(1,0,k)
    return master
