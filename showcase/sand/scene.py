# Copyright (c) 2026 Seif Hashish. MIT License.
"""SAND: white salt on a blue steel plate. A voice shakes the plate, the salt runs to the lines that stay still, and
each new vowel draws a new figure. The grains follow the real rule of such plates: they jump where the plate moves
and rest where it does not."""
import os, sys; sys.path.insert(0, os.environ['KIT'])
from bl_kit import *
from surfaces import Surface
import numpy as np
s = start('sand', 150, exposure=.20); s.render.use_motion_blur = False
SIZE, N = .24, 42000; T = lambda f: (f - 1) / 30
VOWELS = [(0.0, 2, 4, 1), (1.25, 3, 7, -1), (2.5, 4, 6, 1), (3.75, 2, 8, 1)]          # when a sound begins, its two wave numbers, how they add up
def loud(t):                                                                       # how hard the plate shakes: a breath between two sounds
    a = [v[0] for v in VOWELS if v[0] <= t][-1]; return .10 + .90 * min(1, (t - a) / .05) * math.exp(-(t - a) * 1.5)

# ---- the grains, worked out once from the first frame to the last
rnd = np.random.default_rng(11)
def wave(p, m, n, g):
    x, y = p[:, 0] * np.pi, p[:, 1] * np.pi; c, k = np.cos, np.sin
    f = c(n * x) * c(m * y) + g * c(m * x) * c(n * y); return f, np.stack([-n * k(n * x) * c(m * y) - g * m * k(m * x) * c(n * y), -m * c(n * x) * k(m * y) - g * n * c(m * x) * k(n * y)], 1) * np.pi
def shake(p, m, n, g_, power, dt, wild=1.0):
    f, g = wave(p, m, n, g_); a = np.abs(f)[:, None]; pull = -np.sign(f)[:, None] * g / (np.linalg.norm(g, axis=1, keepdims=True) + 6)
    p = p + pull * np.minimum(a, .9) * power * dt * .62 + rnd.normal(0, 1, p.shape) * a * power * np.sqrt(dt) * .030 * wild + rnd.normal(0, 1, p.shape) * .0009 * power
    p = np.where(p < .012, .024 - p, p); p = np.where(p > .988, 1.976 - p, p); return np.clip(p, .010, .990), np.abs(f)
def heap(p):
    """Grains that share a place lie on top of each other."""
    q = np.clip((p * 150).astype(int), 0, 149); k = q[:, 0] * 150 + q[:, 1]; n = np.bincount(k, minlength=22500)[k]; return n
p = rnd.uniform(.01, .99, (N, 2)); sub = 4
def play(t, p):
    """One picture's worth of shaking. A new sound first throws the grains about, then lets them find their lines."""
    v = [q for q in VOWELS if q[0] <= t][-1]
    for i in range(sub): p, a = shake(p, *v[1:], loud(t) * 1.9, 1 / 30 / sub, 1 + 7 * math.exp(-(t - v[0]) * 11))
    return p, a
for f in range(1, 301): p, _ = play(T((f - 1) % 150 + 1), p)          # two rounds nobody sees, so that the film ends as it begins
P = []; pile = rnd.uniform(0, 1, N); hop = rnd.uniform(0, 1, N); z0 = None
for f in range(1, 151):
    t = T(f); p, a = play(t, p)
    rest = pile * np.minimum(heap(p), 26) * .000085; z = rest if z0 is None else z0 + (rest - z0) * .5; z0 = z; P.append((p.copy(), z + a * loud(t) * .0075 * np.abs(np.sin(hop * 7 + t * 41 * (.7 + hop * .6)))))

