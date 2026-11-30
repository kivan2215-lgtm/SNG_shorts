"""An original five-beat chamber caper for the 1978 Baguio match."""
import math
from functools import lru_cache

import numpy as np


def score(n, sr, shots, voice, ru):
    bed = np.zeros(n, dtype=np.float32)
    if n == 0:
        return bed
    speech = np.asarray(voice, dtype=np.float32).reshape(-1)[:n]
    if len(speech) < n:
        speech = np.pad(speech, (0, n - len(speech)))
    if not np.any(np.abs(speech) > 1e-5):
        return bed

    items = [(float(t), key) for t, key in shots if key and 0 <= t < n / sr]
    rng = np.random.default_rng(197807)
    end = n / sr
    tv = next((t for t, key in items if t > end * .65 and key in {'score', 'camera', 'monitor'}), end * .84)
    pulse = 60 / 138
    tau = math.tau

    def put(at, samples, gain):
        index = round(at * sr)
        skip = max(0, -index)
        index = max(0, index)
        count = min(len(samples) - skip, n - index)
        if count > 0:
            bed[index:index + count] += samples[skip:skip + count] * gain

    @lru_cache(maxsize=256)
    def pizzicato(note, length, position):
        # String-partial strength follows the plucking point. The soft knocks
        # at the bridge die out sooner than the pitched body resonance.
        t = np.arange(round(length * sr)) / sr
        pitch = 440 * 2 ** ((note - 69) / 12)
        base = tau * pitch * t + .36 * (1 - np.exp(-32 * t))
        pluck = np.zeros_like(t)
        for h in range(1, 10):
            strength = math.sin(math.pi * h * position) / h ** 1.38
            pluck += strength * np.sin(base * h * (1 + .000055*h*h)) * np.exp(-(4 + 1.9*h) * t)
        pluck += .15 * np.sin(tau * 179 * t) * np.exp(-42 * t)
        env = (1 - np.exp(-325*t)) * np.minimum(1, (length - t) / .025)
        return (pluck * env).astype(np.float32)

    def strings(at, note, length, volume, high=False):
        sound = pizzicato(note, length, .19 if high else .28)
        put(at, sound, volume)
        put(at + .054, sound, volume * .075)

    @lru_cache(maxsize=96)
    def wood(note):
        t = np.arange(round(sr*.28)) / sr
        p = tau * 440 * 2 ** ((note - 69) / 12) * t
        tone = np.sin(p) * np.exp(-17*t)
        tone += .28*np.sin(2.83*p) * np.exp(-45*t) + .11*np.sin(5.17*p) * np.exp(-64*t)
        return (tone * (1-np.exp(-620*t)) * np.minimum(1,(.28-t)/.015)).astype(np.float32)

    # A short low-passed brush scrape, like a brush passing over a snare rim.
    grid = np.arange(-round(sr*.002), round(sr*.002)+1) / sr
    low = np.exp(-.5*(grid/.00019)**2)
    body = np.exp(-.5*(grid/.00062)**2)
    brush_kernel = low/low.sum() - body/body.sum()
    def brush(at, length, gain):
        t = np.arange(round(sr*length)) / sr
        hiss = np.convolve(rng.standard_normal(len(t)), brush_kernel, 'same')
        shape = (1-np.exp(-t/.021))*np.exp(-4.1*t/length)*np.minimum(1,(length-t)/.014)
        put(at, hiss*shape, gain)

    # Alternating 3+2 and 2+3 accents. Upper strings answer the bass, leaving
    # gaps where a narrator naturally lands the turns of the story.
    roots = (40, 40, 36, 35, 33, 38, 35, 35)
    top = ((59, 67), (62, 64), (55, 64), (59, 66),
           (60, 64), (57, 65), (54, 63), (57, 66))
    late_roots = (40, 45, 42, 47)
    late_top = ((59, 68), (61, 69), (57, 66), (59, 66))
    gestures = {0: ((2.42, 0), (3.14, 1)), 2: ((.82, 1), (3.7, 0)),
                4: ((2.18, 0),), 6: ((1.48, 1), (3.24, 0)), 7: ((4.1, 0),)}
    for j, t0 in enumerate(np.arange(.065, end-.12, pulse*5)):
        late = t0 >= tv
        root = late_roots[j%4] if late else roots[j%8]
        notes = late_top[j%4] if late else top[j%8]
        strings(t0, root, .58, .75)
        if j%4 != 2:
            strings(t0 + (2.92 if j%2 == 0 else 2.18)*pulse, root+7, .34, .45)
        for offset, which in gestures.get(j%8, ()):
            strings(t0 + offset*pulse, notes[which], .36, .37, high=True)
        if j%2 == 0:
            put(t0 + 1.54*pulse, wood(notes[0]-12), .24)
        brush(t0+ (3.50 if j%2 else 4.12)*pulse, .17, .72)
        if late:
            # Major third in the post-match TV stinger.
            put(t0+2.52*pulse, wood(notes[1]), .18)
            strings(t0+4.42*pulse, root+12, .27, .33, high=True)

    def clock_click(at, heavy=False):
        t = np.arange(round(.067*sr)) / sr
        click = np.sin(tau*(505 if heavy else 930)*t)*np.exp(-105*t)
        click += .48*np.sin(tau*1430*t)*np.exp(-150*t)
        click += .18*rng.standard_normal(len(t))*np.exp(-220*t)
        put(at, click*(1-np.exp(-1250*t)), .18 if heavy else .115)

    def glass(at):
        t = np.arange(round(.49*sr)) / sr
        ping = np.sin(tau*1020*t)*np.exp(-9*t) + .31*np.sin(tau*2395*t)*np.exp(-17*t)
        put(at, ping*(1-np.exp(-850*t))*np.minimum(1,(.49-t)/.03), .18)

    # Props remain quiet and specific. Repeated close-ups do not re-trigger
    # a new hit unless a different section has earned it.
    heard = set()
    last_ping = -10
    for at, key in items:
        if key in heard:
            continue
        heard.add(key)
        if key in {'cup', 'server', 'spoon'} and at-last_ping > 7.5:
            glass(at+.12)
            last_ping = at
        elif key in {'knight','tower'}:
            put(at+.10, wood(55 if key=='knight' else 48), .23)
        elif key=='protest':
            brush(at+.08, .23, .78)
        elif key=='signal':
            for delay in (.12,.98,1.85):
                clock_click(at+delay)
        elif key in {'unread','rule'}:
            clock_click(at+.11, True)
        elif key=='camera':
            clock_click(at+.09)
        elif key=='monitor':
            put(at+.13, wood(71), .17)

    # The active-speech reference avoids turning up the bed during a long
    # theatrical pause. Slow release keeps breaths and cuts from pumping.
    hop = max(1, round(.04*sr))
    env = np.sqrt(np.mean(np.pad(speech,(0,(-n)%hop)).reshape(-1,hop)**2,axis=1))
    active = env > max(.012, float(env.max())*.06)
    if not active.any():
        active = env > 1e-6
    reference = max(.045, float(np.mean(env[active])))
    gains = np.ones(len(env), dtype=np.float32)
    held = 0.
    for j, level in enumerate(env):
        held = max(level, held*.88)
        gains[j] -= .23*min(1,held/reference)
    bed *= np.interp(np.arange(n)/hop, np.arange(len(gains)), gains)
    a, b = min(n,round(.065*sr)), min(n,round(.38*sr))
    bed[:a] *= np.linspace(0,1,a)
    bed[-b:] *= np.linspace(1,0,b)
    bed_power = np.mean(np.pad(bed,(0,(-n)%hop)).reshape(-1,hop)**2,axis=1)
    target = .092*np.sqrt(np.mean(env[active]**2))
    bed *= target/max(1e-8,np.sqrt(np.mean(bed_power[active])))
    return bed
