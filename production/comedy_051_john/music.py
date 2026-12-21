import numpy as np
from scipy.signal import butter,sosfilt

def mix(voice,sr,plan,shots):
    out=np.zeros(len(voice))
    rng=np.random.default_rng(46)
    def play(start,sec,freq,volume,decay,noise=0):
        j=int(start*sr)
        n=min(len(voice)-j,round(sec*sr))
        if n<=0:return
        t=np.arange(n)/sr
        phase=2*np.pi*freq*t
        wave=np.sin(phase)+.38*np.sin(phase*2)+.19*np.sin(phase*3)
        if noise:wave+=noise*rng.standard_normal(n)
        out[j:j+n]+=wave*np.exp(-decay*t)*np.minimum(1,t*450)*np.minimum(1,(sec-t)*40)*volume
    beat=60/111
    roots=[110,146.83,164.81,123.47,110,130.81,98,82.41]
    for n,t in enumerate(np.arange(.08,plan[-1][0]-.6,beat)):
        root=roots[(n//4)%8]
        if plan[4][0]<t<plan[4][0]+1.5:continue
        if n%4==0:play(t,.48,root,1260,7.5)
        if n%4==2:play(t,.38,root*1.5,850,9)
        if n%4 in (1,3):
            play(t,.07,216,260,48,1.15)
            play(t+.09,.18,root*3,370,16)
            play(t+.095,.18,root*4,335,17)
        if n%8==6:play(t+.34,.17,root*2,460,13)
    for t,k,mode in shots:
        if mode=='strip':
            for r in range(7):play(t+.062*r,.04,197,420,42,2)
        if mode=='quote':
            for j in range(5): play(t+.12+.145*j,.16,320*1.11**j,630,17)
        if mode in ('blast','smoke','fire'):
            f=1 if mode=='blast' else .42
            play(t,1.23,64,3100*f,3.9,.37)
            play(t,.18,113,1500*f,19,1.2)
        if mode=='boss':
            play(t,.45,117,800,7)
            play(t+.17,.43,87,840,6)
        if mode=='jets':
            play(t,.87,88,370,2,1.7)
        if mode in ('snap','lens','cut','case'):
            play(t+.035,.07,223,700,66,2.7)
            play(t+.12,.1,397,500,45,2.2)
        if mode=='reveal':
            play(t,.31,196,1000,9)
            play(t+.22,.57,146.83,990,6)
        if mode=='final':
            for j,f in enumerate([196,146.83,98]):
                play(t+.2*j,.61,f,1110,6)
    out=sosfilt(butter(2,4900,fs=sr,output='sos'),out)
    out[-round(.2*sr):]*=np.linspace(1,0,round(.2*sr))
    return np.clip(voice+out,-32200,32200).astype('int16')
