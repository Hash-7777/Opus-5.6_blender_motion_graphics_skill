# Copyright (c) 2026 Seif Hashish. MIT License.
"""FLAT: a red dot, a grid and one word. No light, no depth: only shape, rhythm and one idea that keeps changing. 120 beats a minute."""
import os, sys; sys.path.insert(0, os.environ['KIT'])
from bl_kit import *
s = start('flat', 150, view='None'); s.view_settings.view_transform = 'Standard'; s.eevee.use_raytracing = False; s.render.motion_blur_shutter = .45
FONT = bpy.utils.resource_path('LOCAL') + '/datafiles/fonts/Inter.woff2'; B = .5; T = lambda f: (f - 1) / 30
PAPER, INK, RED, BLUE, SUN = '#f2ede1', '#14130f', '#ff3b1d', '#1d3bff', '#ffb700'
def ink(name, c): m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree.nodes; n.clear(); e = n.new('ShaderNodeEmission'); e.inputs[0].default_value = (*lin(c), 1); o = n.new('ShaderNodeOutputMaterial'); m.node_tree.links.new(e.outputs[0], o.inputs[0]); return m
M = {k: ink(k, v) for k, v in dict(paper=PAPER, ink=INK, red=RED, blue=BLUE, sun=SUN).items()}
def flat(name, pts, m, z=0.0, at=(0, 0)): o = mesh(name, [(x, y, 0) for x, y in pts], [tuple(range(len(pts)))], M[m]); o.location = (*at, z); return o
circle = lambda r, a=0, b=360, n=96: [(r * math.cos(math.radians(a + (b - a) * i / n)), r * math.sin(math.radians(a + (b - a) * i / n))) for i in range(n + (0 if b - a == 360 else 1))]
rect = lambda w, h: [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]
quick = lambda t, a, d=.30: 1 - (1 - span(t, a, a + d)) ** 4 if t > a else 0.0          # leaves at once, arrives softly
into = lambda t, a, d=.25: span(t, a, a + d) ** 3
cam = bpy.data.cameras.new('cam'); cam.type = 'ORTHO'; cam.ortho_scale = 16; c = link(bpy.data.objects.new('cam', cam)); c.location = (0, 0, 20); s.camera = c
flat('paper', rect(20, 12), 'paper', -5)
def scale(o, fn): bake(o, 'scale', lambda f: Vector((max(1e-4, fn(T(f))[0]), max(1e-4, fn(T(f))[1]), 1)))
def place(o, fn): z = o.location.z; bake(o, 'location', lambda f: Vector((*fn(T(f)), z)))
def turn(o, fn): bake(o, 'rotation_euler', lambda f: fn(T(f)), index=2)

# 0.0 the dot falls, lands on the beat, squashes, and jumps
dot = flat('dot', circle(1), 'red', 2)
def fallen(t):
    if t < .5: return 6.2 - 8.0 * (t / .5) ** 2 + 0
    if t < 1.0: q = (t - .5) / .5; return -1.8 + 4 * 1.8 * q * (1 - q) + 1.8 * q
    return 0.0
def squash(t):
    k = math.exp(-((t - .52) / .05) ** 2); g = quick(t, 1.0, .42) * 9.4; back_ = into(t, 4.5, .42); r = .95 + g
    if t > 4.45: r = lerp(10.3, .95, ease(span(t, 4.45, 4.9)))
    v = min(.35, abs(t - 0) * .7) if t < .48 else 0; return (r * (1 + .45 * k - v * .35), r * (1 - .42 * k + v * .5))
place(dot, lambda t: (0, fallen(t) if t < 4.45 else lerp(0, 6.2, into(t, 4.86, .14)))); scale(dot, squash)
# 1.0 it fills the frame; the word lands on it, a letter a beat fraction, each from its own side
W = []; x = -6.65
for i, (ch, w, side) in enumerate(zip('MOVE', (4.05, 3.45, 3.05, 2.75), ((0, 9), (-13, 0), (0, -9), (13, 0)))):
    cu = bpy.data.curves.new(ch, 'FONT'); cu.body = ch; cu.font = bpy.data.fonts.load(FONT, check_existing=True); cu.size = 5.6; cu.offset = .085; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; o = link(bpy.data.objects.new(ch, cu), M['paper']); o.location.z = 3; X = x + w / 2; x += w; t0 = 1.22 + i * .125
    out = [(0, 1), (0, -1), (0, 1), (0, -1)][i]
    place(o, lambda t, X=X, t0=t0, side=side, out=out, i=i: (X + side[0] * (1 - quick(t, t0, .34)), side[1] * (1 - quick(t, t0, .34)) + out[1] * 10 * into(t, 2.42 + i * .03, .22)))
    turn(o, lambda t, i=i: math.radians((-7, 9, -9, 7)[i]) * math.exp(-max(0, t - 1.22 - i * .125) * 9) * (t > 1.2)); W.append(o)
# 2.5 the frame is a board of tiles; quarters of circles turn on every beat until they close into rings
G, NX, NY = 2.0, 8, 5
for j in range(NY):
    for i in range(NX):
        px, py = (i - (NX - 1) / 2) * G, (j - (NY - 1) / 2) * G; d = math.hypot(px, py); t0 = 2.5 + d * .028; k = (i * 7 + j * 5) % 5; e = bpy.data.objects.new('tile', None); link(e); e.location = (px, py, 4 + .4 * ((i + j) % 2))
        ground, shape = [('ink', 'paper'), ('blue', 'paper'), ('paper', 'ink'), ('sun', 'ink'), ('paper', 'red')][k]
        sq = flat('sq', rect(G * 1.02, G * 1.02), ground, 0); sq.parent = e; qd = flat('q', [(-.02, -.02), (G, -.02)] + circle(G, 0, 90, 32) + [(-.02, G)], shape, .1, (-G / 2, -G / 2)); qd.parent = e; h = flat('h', [(-.02, -.02), (G * .5, -.02)] + circle(G * .5, 0, 90, 32) + [(-.02, G * .5)], ground, .2, (-G / 2, -G / 2)); h.parent = e
        home = {(0, 0): 0, (1, 0): 90, (1, 1): 180, (0, 1): 270}[(i % 2, j % 2)]; home = {0: 180, 90: 270, 180: 0, 270: 90}[home]; start_ = home - 90 * (3 + (i * 3 + j) % 4 // 2)
        def ang(t, a=start_, h_=home, d=d):
            v = a
            for b_ in range(3): v += (h_ - a) / 3 * quick(t, 3.0 + b_ * .5 + d * .012, .30)
            return math.radians(v)
        turn(e, ang); bake(e, 'scale', lambda f, t0=t0, d=d: Vector((1, 1, 1)) * max(1e-4, quick(T(f), t0, .26) * (1 - into(T(f), 4.32 + (9 - d) * .012, .16))))
go('flat')
