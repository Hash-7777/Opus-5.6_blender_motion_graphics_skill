#!/usr/bin/env python3
# Copyright (c) 2026 Seif Hashish. MIT License.
"""Starts a film folder that already works: three plain shots, a score and the words, ready to be replaced one by one.

  python3 scripts/new_film.py my-film [--where ~/films]

The film remembers where this skill is; set SKILL if you move it. Then, inside the folder:
  python3 cut.py                                      the clock: how long each shot is, and when things happen in it
  python3 sound/score.py                              the sound
  python3 <skill>/scripts/render_film.py glance       the whole film, tiny, with sound, in a minute or two

The starter shows how the parts fit. Its place, its light, its objects and its tune are scaffolding: a film that still
has them has not been made yet.
"""
import argparse, datetime, os, re, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__)); SKILL = os.path.dirname(HERE)
ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument('name'); ap.add_argument('--where', default='.'); a = ap.parse_args()
if not re.fullmatch(r'[\w.-]+', a.name): sys.exit('name the film with letters, digits and dashes')
d = os.path.join(os.path.expanduser(a.where), a.name)
if os.path.exists(d): sys.exit(f'{d} is there already: choose another name')
shutil.copytree(os.path.join(SKILL, 'template', 'film'), d, ignore=shutil.ignore_patterns('__pycache__', '.DS_Store'))
for root, _, files in os.walk(d):
    for f in files:
        p = os.path.join(root, f); s = open(p, encoding='utf-8').read(); t = s.replace('{{SKILL}}', SKILL).replace('{{NAME}}', a.name).replace('{{DATE}}', str(datetime.date.today()))
        if t != s: open(p, 'w', encoding='utf-8').write(t)
print(f'{d} is ready.\n\n  cd "{d}"\n  python3 cut.py && python3 sound/score.py && python3 "{SKILL}/scripts/render_film.py" glance\n\nThen fill in truth.md, and follow {os.path.join(SKILL, "SKILL.md")} from step 1.')
