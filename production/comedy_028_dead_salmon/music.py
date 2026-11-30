"""The salmon study: original chamber-jazz underscore and shot-specific foley."""
from functools import lru_cache
from math import pi, tau

import numpy as np


def score(n, sr, shots, voice, ru):
    """Return a mono float32 music-and-effects stem for the supplied narration."""
    stem = np.zeros(n, dtype=np.float32)
    if n == 0:
        return stem

    speech = np.zeros(n, dtype=np.float32)
    source = np.asarray(voice, dtype=np.float32).reshape(-1)
    used = min(n, len(source))
    speech[:used] = source[:used]
    if not np.any(np.abs(speech) > 1e-6):
        return stem

    length = n / sr
    cuts = [(float(at), key) for at, key in shots if key and 0 <= at < length]
    first = {}
    for at, key in cuts:
        first.setdefault(key, at)
    research = first.get('voxels', length * .67)
    result = first.get('null', length * .80)
    awards = first.get('prize', length * .85)
    beat = 60 / 121
    bar = beat * 4

    def add(at, wave, gain):
        ix = round(at * sr)
        begin = max(0, -ix)
        dest = max(0, ix)
        count = min(len(wave) - begin, n - dest)
        if count > 0:
            stem[dest:dest+count] += wave[begin:begin+count] * gain

    def hz(note):
        return 440 * 2 ** ((note-69)/12)

    def time(duration):
        return np.arange(max(1, round(duration*sr)), dtype=np.float64) / sr

    def release(t, length, tail):
        return np.clip((length - t) / tail, 0, 1)

    @lru_cache(maxsize=100)
    def bass(note, duration):
        t = time(duration)
        f = hz(note)
        # Fingers slightly sharpen the attack, then release down into the pitch.
        phase = tau * f * t + .24 * (1-np.exp(-40*t))
        wave = np.zeros_like(t)
        for h, amp in enumerate((.65, .59, .31, .22, .075, .04), 1):
            wave += amp*np.sin(phase*h*(1+.000035*h*h))*np.exp(-(3.6+1.22*h)*t)
        wave += .12*np.sin(tau*181*t)*np.exp(-38*t)
        return (wave*(1-np.exp(-200*t))*release(t,duration,.045)).astype('f4')

    @lru_cache(maxsize=64)
    def clarinet(note, duration):
        t = time(duration)
        pitch = hz(note)
        phase = tau*pitch*t + .27*np.sin(tau*4.7*t)*np.minimum(t*.90, .20)
        wave = .76*np.sin(phase)+.19*np.sin(3*phase+.17)+.055*np.sin(5*phase)
        breath = (1-np.exp(-34*t))*np.exp(-1.9*t)*release(t,duration,min(.13,duration*.47))
        return (wave*breath).astype('f4')

    @lru_cache(maxsize=90)
    def mallet(note, duration):
        t = time(duration)
        f = hz(note)
        phase = tau*f*t
        wave = .82*np.sin(phase)*np.exp(-7.6*t)
        wave += .20*np.sin(phase*3.97)*np.exp(-26*t)
        wave += .06*np.sin(phase*7.2)*np.exp(-53*t)
        return (wave*(1-np.exp(-500*t))*release(t,duration,.04)).astype('f4')

    def player(at, name, note, duration, gain):
        sound = name(note, duration)
        add(at, sound, gain)
        # A tiny mono room reflection gives the ensemble a shared space.
        add(at+.061, sound, gain*.071)

    # D minor six-nine, G minor, E half-diminished and a compact A dominant
    # turnaround. Syncopated answers come from a different instrument each bar.
    changes = (
        (38, (57, 64, 65)), (43, (58, 62, 67)),
        (40, (55, 62, 65)), (45, (56, 61, 64)),
        (38, (57, 60, 65)), (34, (53, 57, 62)),
        (43, (58, 62, 64)), (45, (55, 61, 64)),
    )
    coda = ((41, (57, 60, 65)), (46, (58, 62, 65)), (43, (55, 59, 62)), (41, (57, 60, 65)))
    reed_shapes = {0: ((1.66,0,.22), (2.30,2,.27)), 2: ((2.67,1,.42),),
                   4: ((.68,0,.24), (1.31,1,.31)), 7: ((2.32,1,.27), (3.02,0,.20))}
    for j, start in enumerate(np.arange(.035, length-.20, bar)):
        celebration = start >= awards
        examining = research <= start < result
        root, harmony = coda[j%4] if celebration else changes[j%8]
        # Leave the missing-significance punchline a real gap in the accompaniment.
        if result-.48 < start < min(result+.70, awards):
            continue
        player(start, bass, root, .64, .80)
        if j%4 != 3 or celebration:
            player(start+beat*(2.01 if j%2 else 2.67), bass, root+7, .36, .46)
        if j % 4 == 3 and not examining:
            player(start+beat*3.67, bass, root-1, .18, .30)
        if examining:
            # A nearly empty desk-tapping pulse during the explanation.
            player(start+beat*1.67, mallet, harmony[0]-12, .30, .27)
            continue
        for offset, ix, duration in reed_shapes.get(j%8, ()):
            player(start+beat*offset, clarinet, harmony[ix], duration, .29)
        if j%4 in (1,3) or celebration:
            player(start+beat*1.32, mallet, harmony[1], .39, .34)
            if j%4==1:
                player(start+beat*2.71, mallet, harmony[0], .31, .24)

    def scanner_knock(at, strength):
        t = time(.095)
        phase = tau*(97*t + .65*(1-np.exp(-50*t)))
        body = np.sin(phase)*np.exp(-38*t) + .47*np.sin(tau*194*t+.12)*np.exp(-65*t)
        edge = .27*np.sin(tau*368*t)*np.exp(-85*t)
        add(at,(body+edge)*(1-np.exp(-550*t))*release(t,.095,.018),strength)

    if 'scanner' in first:
        # Short two-group gradient sequence. Discrete, soft knocks, no sustained buzzing.
        for i, dt in enumerate((.12,.22,.32,.42,.70,.80,.90)):
            scanner_knock(first['scanner']+dt, (.21,.15,.17,.12,.20,.16,.14)[i])

    # Cash-register single chirp. Keep a late checkout reprise as a musical
    # callback only when it occurs in a genuinely separate part of the film.
    till_times = []
    for key in ('receipt','checkout'):
        if key in first and all(abs(first[key]-a)>8 for a in till_times):
            till_times.append(first[key])
    for at in till_times:
        t=time(.104)
        ping = np.sin(tau*831*t+.14*np.sin(tau*110*t))
        envelope=(1-np.exp(-t/.013))*np.exp(-7*t)*release(t,.104,.021)
        add(at+.15,ping*envelope,.19)

    if 'medium' in first:
        # A single smooth little portamento answers the medium gag.
        t=time(.53)
        f0,f1=hz(70),hz(65)
        f = f1+(f0-f1)*np.exp(-7*t) + .75*np.sin(tau*4.3*t)
        phase=tau*np.cumsum(f)/sr
        env=(1-np.exp(-t/.049))*np.exp(-1.7*t)*release(t,.53,.17)
        add(first['medium']+.16,np.sin(phase)*env,.23)

    if 'correction' in first:
        player(first['correction']+.12, mallet, 64, .23, .25)
        player(first['correction']+.30, mallet, 57, .27, .21)
    if 'prize' in first:
        for offset, note, duration in ((.08,53,.28),(.23,57,.32),(.38,60,.42),(.58,65,.51)):
            player(first['prize']+offset,mallet,note,duration,.31)
    if 'album' in first:
        # The last chord is spaced below speech during the photo-album callback.
        player(first['album']+.09,bass,41,.70,.60)
        player(first['album']+.22,clarinet,57,.33,.25)

    # Slow sidechain follows the talker rather than jumping on every consonant.
    hop=max(1,round(.045*sr))
    block_count=(n+hop-1)//hop
    def block_rms(wav):
        padded=np.pad(wav,(0,block_count*hop-n))
        return np.sqrt(np.mean(padded.reshape(block_count,hop)**2,axis=1))
    spoken_rms=block_rms(speech)
    active=spoken_rms>max(.006,float(spoken_rms.max())*.055)
    if not active.any():
        active=spoken_rms>0
    reference=float(np.sqrt(np.mean(spoken_rms[active]**2)))
    gains=np.empty(block_count,dtype=np.float32)
    hold=0.
    for j,level in enumerate(spoken_rms):
        hold=max(float(level),hold*.88)
        gains[j]=1-.22*min(1.,hold/max(reference,.003))
    stem*=np.interp(np.arange(n)/hop,np.arange(block_count),gains).astype('f4')
    start=min(n,max(1,round(.075*sr)))
    last=min(n,max(1,round(.34*sr)))
    stem[:start]*=np.linspace(0,1,start)
    stem[-last:]*=np.linspace(1,0,last)
    # Around -21 dB relative to active narration, with independent transient ceiling.
    music_rms=float(np.sqrt(np.mean(block_rms(stem)[active]**2)))
    peak=float(np.max(np.abs(stem)))
    gain=min(.088*reference/max(music_rms,1e-8),min(.12,.66*reference)/max(peak,1e-8))
    stem*=gain
    return stem
