"""Original, low-level editorial effects for the new comic reveals."""
import numpy as np
def add(bed,rate,shots):
    rng=np.random.default_rng(1979)
    def tone(at,pitch,decay,amplitude,partial=.25):
        st=round(at*rate)
        if st>=len(bed):return
        n=min(round(.48*rate),len(bed)-st)
        t=np.arange(n)/rate
        phase=2*np.pi*pitch*t
        env=(1-np.exp(-t*190))*np.exp(-t*decay)
        bed[st:st+n]+=amplitude*env*(np.sin(phase)+partial*np.sin(phase*2.07))
    for s in shots:
        k=s['key'];start=s['start'];end=s['end'];dur=end-start
        if k=='boss':
            for frac,p in ((.28,261.6),(.43,196),(.61,146.83)):
                tone(start+frac*dur,p,15,.018)
        if k=='splitbill':
            tone(start+min(.32,dur*.18),699,19,.014)
            tone(start+min(.41,dur*.24),932,16,.011)
        if k=='quantity':
            for frac in (.28,.53,.82):
                tone(start+frac*dur,127,34,.018)
        if k=='skillet':
            # A light pan resonance, with the music easing out under the last sentence.
            a=round(start*rate);b=min(len(bed),round(end*rate))
            if b>a:bed[a:b]*=np.linspace(1,.19,b-a)
            tone(start+.08,342,13,.022)
            tone(start+.083,817,17,.009)
    return bed
