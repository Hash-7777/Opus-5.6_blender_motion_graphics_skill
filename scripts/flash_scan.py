# Copyright (c) 2026 Seif Hashish. MIT License.
"""Finds one-frame flashes in a folder of rendered frames, before encoding.

    python3 scripts/flash_scan.py frames/ [fps, default 60]

Reads every frame small and in gray, measures how much each differs from the one before, and lists
the frames whose change stands far above their neighbors: a window that flashes for a frame, a
plate that pops in, a take that jumps. It also lists the largest changes of all, which are the
film's hardest cuts: look at each and decide whether it is meant.

Last, it lists lone pictures: a picture unlike both of its neighbors while those two agree with each
other. A movement or a cut never looks like that, so each one is a fault, however small (a shadow
that drops out for a picture, a half-written file). A folder of plain numbers (00001.png) works too.
"""
import glob, sys
import numpy as np
from PIL import Image

folder, fps = sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 60.0
base = folder.rstrip('/'); files = sorted(sum((glob.glob(base + p) for p in ('/f*.jpg', '/f*.png', '/[0-9]*.jpg', '/[0-9]*.png')), []))
files = [f for f in files if '.part' not in f]
prev, older, change, across = None, None, [], []                     # change: picture to picture; across: over the one between them
for f in files:
    im = Image.open(f); im.draft('L', (480, 270))
    a = np.asarray(im.convert('L').resize((240, 135)), np.float32)
    if prev is not None: change.append(float(np.abs(a - prev).mean()))
    if older is not None: across.append(float(np.abs(a - older).mean()))
    prev, older = a, prev
m = np.array(change)
flashes = [i for i in range(3, len(m) - 3) if m[i] > 2.2 and m[i] > 4 * np.median(m[i - 3:i + 4])]
print('frames', len(files))
print('flashes (seconds, change):', [(round((i + 1) / fps, 2), round(float(m[i]), 1)) for i in flashes] or 'none')
print('largest changes:', sorted((round((i + 1) / fps, 2), round(float(m[i]), 1)) for i in np.argsort(m)[-8:]))
lone = [(round((i + 1) / fps, 2), round(float(min(m[i], m[i + 1])), 1), files[i + 1].split('/')[-1]) for i in range(len(m) - 1) if min(m[i], m[i + 1]) > 1.0 and min(m[i], m[i + 1]) > 2.5 * across[i]]
print('lone pictures (seconds, change, file):', lone or 'none')
