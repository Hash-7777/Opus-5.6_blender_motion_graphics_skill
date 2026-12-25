#!/usr/bin/env python3
# Copyright (c) 2026 Seif Hashish. MIT License.
"""The sound of the eight showcase clips: eight pieces that share no key, tempo or instrument. python3 showcase/sound.py [clip ...]"""
import os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '..', 'scripts'))
from sound_kit import Sound, np

def pins():
    s = Sound(5, 1); bump = lambda *k: (lambda u: 30 + sum(a * np.exp(-((u * 5 - t) / w) ** 2) for t, w, a in k)); s.at(0, s.grains(5, bump((.8, .22, 1500), (1.45, .1, 700), (2.24, .14, 1500), (3.08, .1, 600), (3.67, .05, 1600), (3.88, .08, 1600), (4.62, .16, 1400)), (1300, 4200), .003), .32, 0, .2, 'fx')
    s.pad(0, 4.4, ['C2', 'G2', 'Db3'], .42, .8, .6, 1.3); s.at(.45, s.whoosh(.62, 80, 700, .9), .35, 0, .2); s.at(1.03, s.impact(33, 1.1), .85, 0, .3); [s.at(t, s.struck(n, 'stone'), .35, p, .8) for t, n, p in ((1.52, 'C3', -.7), (2.36, 'Db3', .7), (3.18, 'C3', 0))]; s.at(3.66, s.impact(52, .25, .6), .55, 0, .2); s.at(3.95, s.drum(44, .5), .5, 0, .4); s.strings(3.0, 4.5, ['G3', 'Db4'], .10, .9, .4); return s
def flat():
    s = Sound(5, 2); B = .5; s.at(.5, s.kick(55), .9); s.at(.5, s.pluck('E3', .2, 2), .3); s.at(1.0, s.whoosh(.3, 300, 3000, .4), .30); s.at(1.0, s.kick(), .8)
    for i, n in enumerate(('E4', 'G4', 'B4', 'E5')): s.at(1.28 + i * .125, s.struck(n, 'wood', .2), .55, -.6 + i * .4, .15); s.at(1.28 + i * .125, s.pluck(n, .16, 2.5), .22, -.6 + i * .4)
    for i in range(4, 9): s.at(i * B, s.kick(), .75)
    for i in range(3, 9): s.at(i * B + .25, s.hat(.04), .13, .3)
    for i in (5, 7): s.at(i * B, s.clap(), .30, 0, .2)
    for i, n in enumerate(('E2', 'E2', 'G2', 'E2', 'A2', 'B2', 'D3', 'B2')): s.at(2.5 + i * .25, s.synth(n, .14, 900), .32)
    for b in (3.0, 3.5, 4.0): [s.at(b + j * .02, s.click(1100 + 260 * j), .22, -.8 + j * .32, .1, 'fx') for j in range(6)]; [s.at(b, s.synth(n, .12, 2600), .10) for n in ('E4', 'G4', 'B4', 'D5')]
    s.at(4.32, s.whoosh(.42, 2600, 400, .3), .28); s.at(4.88, s.pluck('E5', .12, 3), .35); return s
def sand():
    s = Sound(5, 3); V = ((0, 'oh', 'ah', ('G3',)), (1.25, 'ee', 'eh', ('D4',)), (2.5, 'ah', 'ah', ('B3',)), (3.75, 'oo', 'oh', ('E4',)))
    for t, a, b, n in V: s.choir(t + .01, t + .92, n, .95, a, .05, .30, b, True); s.choir(t + .04, t + .9, [{'G3': 'G2', 'D4': 'B2', 'B3': 'E2', 'E4': 'C3'}[n[0]]], .30, 'oo', .1, .3); s.at(t, s.struck({'G3': 'G4', 'D4': 'D5', 'B3': 'B4', 'E4': 'E5'}[n[0]], 'steel', .02), .06, 0, .7)
    s.at(0, s.grains(5, lambda u: 90 + 2600 * np.exp(-((u * 5) % 1.25) * 5), (4200, 11000), .0015), .20, 0, .1, 'fx'); return s
