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
        if plan[10][0]<t<plan[11][0] or t>plan[14][0]:continue
        if n%4==0:play(t,.48,root,1260,7.5)
        if n%4==2:play(t,.38,root*1.5,850,9)
        if n%4 in (1,3):
            play(t,.07,216,260,48,1.15)
            play(t+.09,.18,root*3,370,16)
            play(t+.095,.18,root*4,335,17)
        if n%8==6:play(t+.34,.17,root*2,460,13)
    for t,k,mode in shots:
        if mode=='ring':
            for off in (.75,1.15):
                play(t+off,.18,425,635,2)
        if mode=='verdict':
            for j in range(3):play(t+.45+.3*j,.15,245*.80**j,740,19)
        if mode.startswith('cash'):
            play(t+.08,.12,990,590,30)
            play(t+.14,.18,1320,480,20)
        if mode=='message':
            play(t+.1,.13,655,680,24)
            play(t+.16,.2,825,600,19)
        if mode in ('snap','end'):
            play(t+.035,.07,223,700,66,2.7)
            play(t+.12,.1,397,500,45,2.2)
    out=sosfilt(butter(2,4900,fs=sr,output='sos'),out)
    out[-round(.2*sr):]*=np.linspace(1,0,round(.2*sr))
    return np.clip(voice+out,-32200,32200).astype('int16')
