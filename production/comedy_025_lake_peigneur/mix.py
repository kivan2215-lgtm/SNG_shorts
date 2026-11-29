"""Original 1980s newsroom bass cue and short practical sound accents."""
import numpy as np

def score(n,sr,shots,voice,ru):
    result=np.zeros(n)
    rng=np.random.default_rng(25)
    def note(at,f,power,decay,kind):
        i=max(0,round(at*sr));j=min(n,i+round(.56*sr))
        if j<=i:return
        t=np.arange(j-i)/sr;ph=2*np.pi*f*t
        if kind=='bass':
            wave=np.sin(ph)+.38*np.sin(2*ph)*np.exp(-11*t)+.16*np.sin(3*ph)
        elif kind=='keys':
            wave=np.sin(ph+.9*np.sin(2*ph)*np.exp(-11*t))+.33*np.sin(1.2*ph)
        elif kind=='tick':
            noise=rng.standard_normal(len(t))
            wave=np.diff(noise,prepend=noise[0])*.42
        else:
            wave=np.sin(ph+7*(1-np.exp(-24*t)))
        result[i:j]+=power*(1-np.exp(-600*t))*np.exp(-decay*t)*wave
    for beat,at in enumerate(np.arange(.05,n/sr,.23)):
        root=(87.31,77.78,65.41,77.78)[(beat//8)%4];sub=beat%8
        if sub in (0,3,6):note(at,root*(1.5 if sub==6 else 1),.8,11,'bass')
        if sub in (2,5,7):note(at,root*(4 if sub==2 else 3),.4,17,'keys')
        if sub in (0,4):note(at,56,.34,22,'kick')
        if sub in (2,6):note(at,0,.23,35,'tick')
    rms=lambda a:np.sqrt(np.mean(a*a))
    result*=.082*rms(voice)/(rms(result)+1e-10)
    for idx,(at,key) in enumerate(shots):
        end=shots[idx+1][0] if idx+1<len(shots) else n/sr
        if key in ('button','bow','claims','report','menu','temp'):
            st,ed=round(at*sr),round(min(at+.64,end)*sr)
            if ed>st:result[st:ed]*=np.interp(np.arange(ed-st)/sr,[0,.03,.38,.64],[1,.04,.04,1])
        if key=='button':note(at+.18,0,.025,120,'tick')
        if key=='refund':note(at+.23,185,.017,13,'keys')
        if key=='falls':
            st,ed=round(at*sr),round(min(at+1.8,end)*sr)
            if ed>st:
                t=np.arange(ed-st)/sr
                s=rng.standard_normal(len(t))
                wet=np.convolve(s,np.ones(18)/18,mode='same')
                result[st:ed]+=.027*wet*np.minimum(1,t/.25)*np.clip((t[-1]-t)/.4,0,1)
    return result