def watch():
    s = Sound(5, 4); s.pad(0, 4.6, ['A3', 'E4', 'B4', 'C#5'], .16, .9, .4, 2.0)
    for i, (t, n, m) in enumerate(((.55, 'A4', 'gold'), (.80, 'C#5', 'gold'), (1.00, 'E5', 'gold'), (1.20, 'F#5', 'gold'), (1.38, 'A5', 'steel'), (1.60, 'E4', 'steel'), (1.80, 'A4', 'steel'), (2.00, 'B5', 'glass'), (2.18, 'C#5', 'steel'))): s.at(t, s.struck(n, m, .12), .26, (-1) ** i * .35, .35, 'fx'); s.at(t, s.click(900 + 90 * i), .20, (-1) ** i * .35, .1, 'fx')
    for k in range(5): s.at(2.22 + k * .05, s.click(3000 + 200 * k), .20, -.4 + .2 * k, .2, 'fx')
    for k in range(11): s.at(2.35 + k / 6, s.tick(3100 if k % 2 else 2500), .30, .1 if k % 2 else -.1, .18, 'fx')
    [s.at(2.35 + k * .5, s.piano(n, .9), .30, 0, .4) for k, n in enumerate(('A3', 'E4', 'C#4', 'F#4'))]; s.at(4.2, s.whoosh(.7, 500, 5200, .55), .20, 0, .3); [s.at(4.28 + k * .055, s.struck(n, 'glass', .03), .12, .6 - k * .15, .6) for k, n in enumerate(('C#6', 'B5', 'A5', 'F#5', 'E5', 'C#5', 'B4', 'A4'))]; return s
def paper():
    s = Sound(5, 5); up = ('F4', 'A4', 'C5', 'D5', 'F5', 'A5', 'G5', 'F5', 'D5', 'C5', 'A4', 'G4')
    for i in range(20): s.at(i * .25, s.pluck(('F3', 'C4', 'A3', 'C4', 'Bb2', 'F3', 'D4', 'F3', 'C3', 'G3', 'E4', 'G3', 'F3', 'C4', 'A3', 'C4', 'F3', 'C4', 'A3', 'C4')[i], .30, 1.4), .30, .25 * (-1) ** i, .12)
    [s.at(1.0 + i * .1875, s.struck(n, 'wood', .02), .30, -.6 + i * .11, .35) for i, n in enumerate(up)]; [s.at(1.0 + i * .1875, s.struck(n, 'glass', 0), .10, -.6 + i * .11, .5) for i, n in enumerate(up)]
    for i in range(10): s.at(i * .5 + .25, s.brush(), .07, .3)
    for t, g in ((1.05, .5), (2.92, .62)): s.at(t, s.grains(.7, lambda u: 700 * (1 - u) ** 2, (900, 3800), .006), g * .6, -.4 if t < 2 else .4, .15, 'fx'); s.at(t - .06, s.cloth(.4, 2), g * .7, -.4 if t < 2 else .4, .1, 'fx')
    s.at(0, s.cloth(5, 10), .07, 0, 0, 'fx'); return s
