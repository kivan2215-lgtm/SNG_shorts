"""Original syncopated four-piece score, with sport and cash-register foley."""
from functools import lru_cache
import numpy as np
from scipy.signal import butter, sosfilt
from math import tau
def score(n,sr,shots,voice,ru):
    stem=np.zeros(n,dtype='float32');duration=n/sr
    cue={key:t for t,key in shots}
    rng=np.random.default_rng(290194);beat=60/111
    def put(at,sound,gain):
        i=round(at*sr)
        if i<0 or i>=n:return
        m=min(n-i,len(sound));stem[i:i+m]+=sound[:m]*gain
    @lru_cache(maxsize=120)
    def note(midi,length,kind):
        f=440*2**((midi-69)/12);t=np.arange(round(sr*length))/sr;phase=tau*f*t
        tail=np.minimum(1,(length-t)/.045)
        if kind=='bass':
            ph=phase+.20*(1-np.exp(-40*t))
            y=(np.sin(ph)*np.exp(-4*t)+.51*np.sin(2*ph)*np.exp(-7*t)+.22*np.sin(3*ph)*np.exp(-9*t))*(1-np.exp(-185*t))
        elif kind=='pan':
            y=(np.sin(phase)*np.exp(-6*t)+.36*np.sin(2.008*phase)*np.exp(-10*t)+.21*np.sin(2.972*phase)*np.exp(-18*t)+.06*np.sin(5.51*phase)*np.exp(-33*t))*(1-np.exp(-270*t))
        else:
            y=(np.sin(phase)+.6*np.sin(2*phase)+.14*np.sin(4*phase))*np.exp(-16*t)*(1-np.exp(-190*t))
        return (y*tail).astype('float32')
    def tone(at,m,k,l,g):put(at,note(m,l,k),g)
    def noise(length,kind):
        t=np.arange(round(sr*length))/sr
        if kind=='rim':
            y=(np.sin(tau*783*t)+.6*np.sin(tau*552*t))*np.exp(-94*t)+.39*rng.normal(0,1,len(t))*np.exp(-160*t)
        elif kind=='kick':
            y=np.sin(tau*(56*t+.65*(1-np.exp(-32*t))))*np.exp(-18*t)
        else:
            y=sosfilt(butter(2,[1800,5200],btype='bandpass',fs=sr,output='sos'),rng.normal(0,1,len(t)))*np.exp(-45*t)
        return (y*(1-np.exp(-650*t))).astype('float32')
    rim=noise(.11,'rim');sh=noise(.092,'sh');kick=noise(.22,'kick')
    chords=[(43,(55,59,62)),(41,(53,57,60)),(48,(55,60,64)),(38,(54,57,62)),(43,(55,59,62)),(40,(55,59,64)),(45,(57,60,64)),(38,(54,57,62))]
    changes={k:cue.get(k,duration) for k in ('report','calculator','defend','winner','tally','accountant')}
    for j,a in enumerate(np.arange(.05,duration,beat*4)):
        if a>=changes['accountant']-.12:break
        root,ch=chords[j%8];sparse=changes['report']<=a<changes['calculator']
        if a>=changes['winner']:root,ch=43,(59,62,67)
        tone(a,root,'bass',.50,.58)
        put(a,kick,.26)
        tone(a+beat*(2.45 if j%2 else 2.01),root+7,'bass',.31,.43)
        for i in ([1.5] if sparse else [.76,1.50,2.77,3.50]):
            tone(a+i*beat,ch[(j+round(i))%3],'chop',.18,.17)
        put(a+beat,rim,.15);put(a+3*beat,rim,.17)
        if not sparse:
            for i in [.50,1.51,2.51,3.51]:put(a+i*beat,sh,.11)
            if j%4 in (0,3):
                for at,index in ((1.03,1),(1.76,2),(3.24,0)):
                    tone(a+at*beat,ch[index]+12,'pan',.45,.19)
    def whistle(at):
        t=np.arange(round(.30*sr))/sr
        f=1800+75*np.sin(t*20)+46*np.sin(tau*35*t)
        y=np.sin(tau*np.cumsum(f)/sr)*np.sin(np.pi*np.clip(t/.30,0,1))**1.4
        put(at,y,.09)
    for k in ['opening','owngoal','winner']:
        if k in cue:put(cue[k]+.15,kick,.43)
    if 'whistle' in cue:whistle(cue['whistle']+.10)
    for k in ['till','report3','accountant']:
        if k not in cue:continue
        base=cue[k]+(.27 if k=='accountant' else .12)
        put(base,rim,.29);tone(base+.08,83,'pan',.33,.30);tone(base+.12,76,'pan',.51,.22)
    # A short punctuation on the last image, dry space behind the last words.
    if 'accountant' in cue:tone(cue['accountant']+.68,43,'bass',.55,.32)
    hop=round(sr*.04);pad=(-n)%hop
    rms=lambda x:np.sqrt(np.mean(np.pad(x,(0,pad)).reshape(-1,hop)**2,axis=1))
    levels=rms(voice);active=levels>.014
    hold=0.;duck=[]
    for level in levels:
        hold=max(level,.89*hold);duck.append(1-.34*min(1,hold/.09))
    stem*=np.interp(np.arange(n)/hop,np.arange(len(duck)),duck).astype('float32')
    stem*=min(.094*float(np.sqrt(np.mean(levels[active]**2)))/max(.0001,float(np.sqrt(np.mean(rms(stem)[active]**2)))),.095/max(.0001,float(np.max(abs(stem)))))
    k=min(n,round(sr*.16));stem[-k:]*=np.linspace(1,0,k)
    return stem
