"""Original three-beat lounge cue and practical sound accents for the Skylab short."""
import math
from functools import lru_cache

import numpy as np


def score(n, sr, shots, voice, ru):
    music = np.zeros(n, dtype=np.float32)
    if not n:
        return music
    rng = np.random.default_rng(19790711)
    duration = n / sr
    dated_shots = [(float(t), key) for t, key in shots if 0 <= t < duration and key]
    radio = next((t for t, key in dated_shots if t > duration * .57 and key in
                  {'radio', 'host', 'listeners', 'song', 'paid', 'pizza'}), duration * .81)
    tau = math.tau
    pulse = 60 / 112
    grid = np.arange(-round(sr * .00046), round(sr * .00046) + 1) / sr
    soft_edge = np.exp(-.5 * (grid / .000042) ** 2)
    warm_edge = np.exp(-.5 * (grid / .000145) ** 2)
    brush_filter = soft_edge / soft_edge.sum() - warm_edge / warm_edge.sum()

    def put(at, sound, volume=1.0):
        start = round(at * sr)
        first = max(0, -start)
        start = max(0, start)
        length = min(len(sound) - first, n - start)
        if length > 0:
            music[start:start + length] += volume * sound[first:first + length]

    @lru_cache(maxsize=256)
    def pitched(kind, midi, length):
        t = np.arange(round(length * sr), dtype=np.float64) / sr
        f = 440 * 2 ** ((midi - 69) / 12)
        p = tau * f * t
        if kind == 'bass':
            # A brief elastic pitch settles into a short upright-bass pluck.
            phase = p + 1.05 * (1 - np.exp(-29 * t))
            tone = np.sin(phase) + .38 * np.sin(2 * phase) * np.exp(-6 * t)
            tone += .14 * np.sin(3 * phase) * np.exp(-19 * t)
            attack, decay = 165, 6
        elif kind == 'keys':
            tone = np.sin(p + .75 * np.sin(2 * p) * np.exp(-12 * t))
            tone += .13 * np.sin(3.003 * p) * np.exp(-5 * t)
            attack, decay = 72, 5.7
        else:
            # Subtle tremolo and inharmonic overtones make this a struck bar.
            tone = np.sin(p) + .12 * np.sin(3.97 * p) * np.exp(-14 * t)
            tone *= .90 + .10 * np.cos(tau * 5.2 * t)
            attack, decay = 340, 4.2
        env = (1 - np.exp(-attack * t)) * np.exp(-decay * t)
        env *= np.clip((length - t) / .04, 0, 1)
        return (tone * env).astype(np.float32)

    def note(kind, at, midi, length, volume):
        snd = pitched(kind, midi, length)
        put(at, snd, volume)
        if kind != 'bass':
            put(at + .071, snd, .10 * volume)
            put(at + .137, snd, .045 * volume)

    def brush(at, length, volume, attack=.007):
        t = np.arange(round(sr * length)) / sr
        noise = np.convolve(rng.normal(size=len(t)), brush_filter, mode='same')
        env = (1 - np.exp(-t / attack)) * np.exp(-5 * t / length)
        put(at, noise * env * np.minimum(1, (length - t) / .012), volume)

    # B-flat, G minor, E-flat and altered dominant voicings share a descending top line.
    harmony = [(34, (57, 60, 65)), (43, (58, 62, 65)), (39, (55, 58, 62)),
               (41, (57, 60, 63)), (34, (55, 60, 62)), (38, (53, 57, 60)),
               (36, (55, 58, 62)), (41, (55, 57, 63))]
    motif = {0: ((1.66, 72), (2.34, 69)), 2: ((2.20, 67),),
             4: ((1.66, 69), (2.34, 65)), 7: ((2.26, 67),)}
    for bar, at in enumerate(np.arange(.08, duration, 3 * pulse)):
        chord_index = bar % len(harmony)
        root, voicing = harmony[chord_index]
        lift = at >= radio
        note('bass', at, root, .52, .66)
        if bar % 2 or lift:
            pitch = (root + 7) if bar % 4 != 3 else harmony[(bar + 1) % 8][0] - 1
            note('bass', at + 2.34 * pulse, pitch, .29, .35)
        offbeat = 1.13 if bar % 2 else 1.53
        for j, pitch in enumerate(voicing):
            note('keys', at + offbeat * pulse + j * .009, pitch, .46, .22)
        brush(at + pulse, .13, .19)
        if bar % 2 == 0 or lift:
            brush(at + 2.56 * pulse, .09, .13)
        if bar % 16 < 8 or lift:
            for step, pitch in motif.get(chord_index, ()):
                note('vibe', at + step * pulse, pitch + (5 if lift else 0), .72, .21)
        if lift:
            note('keys', at + 2.06 * pulse, voicing[-1] + 7, .31, .19)

    # Each practical sound is a single punctuation mark. Short adjacent cuts share one accent.
    previous = -2.
    seen = set()
    for at, key in dated_shots:
        if key in seen or at - previous < .8 or key not in {
                'orbit', 'map', 'ticket', 'stamp', 'clock', 'paid', 'song', 'pizza', 'debris', 'form'}:
            continue
        seen.add(key)
        previous = at
        start = at + .075
        if key == 'orbit':
            for lag, pitch in ((0, 81), (.15, 76)):
                note('vibe', start + lag, pitch, .41, .11)
        elif key in {'map', 'form', 'ticket'}:
            # Paper slide, pencil scratch, or a double click from the ticket dispenser.
            brush(start, .16 if key == 'map' else .09, .17)
            if key != 'map':
                brush(start + .095, .065, .26)
        elif key == 'debris':
            brush(start, .48, .29, .043)
        elif key == 'stamp':
            note('bass', start, 35, .18, .52)
            brush(start, .054, .36, .002)
        elif key == 'clock':
            brush(start, .045, .25, .001)
            brush(start + .24, .042, .19, .001)
        elif key in {'paid', 'song'}:
            for i, pitch in enumerate((70, 72, 77) if key == 'song' else (77, 82)):
                note('vibe', start + .12 * i, pitch, .37, .15)
        elif key == 'pizza':
            note('bass', start, 48, .20, .34)

    # Ride underneath individual phrases, with an unhurried release at breaths.
    speech = np.asarray(voice, dtype=np.float32).reshape(-1)[:n]
    step = max(1, round(sr * .04))
    if len(speech) < n:
        speech = np.pad(speech, (0, n - len(speech)))
    levels = np.sqrt(np.mean(np.pad(speech, (0, (-n) % step)).reshape(-1, step) ** 2, axis=1))
    if not np.any(levels > 1e-5):
        return np.zeros_like(music)
    active = levels > max(.012, np.max(levels) * .06)
    if not np.any(active):
        active = levels > 1e-5
    ride = np.empty_like(levels)
    held = 0.
    typical_speech = max(.05, np.mean(levels[active]))
    for j, level in enumerate(levels):
        held = max(level, held * .86)
        ride[j] = 1 - .22 * min(1, held / typical_speech)
    music *= np.interp(np.arange(n) / step, np.arange(len(ride)), ride)
    fade_in = min(n, round(sr * .07))
    fade_out = min(n, round(sr * .42))
    music[:fade_in] *= np.linspace(0, 1, fade_in)
    music[-fade_out:] *= np.linspace(1, 0, fade_out)
    power = np.mean(np.pad(music, (0, (-n) % step)).reshape(-1, step) ** 2, axis=1)
    target = .094 * np.sqrt(np.mean(levels[active] ** 2))
    music *= target / max(1e-7, np.sqrt(np.mean(power[active])))
    return music