def neon():
    s = Sound(5, 6); s.at(0, s.rain(5), .42, 0, .05, 'fx'); on = np.ones(int(4.72 * 48000)); t = np.arange(len(on)) / 48000
    for t0 in (0, .10, .23, .36, .50):
        for a, b, v in ((0, .05, .8), (.05, .13, .0), (.13, .17, .6), (.17, .28, .05), (.28, .36, 1.6)): on[(t >= t0 + a) & (t < t0 + b)] *= .55 + .45 * v
        s.at(t0, s.click(2300), .30, 0, .4, 'fx'); s.at(t0 + .28, s.click(1500), .42, 0, .5, 'fx')
    s.at(0, s.buzz(4.72) * np.minimum(on, 1.3) * (.35 + .65 * np.clip((t - 1.5) / 1.2, 0, 1)), .12, .1, .1, 'fx'); s.at(.92, s.drop(430), .55, 0, .9, 'fx'); [s.at(q, s.drop(f), .16, p, .8, 'fx') for q, f, p in ((.3, 900, .7), (1.4, 760, -.6), (3.1, 1000, .5), (3.9, 820, -.7))]
    s.pad(0, 1.6, ['F#1', 'C#2'], .45, .5, .6, 1.5); s.at(1.45, s.whoosh(1.3, 90, 1300, .92), .40, 0, .3); s.at(2.72, s.impact(30, 1.2, .2), .70, 0, .4); s.held(2.72, 4.55, ['F#2', 'C#3', 'A3', 'E4', 'G#4'], .55, .03, .3, lambda f, v, t: sum(np.sin(2 * np.pi * f * (1 + (v - 1) * .004) * k * t + v) / k / (1 + (f * k / (500 + 1500 * np.exp(-t * 1.3))) ** 2) for k in range(1, 20) if f * k < 14000)); s.at(4.72, s.click(700), .5, 0, .7, 'fx'); return s
def globe():
    s = Sound(5, 7); w = np.sin(np.pi * np.clip((np.arange(int(3.6 * 48000)) / 48000) / 3.6, 0, 1)) ** 2; s.at(.9, s.hiss(3.6, 250, 1100) * w, .16, 0, .3, 'fx')
    tune = (('G5', 0), ('E5', .417), ('C5', .833), ('D5', 1.25), ('G5', 1.667), ('B4', 2.083), ('C5', 2.5), ('E5', 2.917), ('A5', 3.333), ('G5', 3.75), ('D5', 4.167), ('B4', 4.583)); [s.at(t, s.struck(n, 'bell', .06), .17, .2 * (-1) ** i, .55) for i, (n, t) in enumerate(tune)]; [s.at(t + .208, s.struck(n, 'glass', .02), .06, -.3, .5) for n, t in (('C6', .0), ('G5', .833), ('B5', 1.667), ('E6', 2.5), ('C6', 3.333), ('F5', 4.167))]
    for t, c in ((0, ['C3', 'G3', 'E4']), (1.25, ['G2', 'D3', 'B3']), (2.5, ['A2', 'E3', 'C4']), (3.75, ['G2', 'F3', 'B3'])): s.strings(t, t + 1.05, c, .22, .30, .35, .8)
    s.at(1.75, s.struck('C7', 'glass', 0), .10, 0, 1.0); s.at(3.45, s.whoosh(.6, 200, 900, .5), .16, 0, .2); return s
def silk():
    s = Sound(5, 8, 0); s.at(0, s.cloth(1.5, 3), .24, 0, .2, 'fx'); s.at(1.35, s.cloth(2.35, 6), .36, 0, .25, 'fx'); s.strings(0, 3.70, ['D2', 'D3', 'A3'], .40, .5, .02, 1.0); s.choir(.6, 3.70, ['F4', 'A4', 'D5'], .32, 'oo', 1.1, .02, 'ah'); [s.at(t, s.piano(n, 1.4), .34, 0, .5) for t, n in ((0, 'D4'), (.62, 'F4'), (1.25, 'A4'), (1.88, 'G4'), (2.5, 'Bb4'), (3.12, 'A4'))]
    s.silence(3.60, 3.86); s.at(3.84, s.cloth(.75, 2), .30, 0, .15, 'fx'); s.at(4.30, s.impact(60, .18, .5), .16, 0, .3, 'fx'); s.at(4.36, s.piano('D3', 1.0), .22, 0, .8); return s

ALL = dict(pins=pins, flat=flat, sand=sand, watch=watch, paper=paper, neon=neon, globe=globe, silk=silk)
if __name__ == '__main__':
    for k in sys.argv[1:] or ALL: ALL[k]().save(os.path.join(H, k, 'sound.wav'), loop=k not in ('silk', 'flat'), hall=dict(pins=2.4, neon=2.8, silk=3.2, globe=2.2).get(k, 1.4))
