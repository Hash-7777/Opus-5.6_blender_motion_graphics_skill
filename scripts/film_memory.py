#!/usr/bin/env python3
# Copyright (c) 2026 Seif Hashish. MIT License.
"""Remembers what every film looked and sounded like, and stops the next one from repeating it.

  python3 scripts/film_memory.py spent                          what recent films used up, trait by trait
  python3 scripts/film_memory.py check plan.json                compares a planned film with the last five
  python3 scripts/film_memory.py look stills/*.png              compares real pictures with every remembered film
  python3 scripts/film_memory.py add plan.json --stills a.png b.png ...   remembers a delivered film

A plan is {"name": "...", "date": "YYYY-MM-DD", "traits": {trait: "a few plain words"}} with all ten
traits: place, light, material, camera, lettering, transitions, story, opening, music, ending.

The gate (exit code 1 when it fails):
  - at least 7 of the 10 traits differ from each of the last five films;
  - place, opening, music and ending each differ from the last film;
  - the colors of the real pictures overlap the last film's by less than 0.60 and any other of the
    last five by less than 0.75.
Two traits count as the same when they share half of the shorter one's words, so a new label on an
old idea is still caught when the plain words are honest. Have someone who has not read the plan
write the traits from the stills, and check those too. --memory FILE uses another memory file.
"""
import argparse, json, os, re, sys
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TRAITS = ['place', 'light', 'material', 'camera', 'lettering', 'transitions', 'story', 'opening', 'music', 'ending']
NEVER_TWICE = ['place', 'opening', 'music', 'ending']
RECENT, MUST_DIFFER, LAST_MAX, ANY_MAX = 5, 7, 0.60, 0.75
SKIP = set('a an the of in on at to and or with from by its it is as for one into then over under that this every each while'.split())

def words(s): return {re.sub(r'(ing|ed|es|s)$', '', w) or w for w in re.findall(r'[a-z0-9]+', s.lower()) if w not in SKIP}
def same(a, b):
    a, b = words(a), words(b)
    return bool(a and b) and len(a & b) / min(len(a), len(b)) >= 0.5

def colors(files):
    """A 64-bin color count averaged over the pictures, and how much of the frame is near black."""
    h, dark = np.zeros(64), 0.0
    for f in files:
        p = np.asarray(Image.open(f).convert('RGB').resize((160, 90)), float) / 255
        q = np.minimum((p * 4).astype(int), 3); h += np.bincount((q @ [16, 4, 1]).ravel(), minlength=64) / 14400
        dark += float((p @ [0.2126, 0.7152, 0.0722] < 0.2).mean())
    return (h / len(files)).round(4).tolist(), round(dark / len(files), 3)
def overlap(a, b): return float(np.minimum(a, b).sum())

def plan_of(path):
    d = json.load(open(path)); gone = [t for t in TRAITS if not d.get('traits', {}).get(t)]
    if gone: sys.exit(f'{path}: these traits are missing: {", ".join(gone)}')
    return d

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('what', choices=['spent', 'check', 'look', 'add']); ap.add_argument('files', nargs='*')
    ap.add_argument('--stills', nargs='*', default=[]); ap.add_argument('--memory', default=os.path.join(HERE, 'memory', 'films.json'))
    a = ap.parse_args(); M = json.load(open(a.memory)); films = sorted(M['films'], key=lambda f: f['date']); recent = films[-RECENT:][::-1]
    if a.what == 'spent':
        print('The eight showcase ideas are spent for everybody: an eye of pins, sand that draws a voice, a room in a globe, a sheet with nobody in it, a watch falling together, a neon word in a puddle, a paper whale, one dot.')
        if not recent: print('No film of your own yet: everything else is open.'); return 0
        for t in TRAITS:
            print(f'\n{t}'); [print(f'  {f["name"]:<24} {f["traits"][t]}') for f in recent]
        return 0
    if a.what == 'check':
        p, bad = plan_of(a.files[0]), 0
        for i, f in enumerate(recent):
            hit = [t for t in TRAITS if same(p['traits'][t], f['traits'][t])]; stop = [t for t in hit if i == 0 and t in NEVER_TWICE]
            fail = len(TRAITS) - len(hit) < MUST_DIFFER or bool(stop); bad += fail
            print(f'{"REPEATS" if fail else "new    "} against {f["name"]:<24} {len(TRAITS) - len(hit)} of 10 differ' + (f'; the same: {", ".join(hit)}' if hit else '') + (f'; must change from the last film: {", ".join(stop)}' if stop else ''))
        print('gate: ' + ('send it back to the idea room' if bad else 'passes')); return int(bool(bad))
    if a.what == 'look':
        h, dark = colors(a.files); bad = 0
        for i, f in enumerate([f for f in films[::-1] if f.get('colors')]):
            o = overlap(h, f['colors']); near = f in recent; fail = near and o > (LAST_MAX if f is recent[0] else ANY_MAX); bad += fail
            print(f'{"REPEATS" if fail else "new    " if near else "older  "} {f["name"]:<24} color overlap {o:.2f}, dark {f["dark"]:.0%}')
        print(f'these pictures: dark {dark:.0%}\ngate: ' + ('change the light, the place or the palette' if bad else 'passes')); return int(bool(bad))
    p = plan_of(a.files[0])
    if any(f['name'] == p['name'] for f in films): sys.exit(f'{p["name"]} is remembered already')
    e = {'name': p['name'], 'date': p['date'], 'traits': {t: p['traits'][t] for t in TRAITS}}
    if a.stills: e['colors'], e['dark'] = colors(a.stills)
    M['films'].append(e); open(a.memory, 'w').write('{"films": [\n' + ',\n'.join(json.dumps(f) for f in sorted(M['films'], key=lambda f: f['date'])) + '\n]}\n'); print(f'remembered {p["name"]}'); return 0

if __name__ == '__main__': sys.exit(main())
