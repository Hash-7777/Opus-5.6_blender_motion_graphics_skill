#!/usr/bin/env python3
# Copyright (c) 2026 Seif Hashish. MIT License.
"""A studio in one file: instruments, sounds of things, a room, and a master. Every note is computed, so a score is
original, needs no license, and lands exactly on the picture.

    import sys; sys.path.insert(0, '<skill>/scripts')
    from sound_kit import Sound, note
    s = Sound(5.0, seed=3)                              # five seconds; the seed makes noise repeat the same way
    s.pad(0, 4, ['D3', 'A3', 'F4'], gain=.2)            # places a chord from second 0 to 4
    s.at(1.5, s.impact(), gain=.8)                      # places one sound at one moment
    s.at(2.0, s.struck('A5', 'glass'), gain=.2, pan=.3, room=.5)
    s.duck([(1.5, .4)])                                 # the music steps back for a moment
    s.save('sound/film.wav')                            # stereo, 48 kHz, -14 LUFS, true peak under -1 dBTP

  tones     struck(note, 'gold' 'glass' 'wood' 'bell' 'steel' 'stone')  pluck  piano  bass  synth  pad  strings  choir(vowel)
  rhythm    kick  drum  hat  brush  clap  tick
  picture   impact  whoosh  riser  rain  hiss  grains  cloth  buzz  drop  click
  buses     music (default), fx (sounds of things), voice (never ducked)

Write a new score for every film: its own tempo, key, chords, instruments and pulse. This file holds the players, not
the piece. Needs numpy and scipy, and ffmpeg for the master.
"""
import math, os, re, subprocess, sys, tempfile, wave
import numpy as np
from scipy.signal import butter, fftconvolve, sosfilt

SR = 48000
NAMES = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}
MATTER = {                                   # partials of struck things: (ratio, loudness, seconds until it is a third as loud)
    'gold': ((1, 1, .55), (2.003, .30, .40), (2.76, .34, .22), (5.40, .16, .09), (8.93, .06, .04)),
    'glass': ((1, 1, .60), (1.004, .5, .60), (2.32, .25, .30), (4.25, .16, .16), (6.63, .08, .08)),
    'bell': ((.5, .5, 2.6), (1, 1, 1.9), (1.19, .55, 1.3), (1.5, .35, 1.0), (2, .5, .9), (2.74, .22, .5), (4.1, .12, .25)),
    'wood': ((1, 1, .07), (2.57, .45, .035), (4.95, .22, .018), (7.8, .10, .010)),
    'steel': ((1, 1, .22), (2.76, .7, .16), (5.40, .5, .10), (8.93, .35, .06), (13.3, .2, .03)),
    'stone': ((1, 1, .030), (1.83, .6, .022), (3.1, .35, .014), (5.7, .2, .008)),
}
VOWEL = {'ah': (720, 1150, 2700), 'oh': (460, 820, 2600), 'ee': (290, 2300, 3000), 'oo': (320, 760, 2400), 'eh': (560, 1800, 2550)}


def note(n):
    """'A4', 'C#3', 'Bb2' or a number (60 is middle C) to hertz."""
    if isinstance(n, str):
        m = re.fullmatch(r'([A-G])([#b]?)(-?\d)', n)
        if not m: raise ValueError(f'not a note: {n}')
        n = NAMES[m[1]] + {'#': 1, 'b': -1, '': 0}[m[2]] + 12 * (int(m[3]) + 1)
    return 440 * 2 ** ((n - 69) / 12)


def secs(d): return np.arange(int(d * SR)) / SR
def norm(x): return x / (np.abs(x).max() + 1e-12)
def band(x, lo, hi): return sosfilt(butter(2, [lo, min(hi, SR / 2.1)], 'band', fs=SR, output='sos'), x, axis=0)
def low(x, f): return sosfilt(butter(2, f, 'low', fs=SR, output='sos'), x, axis=0)
def high(x, f): return sosfilt(butter(2, f, 'high', fs=SR, output='sos'), x, axis=0)


