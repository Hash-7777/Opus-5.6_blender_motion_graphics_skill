# Copyright (c) 2026 Seif Hashish. MIT License.
"""The sound of the film, on the same clock as the picture. Write your own piece: key, tempo, players, pulse."""
import json, os, sys
sys.path.insert(0, os.path.join(os.environ.get('SKILL', r'{{SKILL}}'), 'scripts'))
from sound_kit import Sound
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); C, T = (json.load(open(os.path.join(F, n))) for n in ('cut.json', 'timing.json'))
at = {s['name']: s['start'] for s in C['shots']}; end = C['frames'] / C['fps']
s = Sound(end, seed=1)
s.at(at['open'] + T['open']['strike'], s.struck('D3', 'stone', .3), .8, 0, .4, 'fx'); s.at(at['open'] + T['open']['strike'], s.impact(60, .15), .4, bus='fx')
s.pad(at['open'] + .6, at['turn'] + T['turn']['light'], ['D3', 'A3', 'E4'], .25)
s.at(at['turn'] + T['turn']['light'], s.impact(36, .8), .6, 0, .3); s.pad(at['turn'] + T['turn']['light'], end - .8, ['G2', 'D3', 'B3', 'F#4'], .4, .1)
for i, n in enumerate(('D5', 'B4', 'F#4', 'A4', 'D5')): s.at(at['end'] + i * .5, s.piano(n), .3, 0, .5)
for shot in C['shots']:                                # the lines of a voice, if there is one
    for k, t in shot['lines']: s.speak(t, os.path.join(F, 'voice', 'raw', k + '.wav'))
s.save(os.path.join(F, 'sound', 'film.wav'), fade=.6)