g = (1 + 5 ** .5) / 2; ico = np.array([(-1, g, 0), (1, g, 0), (-1, -g, 0), (1, -g, 0), (0, -1, g), (0, 1, g), (0, -1, -g), (0, 1, -g), (g, 0, -1), (g, 0, 1), (-g, 0, -1), (-g, 0, 1)]) / np.hypot(1, g)
tri = np.array([(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)])
q = rnd.normal(0, 1, (N, 3, 3)); q, _ = np.linalg.qr(q); size = rnd.uniform(.00040, .00068, (N, 1, 1)); shape = np.einsum('vk,nkj->nvj', ico, q) * size * rnd.uniform(.75, 1.2, (N, 12, 1))
me = bpy.data.meshes.new('salt'); me.vertices.add(N * 12); me.loops.add(N * 60); me.polygons.add(N * 20); me.loops.foreach_set('vertex_index', (tri.ravel()[None] + np.arange(N)[:, None] * 12).ravel().astype('i4')); me.polygons.foreach_set('loop_start', (np.arange(N * 20) * 3).astype('i4')); me.update(calc_edges=True); link(bpy.data.objects.new('salt', me)); me.materials.append(mat('salt', '#fffdf8', .42, spec=.6))
TOP = .1200
def before(f):
    p, z = P[f - 1]; c = np.concatenate([(p - .5) * SIZE, (z + .0005 + TOP)[:, None]], 1); me.vertices.foreach_set('co', (shape + c[:, None]).astype('f4').ravel()); me.update()

# ---- the plate, its post, and a table in the sun
S = Surface('blue'); hair = S.scratches(16, .010); hands = S.noise(30, 4, .6, .5).step(.5, .7); blue = S.done(S.color('#0322c4', (S.noise(5, 4).step(.4, .7) * .35, '#0824a8'), (hair * .25, '#8fa4ff')), .20 + hands * .10 + hair * .12, [(S.noise(380, 2), .00002)], coat=.22, metal=0)
S = Surface('wall', True); dust = S.noise(90, 4, .7); cloud = S.noise(3, 4, .6); pit = S.cells(70).step(.03, .14, 1, 0) * S.noise(7, 3).step(.5, .6); warm = S.done(S.color('#f0b48c', (cloud.step(.35, .7) * .5, '#e49a70'), (dust.step(.4, .75) * .25, '#fbd5b8'), (pit * .5, '#b56a45')), .85, [(cloud, .002), (dust, .0004), (1 - pit, .0008)], spec=.25)
steel = mat('steel', '#c9ccd2', .22, 1.0, streak=.08)
bevel(outline('plate', [round_rect(SIZE + .006, SIZE + .006, .010)], .0024, blue), .0004).rotation_euler = (0, 0, 0); bpy.data.objects['plate'].location = (0, 0, TOP - .0012)
lathe('bolt', [(0, .0052), (.0040, .0052), (.0052, .0042), (.0052, 0), (.0070, 0), (.0070, -.0006), (0, -.0006)], steel, 6, 20, (0, 0, TOP + .0006)); lathe('post', [(0, .118), (.006, .118), (.006, .012), (.034, .009), (.038, .006), (.038, 0), (0, 0)], steel)
box('table', (4, 4, .02), (0, 0, -.01), warm); box('wall', (4, .02, 3), (0, 1.1, 1.4), warm)
sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 5.2; sun.angle = math.radians(.7); sun.color = (1, .90, .76); o = link(bpy.data.objects.new('sun', sun)); o.rotation_euler = Vector((.62, .50, -.60)).to_track_quat('-Z', 'Y').to_euler()
for k in range(5): box('blind', (.9, .03, .006), Vector((-.62, -.50, .60)) * 1.1 + Vector((0, 0, TOP - .30 + k * .125)), steel, 0, (0, .0, -.65))          # a blind at the window cuts the sun into bands
sky('flat', (.55, .68, 1.0), .40); area((-.5, -.7, .8), (0, 0, .1), .8, 3.0, (1, .95, .9)); probe((0, 0, TOP + .06), .5)
u = lambda f: 2 * math.pi * (f - 1) / 150
camera(lambda f: Vector((.055 * math.sin(u(f)), -.300 - .015 * math.cos(u(f)), .400 + .030 * math.cos(u(f)))), (0, -.008, TOP - .006), lens=33.5, fstop=7.1, focus=(0, -.03, TOP))
go('sand', before)