def sweep(x, f, width=.5, step=512):
    """A band that moves: f is its middle in hertz, one value for every sample or a function of 0 to 1."""
    out = np.zeros(len(x) + 4 * step); w = np.hanning(4 * step)
    for i in range(0, len(x), step):
        u = i / max(1, len(x)); m = float(f(u)); a = x[i:i + 4 * step]; S = np.fft.rfft(a * w[:len(a)], 4 * step); q = np.fft.rfftfreq(4 * step, 1 / SR)
        S *= np.exp(-(np.log2(np.maximum(q, 1) / m) / width) ** 2); out[i:i + 4 * step] += np.fft.irfft(S)
    return out[:len(x)] / 2


class Sound:
    def __init__(s, seconds, seed=1, tail=0.0):
        s.T = seconds + tail; s.n = int(s.T * SR); s.rng = np.random.default_rng(seed)
        s.bus = {k: np.zeros((s.n, 2)) for k in ('music', 'fx', 'voice')}; s.wet = np.zeros((s.n, 2)); s.marks = []

    def noise(s, d): return s.rng.standard_normal(int(d * SR))

    def at(s, t, x, gain=1.0, pan=0.0, room=0.0, bus='music'):
        """One sound at one moment. pan from -1 to 1; room is how much of it the walls hear."""
        i = int(round(t * SR))
        if i < 0: x = x[-i:]; i = 0
        x = x[:max(0, s.n - i)]
        if not len(x): return
        a = (pan + 1) * math.pi / 4; y = x * gain if x.ndim == 2 else np.stack([x * math.cos(a), x * math.sin(a)], 1) * gain * 1.41
        s.bus[bus][i:i + len(y)] += y; s.wet[i:i + len(y)] += y * room

    # ------------------------------------------------------------ tones
    def struck(s, n, matter='glass', hard=.05):
        f0 = note(n); P = MATTER[matter]; t = secs(max(p[2] for p in P) * 6)
        y = sum(a * np.sin(2 * np.pi * f0 * r * t + s.rng.uniform(0, .6)) * np.exp(-t / d) for r, a, d in P if f0 * r < 18000) * (1 - np.exp(-t * 2500))
        return norm(y + hard * high(s.noise(len(t) / SR), 1800) * np.exp(-t * 420)) * np.minimum(1, np.arange(len(t))[::-1] / 900)

    def pluck(s, n, d=.5, bright=1.0):
        f0 = note(n); t = secs(d * 4); return norm(sum(np.sin(2 * np.pi * f0 * k * t) / k * np.exp(-t * (1 / d + k * 4.0 / bright)) for k in range(1, 16) if f0 * k < 16000) * (1 - np.exp(-t * 900)))

    def piano(s, n, d=1.6, soft=.6):
        """A felt piano: three strings a hair apart, a hammer in cloth."""
        f0 = note(n); t = secs(d * 2.5); y = 0
        for c in (-.0006, 0, .0007):
            for k in range(1, 12):
                f = f0 * (1 + c) * k * math.sqrt(1 + .0004 * k * k)
                if f < 9000: y = y + np.sin(2 * np.pi * f * t + s.rng.uniform(0, 6)) / k ** (1.2 + soft) * np.exp(-t * (1 / d + k * .7))
        return norm(y * (1 - np.exp(-t * (260 - 150 * soft))) + .05 * low(s.noise(len(t) / SR), 900) * np.exp(-t * 70)) * np.minimum(1, np.arange(len(t))[::-1] / 2400)

    def bass(s, n, d=.4, open_=1.0): return s.pluck(n, d, open_ * .8)

    def synth(s, n, d, cut=1800, rise=.01, fall=.2):
        f0 = note(n); t = secs(d + fall); y = sum(np.sin(2 * np.pi * f0 * c * k * t + 9 * c * k) / k / (1 + (f0 * k / cut) ** 2) for k in range(1, 24) if f0 * k < 16000 for c in (.9975, 1.0025))
        return norm(y) * np.minimum(1, t / rise) * np.clip((d + fall - t) / fall, 0, 1)

    def held(s, t0, t1, notes, gain, rise, fall, voice, wide=.75, room=.35, bus='music'):
        t = secs(t1 - t0 + fall); e = np.clip(t / rise, 0, 1) ** 1.5 * np.clip((t[-1] - t) / fall, 0, 1) ** 1.5
        for n in notes:
            for v in range(3): s.at(t0, voice(note(n), v, t) * e, gain / 3 / len(notes) ** .5, (v - 1) * wide, room, bus)

    def pad(s, t0, t1, notes, gain=.2, rise=1.0, fall=1.2, dark=1.7):
        """Slow glass: each note three voices a hair apart, each with its own breath."""
        s.held(t0, t1, notes, gain, rise, fall, lambda f, v, t: sum(np.sin(2 * np.pi * f * (1 + (v - 1) * .0032) * k * t + s.rng.uniform(0, 6.28)) / k ** dark for k in range(1, 6)) * (.78 + .22 * np.sin(2 * np.pi * s.rng.uniform(.07, .22) * t + s.rng.uniform(0, 6))))

    def strings(s, t0, t1, notes, gain=.2, rise=.5, fall=.8, bright=1.0):
        def bow(f, v, t):
            ph = 2 * np.pi * np.cumsum(f * (1 + (v - 1) * .002) * (1 + .003 * np.sin(2 * np.pi * (5.1 + v * .3) * t + v) * np.minimum(1, t / .8))) / SR
            return sum(np.sin(k * ph) / k ** (1.15 / bright) for k in range(1, 14) if f * k < 12000) / 2.4
        s.held(t0, t1, notes, gain, rise, fall, bow)

    def choir(s, t0, t1, notes, gain=.2, vowel='ah', rise=.25, fall=.5, to=None, solo=False):
        """Throats on a vowel; 'to' slides to a second one while it is held."""
        A, B = VOWEL[vowel], VOWEL[to or vowel]
        def sing(f, v, t):
            f = f * (1 + s.rng.uniform(-.004, .004) * (not solo)); ph = 2 * np.pi * np.cumsum(f * (1 + .0045 * np.sin(2 * np.pi * (5.2 + v * .25) * t + v * 2) * np.clip((t - .15) / .5, 0, 1))) / SR; u = np.clip(t / max(.05, t1 - t0), 0, 1); y = 0
            for k in range(1, 26):
                if f * k > 9000: break
                g = sum(w * np.exp(-((f * k - (a + (b - a) * u)) / (90 + .11 * a)) ** 2) for a, b, w in zip(A, B, (1, .6, .28))) + .035; y = y + np.sin(k * ph) / k ** .55 * g
            return y
        s.held(t0, t1, notes, gain, rise, fall, sing, .15 if solo else .8, .55)

    # ------------------------------------------------------------ rhythm
    def kick(s, f=47): t = secs(.45); return norm(np.sin(2 * np.pi * (f * t + 1.7 * (1 - np.exp(-t * 34)))) * np.exp(-t / .095) + .05 * band(s.noise(.45), 1500, 5000) * np.exp(-t * 160))
    def drum(s, f=52, d=.5): t = secs(d * 4); return norm(np.sin(2 * np.pi * (f * t + 2.2 * (1 - np.exp(-t * 26)))) * np.exp(-t / d) + .22 * band(s.noise(d * 4), 90, 700) * np.exp(-t * 16) + .06 * band(s.noise(d * 4), 1200, 4500) * np.exp(-t * 60))
    def hat(s, d=.05): t = secs(d * 4); return norm(high(s.noise(d * 4), 7000) * np.exp(-t / d * 1.4))
    def brush(s): t = secs(.3); return norm(band(s.noise(.3), 1700, 6500) * np.exp(-t * 26) * (1 - np.exp(-t * 220)))
    def clap(s): t = secs(.35); e = sum(np.where(t >= a, np.exp(-(t - a) * b), 0) for a, b in ((0, 160), (.011, 160), (.023, 26))); return norm(band(s.noise(.35), 900, 5200) * e)
    def tick(s, f=2600): return s.struck(69 + 12 * math.log2(f / 440), 'steel', .3)[:int(.09 * SR)] * np.linspace(1, 0, int(.09 * SR))

    # ------------------------------------------------------------ the picture
    def click(s, f=1800): t = secs(.03); return norm(np.sin(2 * np.pi * f * t) * np.exp(-t * 320) + .5 * high(s.noise(.03), 2500) * np.exp(-t * 700))
    def impact(s, f=38, d=.9, dirt=.35): t = secs(d * 3); return norm(np.sin(2 * np.pi * (f * t + 3 * (1 - np.exp(-t * 16)))) * np.exp(-t / d * 1.6) + dirt * low(s.noise(d * 3), 420) * np.exp(-t * 7) + dirt * .4 * band(s.noise(d * 3), 700, 3800) * np.exp(-t * 26))
    def whoosh(s, d=.6, lo=250, hi=2600, peak=.6):
        t = secs(d); u = t / d; e = np.where(u < peak, (u / peak) ** 2.4, np.clip((1 - u) / (1 - peak), 0, 1) ** 1.6); return norm(sweep(s.noise(d), lambda q: lo * (hi / lo) ** math.sin(math.pi * min(1, q / peak / 2 if q < peak else .5 + (q - peak) / (1 - peak) / 2)), .9) * e)
    def riser(s, d=1.5, n='A3', up=12): t = secs(d); u = t / d; f = note(n) * 2 ** (u ** 1.5 * up / 12); return norm((sum(np.sin(2 * np.pi * np.cumsum(f * c) / SR) for c in (1, 1.006, 2.003)) * .25 + sweep(s.noise(d), lambda q: 400 * 14 ** q, .7) * 3) * u ** 2.4)
    def hiss(s, d, lo=2500, hi=9000): return norm(band(s.noise(d), lo, hi))
    def rain(s, d, drops=260):
        y = band(s.noise(d), 900, 9000) * .10
        for i in range(int(drops * d)): f = s.rng.uniform(1500, 5200); a = s.rng.integers(0, len(y) - 900); t = np.arange(900) / SR; y[a:a + 900] += np.sin(2 * np.pi * f * t) * np.exp(-t * s.rng.uniform(180, 600)) * s.rng.exponential(.10)
        return norm(y)
    def grains(s, d, rate, f=(2400, 7600), long=.004):
        """A crowd of small clicks; rate is how many a second, as a number or a function of 0 to 1."""
        y = np.zeros(int(d * SR) + 2400); step = .01
        for k in range(int(d / step)):
            for _ in range(s.rng.poisson((rate(k * step / d) if callable(rate) else rate) * step)): a = int((k + s.rng.random()) * step * SR); t = np.arange(1400) / SR; y[a:a + 1400] += np.sin(2 * np.pi * s.rng.uniform(*f) * t) * np.exp(-t / long) * s.rng.uniform(.2, 1)
        return norm(y)
    def cloth(s, d, flaps=5): t = secs(d); e = .35 + .65 * np.abs(np.sin(np.pi * flaps / d * t)) ** 3; return norm(band(s.noise(d), 260, 3200) * e * np.sin(np.pi * t / d) ** .7)
    def buzz(s, d, f=100): t = secs(d); return norm(sum(np.sin(2 * np.pi * f * k * t + k) / k ** .7 for k in (1, 2, 3, 4, 6, 8, 12, 17, 24)) * (.8 + .2 * low(s.noise(d), 12) / .02 * .02) + .4 * band(s.noise(d), 3000, 8000))
    def drop(s, f=620): t = secs(.22); return norm(np.sin(2 * np.pi * np.cumsum(f * (1 + 1.1 * np.clip((t - .015) / .06, 0, 1))) / SR) * np.exp(-t * 30) * (1 - np.exp(-t * 900)))

    # ------------------------------------------------------------ the desk
    def duck(s, moments, depth=.55, back=.35, bus='music'):
        """The music steps back at each (second, how long) and returns."""
        g = np.ones(s.n)
        for t, d in moments: a = np.arange(s.n) / SR - t; g = np.minimum(g, 1 - depth * np.clip((a + .03) / .03, 0, 1) * np.clip(1 - (a - d) / back, 0, 1))
        s.bus[bus] *= g[:, None]
    def silence(s, t0, t1, buses=('music', 'fx'), wet=True):
        """Nothing at all between two moments: the strongest thing a score can do."""
        a = np.arange(s.n) / SR; g = 1 - np.clip((a - t0) / .012, 0, 1) * np.clip((t1 - a) / .012, 0, 1)
        for b in buses: s.bus[b] *= g[:, None]
        if wet: s.wet *= g[:, None]
    def speak(s, t, path, gain=1.0):
        """A voice clip; the music is ducked by save()."""
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout; x = np.frombuffer(raw, '<f4').astype(float); r = np.sqrt((x[np.abs(x) > .02] ** 2).mean()); s.at(t, x / r * .13, gain, bus='voice')
    def save(s, path, lufs=-14.0, hall=1.6, size=.30, loop=False, fade=0.0):
        k = secs(hall); ir = np.stack([band(s.rng.standard_normal(len(k)), 180, 6500) * np.exp(-k / hall * 6.9) for _ in (0, 1)], 1); ir /= np.sqrt((ir ** 2).sum(0)); wet = fftconvolve(s.wet, ir, axes=0)
        if loop: extra = wet[s.n:]; wet[:len(extra)] += extra                          # the end of the room rings on into the beginning
        v = s.bus['voice']; talk = np.clip(np.sqrt(np.convolve((v ** 2).sum(1), np.ones(4800) / 4800, 'same')) / .03, 0, 1); w = np.hanning(int(.36 * SR)); talk = np.convolve(talk, w / w.sum(), 'same')[:, None]
        m = s.bus['music'] + wet[:s.n] * size; m = m * 10 ** (-6 * talk / 20) - band(m, 900, 4200) * .35 * talk if talk.max() > 0 else m; x = m + s.bus['fx'] * (1 - .3 * talk) + v
        if fade: x *= np.clip((s.n - np.arange(s.n)) / (fade * SR), 0, 1)[:, None]
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True); raw = tempfile.mktemp('.wav'); write(raw, x / np.abs(x).max() * .5)
        for ceiling in (.80, .74, .66):
            I = measure(raw)[0]; subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', raw, '-af', f'volume={lufs - I}dB,aresample=192000,alimiter=limit={ceiling}:attack=3:release=60:level=false,aresample={SR}', '-ar', str(SR), path], check=True); I2, P = measure(path)
            if P <= -1.0: break
        os.remove(raw); print(f'{os.path.basename(path)}: {s.T:.1f} s, {I2:.1f} LUFS, true peak {P:.1f} dBTP'); return path


def write(path, x):
    with wave.open(path, 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x, -1, 1) * 32767).astype('<i2').tobytes())
def measure(path):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', path, '-af', 'ebur128=peak=true:framelog=quiet', '-f', 'null', '-'], capture_output=True, text=True).stderr.split('Summary')[-1]
    return float(re.search(r'I:\s*(-?[\d.]+)', r)[1]), float(re.search(r'Peak:\s*(-?[\d.]+|-inf)', r)[1])


if __name__ == '__main__': print(__doc__)
