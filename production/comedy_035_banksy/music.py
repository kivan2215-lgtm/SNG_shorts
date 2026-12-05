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
        elif tag=='vacuum':
            clip=.7*np.sin(tau*(83*t+.47*(1-np.exp(-37*t))))*np.exp(-19*t)+.34*high*np.exp(-63*t)
        elif tag=='turn':
            clip=high*np.sin(np.pi*np.minimum(1,t/seconds))**1.7*.45
        else:
            clip=high*np.exp(-42*t)
        return np.asarray(clip*(1-np.exp(-680*t)),np.float32)
    key=sound('type',.10);thump=sound('vacuum',.29);brush=sound('brush',.115);paper=sound('turn',.24)
    chords=((41,(53,57,60)),(46,(53,56,62)),(41,(53,57,64)),(38,(52,55,60)),(43,(53,58,62)),(48,(52,58,62)),(41,(55,57,64)),(48,(52,58,63)))
    for bar,t in enumerate(np.arange(.06,n/sr,4*beat)):
        # A cruise-band vamp loses its swagger when the first drop and the helmet land.
        if t>cue['vacuum'] or cue['real']-.13<t<cue['braid']:continue
        root,chord=chords[bar%8]
        sparse=cue['hall']<t<cue['handlers'] or cue['electrician']<=t<cue['vacuum']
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
    for name in ('gavel','price','lot'):
        play(cue[name]+.11,thump,.39)
    water(cue['slice']+.08,.38);water(cue['braid']+.10,.58)
    for name in ('ribbon','handlers','nail'):play(cue[name]+.11,paper,.42)
    for name,pitches in (('buyer',(83,72)),('phone',(72,77)),('real',(84,91)),('resale',(48,55)),('vacuum',(65,60))):
        a=cue[name]
        for idx,p in enumerate(pitches):note(a+.16+idx*.18,p,'wood' if idx==0 else 'pizz',.53,.40)
    master[round(cue["real"]*sr):round(cue["braid"]*sr)]=0
    # Last words get dry space, followed immediately by one short original two-note encore.
    note(n/sr-.40,65,'pizz',.23,.40);note(n/sr-.22,41,'bass',.20,.47)
    # The alarm precedes the motor. Both remain behind the narration.
    for delay in (0,.18):
        tt=np.arange(int(sr*.105))/sr
        play(cue['phone']+.10+delay,np.sin(tau*1190*tt)*np.sin(np.pi*tt/.105)**2,.36)
    sec=min(2.8,cue['inspect']-cue['slice'])
    tt=np.arange(max(1,int(sr*sec)))/sr
    motor=(.55*np.sin(tau*89*tt)+.18*np.sin(tau*181*tt)+.22*random.normal(size=len(tt)))*(1+.32*np.cos(tau*17*tt))
    play(cue['slice'],motor*np.clip(np.minimum(tt,sec-tt)/.12,0,1),.34)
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
