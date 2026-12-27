# Copyright (c) 2026 Seif Hashish. MIT License.
"""Things that live: cloth, fins, hair, a leap, a hand that holds the camera.

  play(o, frames, places)        a shape whose every point has its place on every picture; Blender plays it back, blur and all
  spring(push, dt, hz, damp)     light things on elastic stems, pushed by what carries them: they lag, overshoot and flutter
  tempo(keys, at, value)         time that runs fast and slow, for a leap or a hit
  phone(pos, aim)                the lens of a phone in somebody's hand
  pull((0, a), (1.2, b))         focus that goes from one thing to the next, a third of a second after the given moment
"""
import bpy, math, os, random, struct
import numpy as np
from bl_kit import Vector, FILM, camera, ease, sec


def play(o, frames, places, tag=''):
    """places: an array (frames, points, 3) in the object's own space, one row for each number in frames (they rise by one)."""
    A = np.asarray(places, '<f4'); frames = list(frames)
    if A.shape != (len(frames), len(o.data.vertices), 3): raise ValueError(f'{o.name}: {A.shape} places for {len(frames)} frames and {len(o.data.vertices)} points')
    d = os.path.join(FILM, 'cache'); os.makedirs(d, exist_ok=True); p = os.path.abspath(os.path.join(d, f'{tag or bpy.context.scene.name}-{o.name}.pc2'))
    with open(p, 'wb') as h: h.write(struct.pack('<12siiffi', b'POINTCACHE2\0', 1, A.shape[1], float(frames[0]), 1.0, A.shape[0])); h.write(A.tobytes())
    m = o.modifiers.new('life', 'MESH_CACHE'); m.cache_format = 'PC2'; m.filepath = p; m.interpolation = 'LINEAR'; m.frame_start = frames[0]; m.play_mode = 'SCENE'; m.deform_mode = 'OVERWRITE'
    o.modifiers.move(len(o.modifiers) - 1, 0); return o


def spring(push, dt, hz, damp=.15, limit=1.2, link=0.0, start=0.0):
    """push: (steps, things), the acceleration each one feels. link ties each to its neighbors, so that a wave runs through a row."""
    n, k = push.shape; y, v = np.full(k, start, float), np.zeros(k); w = 2 * np.pi * hz; out = np.empty((n, k))
    for i in range(n):
        q = np.pad(y, 1, mode='edge'); v += dt * (push[i] - w * w * y - 2 * damp * w * v + link * (q[:-2] - 2 * y + q[2:])); y += dt * v
        over = np.abs(y) > limit; y[over] = np.sign(y[over]) * limit; v[over] *= .2; out[i] = y
    return out


def tempo(keys, at, value=0.0):
    """keys: (frame, how fast time runs), 1 is real life; between two keys the speed eases over. Gives clock(frame) in seconds, with clock(at) = value.
    A leap needs it: a little faster than life on the way up, almost still for half a second at the top, then gravity at full speed. One slow speed
    from end to end looks like a slide. Feed the same clock to the body, to its loose parts and to the water."""
    fps = bpy.context.scene.render.fps; k = np.array(keys, float); F = np.linspace(k[0, 0] - 8, k[-1, 0] + 60, 6001)
    i = np.clip(np.searchsorted(k[:, 0], F, 'right') - 1, 0, max(0, len(k) - 2)); j = np.minimum(i + 1, len(k) - 1); u = np.clip((F - k[i, 0]) / np.maximum(k[j, 0] - k[i, 0], 1e-9), 0, 1); u = u * u * (3 - 2 * u)
    v = k[i, 1] + (k[j, 1] - k[i, 1]) * u; T = np.concatenate([[0], np.cumsum((v[1:] + v[:-1]) / 2 * np.diff(F))]) / fps; T += value - np.interp(at, F, T); return lambda f: float(np.interp(f, F, T))


def phone(pos, aim, lens=24, shake=1.0, seed=1, fstop=13, **more):
    """Wide, nearly everything sharp, never quite still: a small sway of place and a little more of turn. pos and aim as in camera()."""
    r = random.Random(seed); a = [(r.uniform(0, 6.28), r.uniform(.7, 1.3)) for _ in range(12)]
    n = lambda t, b: sum(math.sin(t * w * a[b + i][1] * 2 * math.pi + a[b + i][0]) * g for i, (w, g) in enumerate(((.9, .55), (2.3, .28), (6.1, .10), (9.7, .045))))
    P = pos if callable(pos) else (lambda f: pos); A = aim if callable(aim) else (lambda f: aim)
    eye = lambda f: Vector(P(f)) + Vector((n(sec(f), 0), n(sec(f), 4), n(sec(f), 8))) * .006 * shake
    look = lambda f: Vector(A(f)) + Vector((n(sec(f) + 3, 4), n(sec(f) + 5, 0), n(sec(f) + 9, 8))) * .0035 * shake * (Vector(A(f)) - Vector(P(f))).length
    return camera(eye, look, lens=lens, fstop=fstop, roll=lambda f: n(sec(f) + 20, 8) * .006 * shake, **more)


def pull(*steps, over=.33):
    """steps: (second, place or function of the frame). Give the result to camera(focus=...)."""
    G = lambda q, f: Vector(q(f) if callable(q) else q)
    def at(f):
        p = G(steps[0][1], f)
        for t, q in steps[1:]: p = p.lerp(G(q, f), ease((sec(f) - t) / over))
        return p
    return at
