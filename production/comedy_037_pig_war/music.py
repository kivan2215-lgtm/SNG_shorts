"""Original lightly swinging Chicago river-cruise score, deadpan stops and dockside foley."""
from functools import lru_cache
from math import tau
import numpy as np
from scipy.signal import butter, sosfilt

def score(n, sr, shots, voice, ru):
    master=np.zeros(n,np.float32)
    random=np.random.default_rng(320604)
    cue=dict((name,t) for t,name in shots)
    beat=60/104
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
        elif tag=='breakfast':
            clip=.7*np.sin(tau*(83*t+.47*(1-np.exp(-37*t))))*np.exp(-19*t)+.34*high*np.exp(-63*t)
        elif tag=='turn':
            clip=high*np.sin(np.pi*np.minimum(1,t/seconds))**1.7*.45
        else:
            clip=high*np.exp(-42*t)
        return np.asarray(clip*(1-np.exp(-680*t)),np.float32)
    key=sound('type',.10);thump=sound('breakfast',.29);brush=sound('brush',.115);paper=sound('turn',.24)
    chords=((41,(53,57,60)),(46,(53,56,62)),(41,(53,57,64)),(38,(52,55,60)),(43,(53,58,62)),(48,(52,58,62)),(41,(55,57,64)),(48,(52,58,63)))
    for bar,t in enumerate(np.arange(.06,n/sr,4*beat)):
        # A cruise-band vamp loses its swagger when the first drop and the helmet land.
        if t>cue['breakfast'] or cue['prints']-.13<t<cue['clerks']:continue
        root,chord=chords[bar%8]
        sparse=cue['farm']<t<cue['years'] or cue['ledger']<=t<cue['breakfast']
        for i,p in enumerate((root,root+7,root+12,root+7)):
            if sparse and i in (1,3):continue
            note(t+beat*i,p,'bass',.41 if i%2 else .50,.45 if i%2 else .60)
        for i in ((1.62,3.67) if sparse else (.66,1.65,2.66,3.66)):
            if t+beat*i>=n/sr:continue
            for k in (0,2):note(t+beat*i+.012*k,chord[k]+(12 if k==2 else 0),'pizz',.20,.135 if k else .20)
        if not sparse:
            play(t+beat,key,.13);play(t+3*beat,brush,.40)
            if bar%3==1:
                for i,j in ((.04,0),(.67,1),(1.04,2),(1.65,1)):note(t+beat*i,chord[j]+12,'wood',.34,.23)
    def water(at,sec):
        t=np.arange(round(sec*sr))/sr
        y=sosfilt(butter(2,[650,4800],fs=sr,btype='bandpass',output='sos'),random.normal(0,1,len(t)))
        play(at,y*np.sin(np.pi*t/sec)**1.1*(.62+.26*np.cos(tau*9*t)),.17)
    for name in ('arrest','clerks','decision'):
        play(cue[name]+.11,thump,.39)
    water(cue['ship']+.08,.38);water(cue['clerks']+.10,.58)
    for name in ('letter','years','verdict'):play(cue[name]+.11,paper,.42)
    for name,pitches in (('pig',(83,72)),('phone',(72,77)),('prints',(84,91)),('soldiers',(48,55)),('breakfast',(65,60))):
        a=cue[name]
        for idx,p in enumerate(pitches):note(a+.16+idx*.18,p,'wood' if idx==0 else 'pizz',.53,.40)
    master[round(cue["prints"]*sr):round(cue["clerks"]*sr)]=0
    # Last words get dry space, followed immediately by one short original two-note encore.
    note(n/sr-.40,65,'pizz',.23,.40);note(n/sr-.22,41,'bass',.20,.47)
    # A toy snare rolls for the rank insignia, followed by two formal footfalls.
    for idx in range(8):
        play(cue['clerks']+.050*idx,brush,.18+.022*idx)
    for idx,pitch in enumerate((62,66,69)):
        note(cue['clerks']+.43+.125*idx,pitch,'pizz',.22,.37)
    for delay in (.14,.49):
        play(cue['cavalry']+delay,thump,.46)
    # A single glass tap over the final empty plate.
    note(cue['breakfast']+.09,88,'wood',.40,.43)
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
