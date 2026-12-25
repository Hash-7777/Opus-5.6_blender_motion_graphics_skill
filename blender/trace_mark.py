#!/usr/bin/env python3
# Copyright (c) 2026 Seif Hashish. MIT License.
"""Trace a logo's alpha (or its brightness) into smooth outlines Blender can extrude.

  python3 trace_mark.py logo.png mark.json [--detail 1.2] [--min-area 60] [--luma]

Writes {"width","height","pieces":[{"outer":[[x,y]..],"holes":[[[x,y]..]..],"area","center"}]},
centered on the mark, one unit tall, y up. Each piece is one connected part of the mark, so a scene
can move, light or place every part on its own. Needs numpy and Pillow.
"""
import argparse, json, sys
from collections import deque
import numpy as np
from PIL import Image

sys.setrecursionlimit(20000)
ap = argparse.ArgumentParser()
ap.add_argument('src'); ap.add_argument('out')
ap.add_argument('--detail', type=float, default=1.2, help='how far, in traced pixels, a point may sit off the line')
ap.add_argument('--min-area', type=float, default=60)
ap.add_argument('--cells', type=int, default=0, help='cut the mark into about this many parts, for a sculpture whose parts stand apart')
ap.add_argument('--seed', type=int, default=1)
ap.add_argument('--luma', action='store_true', help='trace brightness instead of alpha')
a = ap.parse_args()
im = Image.open(a.src).convert('RGBA')
g = im.convert('L') if a.luma else im.getchannel('A')
g = g.crop(g.getbbox())
k = 1400 / max(g.size); g = g.resize((round(g.width * k), round(g.height * k)), Image.LANCZOS)
v = np.pad(np.asarray(g, float) / 255, 2); H, W = v.shape

def trace(v):
    # marching squares: every crossing of the half level, joined into closed loops, inside on the left
    nxt = {}
    def cross(y0, x0, y1, x1):
        p, q = v[y0, x0], v[y1, x1]; t = (0.5 - p) / (q - p)
        return (round(x0 + (x1 - x0) * t, 4), round(y0 + (y1 - y0) * t, 4))
    b = v >= 0.5
    code = b[:-1, :-1] * 8 + b[:-1, 1:] * 4 + b[1:, 1:] * 2 + b[1:, :-1] * 1
    SEG = {1: 'LB', 2: 'BR', 3: 'LR', 4: 'RT', 6: 'BT', 7: 'LT', 8: 'TL', 9: 'TB', 11: 'TR', 12: 'RL', 13: 'RB', 14: 'BL'}
    for y, x in zip(*np.nonzero((code > 0) & (code < 15))):
        c = code[y, x]
        e = {'T': lambda: cross(y, x, y, x + 1), 'B': lambda: cross(y + 1, x, y + 1, x + 1),
             'L': lambda: cross(y, x, y + 1, x), 'R': lambda: cross(y, x + 1, y + 1, x + 1)}
        pairs = ['LT', 'RB'] if c == 5 else ['TR', 'BL'] if c == 10 else [SEG[c]]
        for s in pairs: nxt.setdefault(e[s[0]](), []).append(e[s[1]]())
    loops = []
    while nxt:
        p0 = next(iter(nxt)); loop = [p0]; p = p0
        while p in nxt:
            q = nxt[p].pop()
            if not nxt[p]: del nxt[p]
            if q == p0: break
            loop.append(q); p = q
        if len(loop) > 8: loops.append(np.array(loop))

    def area(p): x, y = p.T; return 0.5 * float(np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y))
    def smooth(p, n=5):
        for _ in range(n): p = 0.25 * np.roll(p, 1, 0) + 0.5 * p + 0.25 * np.roll(p, -1, 0)
        return p
    def simplify(p, eps):                      # Douglas-Peucker on an open run
        if len(p) < 3: return p
        d = p[-1] - p[0]; n = np.hypot(*d) or 1e-9
        dist = np.abs(d[0] * (p[:, 1] - p[0, 1]) - d[1] * (p[:, 0] - p[0, 0])) / n
        i = int(dist.argmax())
        return np.vstack([p[0], p[-1]]) if dist[i] < eps else np.vstack([simplify(p[:i + 1], eps)[:-1], simplify(p[i:], eps)])
    def inside(pt, poly):
        x, y = pt; px, py = poly.T; qx, qy = np.roll(px, -1), np.roll(py, -1); c = (py > y) != (qy > y)
        return bool(np.sum(c & (x < (qx - px) * (y - py) / np.where(qy == py, 1e-9, qy - py) + px)) % 2)

    loops = [smooth(l) for l in loops if abs(area(l)) > a.min_area]
    sign = np.sign(area(max(loops, key=lambda l: abs(area(l)))))
    outer = [l for l in loops if np.sign(area(l)) == sign]; holes = [l for l in loops if np.sign(area(l)) != sign]
    def norm(l):
        h = len(l) // 2; s = np.vstack([simplify(l[:h + 1], a.detail)[:-1], simplify(np.vstack([l[h:], l[:1]]), a.detail)[:-1]])
        return [[round(float((x - W / 2) / H), 5), round(float((H / 2 - y) / H), 5)] for x, y in s]
    pieces = []
    for o in sorted(outer, key=lambda l: -abs(area(l))):
        hs = [h for h in holes if inside(h[0], o) and not any(inside(h[0], q) and abs(area(q)) < abs(area(o)) for q in outer if q is not o)]
        n = norm(o); c = np.mean(n, 0)
        pieces.append({'outer': n, 'holes': [norm(h) for h in hs], 'area': round(abs(area(o)) / H / H, 6), 'center': [round(float(z), 4) for z in c]})
    return pieces

if a.cells:
    # cells round spread-out points on the ink itself; each overlaps its neighbors by two pixels so
    # no seam shows when the parts line up
    rng = np.random.default_rng(a.seed); ys, xs = np.nonzero(v > 0.5); pts = np.stack([ys, xs], 1).astype(float)
    pick = [pts[rng.integers(len(pts))]]
    while len(pick) < a.cells:
        d = np.min([np.hypot(*(pts - q).T) for q in pick], 0); far = np.nonzero(d > d.max() * 0.82)[0]
        pick.append(pts[rng.choice(far)])
    # grown along the strokes, not across the gaps, so every part is one piece a rod could hold
    ink = v > 0.02; lab = np.full((H, W), -1, np.int16); q = deque()
    for i, (y, x) in enumerate(pick): lab[int(y), int(x)] = i; q.append((int(y), int(x)))
    while q:
        y, x = q.popleft()
        for yy, xx in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
            if ink[yy, xx] and lab[yy, xx] < 0: lab[yy, xx] = lab[y, x]; q.append((yy, xx))
    pieces = []
    for i in range(a.cells):
        m = lab == i
        for _ in range(2): m = m | np.roll(m, 1, 0) | np.roll(m, -1, 0) | np.roll(m, 1, 1) | np.roll(m, -1, 1)
        got = trace(np.where(m, v, 0)); pieces += [{**max(got, key=lambda p: p['area']), 'cell': i}] if got else []
else: pieces = trace(v)
json.dump({'width': round(W / H, 4), 'height': 1, 'pieces': pieces}, open(a.out, 'w'))
print(f'{a.out}: {len(pieces)} pieces, {sum(len(p["outer"]) + sum(map(len, p["holes"])) for p in pieces)} points')
