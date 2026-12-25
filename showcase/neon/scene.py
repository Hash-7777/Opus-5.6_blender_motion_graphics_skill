# Copyright (c) 2026 Seif Hashish. MIT License.
"""NEON: a wet street at night. First only its reflection trembles in a puddle, then the lens climbs to the sign itself.
Tubes strike as gas does: a stutter, a flash, then a steady hum. The water carries real rings from every drop."""
import os, sys; sys.path.insert(0, os.environ['KIT'])
from bl_kit import *
from surfaces import Surface, N
import numpy as np, random
s = start('neon', 150, exposure=.25, view='AgX - High Contrast'); s.render.use_motion_blur = True; T = lambda f: (f - 1) / 30; rnd = random.Random(8); WALL = 1.60
# ---- wall of old bricks, wet from above
S = Surface('brick'); t = S.n.new('ShaderNodeTexBrick'); S.l.new(S.at(S.x, S.z, 0), t.inputs['Vector'])
for k, v in {'Scale': 1.0, 'Mortar Size': .006, 'Mortar Smooth': .35, 'Bias': 0, 'Brick Width': .215, 'Row Height': .075}.items(): t.inputs[k].default_value = v
t.inputs['Color1'].default_value = (*lin('#5a3a35'), 1); t.inputs['Color2'].default_value = (*lin('#3a2b2f'), 1); t.inputs['Mortar'].default_value = (*lin('#2a2829'), 1); joint = N(S.t, t.outputs['Fac']); rough = S.noise(70, 5, .7); old = S.noise(5, 5, .6); run = S.noise(16, 4, .6, .2, (1, 1, .05)).step(.50, .75)
brick = S.done(S.color(t.outputs['Color'], (rough.step(.4, .8) * .4, '#1e191c'), (old.step(.45, .7) * .5, '#6b4b42')), .62 - run * .38 + rough * .1, [(1 - joint, .007), (old, .004), (rough, .0022)], spec=.6)
S = Surface('street', True); grit = S.cells(210); g = S.noise(260, 4, .7); patch = S.noise(2.2, 5, .6); wet = patch.step(.40, .62)
street = S.done(S.color('#1b1c20', (g.step(.4, .8) * .5, '#33343a')), .60 - wet * .42, [(grit, .0035), (g, .0008)], spec=.6)
box('wall', (7, .2, 4.4), (0, WALL + .1, 2.2), brick); k_ = box('curb', (7, .22, .13), (0, WALL - .10, .03), street, .015)
# ---- a street with a puddle in its middle; the water is a fine net whose heights are worked out for every picture
box('street', (7, 6, .1), (0, -1.2, -.056), street)
NXW, NYW = 360, 220; wx, wy = np.linspace(-1.25, 1.25, NXW), np.linspace(-1.55, .85, NYW); gx, gy = np.meshgrid(wx, wy); V = np.stack([gx.ravel(), gy.ravel(), np.zeros(gx.size)], 1); idx = np.arange(NXW * NYW).reshape(NYW, NXW); Fq = np.stack([idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]], -1).reshape(-1, 4)
rng = np.random.default_rng(2); edge = 1.0 + .10 * np.sin(np.arctan2(gy, gx) * 3 + 1) + .07 * np.sin(np.arctan2(gy, gx) * 7 + 2) + .03 * np.sin(np.arctan2(gy, gx) * 17); inside = np.hypot(gx / 1.10, (gy + .32) / .98) < edge; Fq = Fq[inside.ravel()[Fq].all(1)]
water = mesh('water', V.tolist(), Fq.tolist()); w = bpy.data.materials.new('water'); w.use_nodes = True; I = w.node_tree.nodes['Principled BSDF'].inputs; I['Base Color'].default_value = (.004, .005, .007, 1); I['Roughness'].default_value = .02; I['Specular IOR Level'].default_value = 1.0; water.data.materials.append(w)
for p in water.data.polygons: p.use_smooth = True
drops = [(rng.uniform(-1.1, 1.1), rng.uniform(-1.4, .75), rng.uniform(0, 5), rng.uniform(.4, 1.0)) for _ in range(80)] + [(.10, -.66, .92, 3.4)]
def before(f):
    t = T(f); z = np.zeros_like(gx)
    for x, y, t0, a in drops:
        age = (t - t0) % 5.0
        if age > 1.5: continue
        r = np.hypot(gx - x, gy - y); front = .34 * age; z += a * .0011 * np.exp(-age * 2.4) * np.cos((r - front) * 2 * np.pi / .055) * np.exp(-((r - front) / .050) ** 2) / np.sqrt(1 + r * 9)
    V[:, 2] = (z + .0004 * np.sin(gx * 21 + t * 2 * np.pi * .8) * np.sin(gy * 17 - t * 2 * np.pi * .6)).ravel(); water.data.vertices.foreach_set('co', V.astype('f4').ravel()); water.data.update()
    k = (t * 2.0) % 1.0; zz = (rz - 9.0 * t) % 4.5                                                       # rain: ten heights of the picture in one round, so it closes on itself
    c = rs[None] * np.array([1, 1, 1]) + np.stack([rx + zz * .035, ry, zz], 1)[:, None]; rain.data.vertices.foreach_set('co', c.astype('f4').ravel()); rain.data.update()
# ---- rain, thin and long
NR = 900; rx, ry, rz = rng.uniform(-2.2, 2.2, NR), rng.uniform(-1.6, 1.45, NR), rng.uniform(0, 4.5, NR); L, q = .075, .00075; rs = np.array([(-q, 0, 0), (q, 0, 0), (q + L * .035, 0, L), (-q + L * .035, 0, L)]); rain = mesh('rain', np.zeros((NR * 4, 3)).tolist(), (np.arange(NR * 4).reshape(-1, 4)).tolist())
m = bpy.data.materials.new('rain'); m.use_nodes = True; I = m.node_tree.nodes['Principled BSDF'].inputs; I['Base Color'].default_value = (.7, .75, .8, 1); I['Roughness'].default_value = .2; I['Alpha'].default_value = .30; I['Emission Color'].default_value = (*lin('#ff8aa0'), 1); I['Emission Strength'].default_value = .16; m.surface_render_method = 'BLENDED'; rain.data.materials.append(m); rain.visible_shadow = False
# ---- the sign
def strike(t, t0, seed):
    """Light of a tube: nothing, two false starts, a flash, then a steady hum with one short dip."""
    if t < t0 or t > 4.72: return 0.0 if t < t0 or t > 4.80 else .35
    a = t - t0; r = random.Random(seed); cuts = [(0, .05, .8), (.05, .13, 0), (.13, .17, .5), (.17, .28, .04), (.28, .36, 1.5)]
    for x, y, v in cuts:
        if x <= a < y: return v
    dip = r.uniform(3.2, 4.2) if seed % 2 else 9; return (.45 if dip < t < dip + .07 else 1.0) * (1 + .03 * math.sin(t * 2 * math.pi * 12 + seed))
def gas(name, color, power, t0, seed):
    m = glow(name, color, power); i = m.node_tree.nodes['Principled BSDF'].inputs; bake(i['Emission Strength'], 'default_value', lambda f: .02 + power * strike(T(f), t0, seed)); i['Base Color'].default_value = (.35, .33, .33, 1); i['Roughness'].default_value = .08; return m
black = mat('cap', '#0a0a0b', .4); metal = mat('metal', '#6d7075', .35, 1.0, rough_var=.15); Y = WALL - .075; TOP = 1.62; h = .52
LET = {'S': [[(.165, .43), (.13, .485), (.075, .505), (.02, .48), (-.005, .42), (.02, .345), (.085, .285), (.145, .225), (.17, .145), (.145, .06), (.085, .018), (.02, .035), (-.012, .095)]], 'T': [[(-.03, .50), (.02, .50), (.19, .50), (.225, .50)], [(.0975, .46), (.0975, .40), (.0975, .08), (.0975, .02)]], 'A': [[(-.02, .02), (-.005, .07), (.095, .44), (.112, .50), (.129, .44), (.229, .07), (.244, .02)], [(.045, .175), (.08, .175), (.144, .175), (.179, .175)]], 'Y': [[(-.02, .50), (.0, .45), (.085, .27), (.10, .22), (.10, .10), (.10, .02)], [(.220, .50), (.200, .45), (.135, .30), (.120, .265)]]}
x = -.605
for i, ch in enumerate('STAY'):
    t0 = .10 + (.0, .26, .13, .40)[i]; mat_ = gas('gas' + ch, '#ff2f55', 16, t0, i + 1); wide = (.20, .235, .265, .24)[i]
    for stroke in LET[ch]:
        pts = [(x + a, Y, TOP + b) for a, b in stroke]; tube('tube', pts, .0085, mat_, 16)
        for e in (pts[0], pts[-1]): lathe('cap', [(0, 0), (.012, 0), (.012, .034), (.009, .038), (0, .038)], black, 20, 35).matrix_world = Matrix.Translation(Vector(e)) @ Matrix.Rotation(-math.pi / 2, 4, 'X')
        for e in pts[2:-2:3]: box('clip', (.006, .072, .006), (e[0], Y + .038, e[2]), metal)
    for zz in (.13, .38): l = bpy.data.lights.new('gas', 'POINT'); l.color = (1, .09, .16); l.shadow_soft_size = .07; o = link(bpy.data.objects.new('gas', l)); o.location = (x + .1, Y - .05, TOP + zz); l.use_shadow = zz < .2; bake(l, 'energy', lambda f, t0=t0, i=i: 7.5 * strike(T(f), t0, i + 1))
    x += wide + .085
B = gas('line', '#22c8ff', 11, 0, 7); rr = []
for (a, b), (c_, d_) in zip(*(lambda q: (q, q[1:] + q[:1]))(round_rect(1.56, .80, .14, 8))): n_ = max(1, int(math.hypot(c_ - a, d_ - b) / .03)); rr += [(lerp(a, c_, i / n_), lerp(b, d_, i / n_)) for i in range(n_)]
pts = [(a, Y + .012, TOP + .26 + b) for a, b in rr]; tube('line', pts + [pts[0]], .0065, B, 14)
for a in (-.6, 0, .6): l = bpy.data.lights.new('line', 'AREA'); l.color = (.06, .55, 1); l.size = .5; l.shape = 'RECTANGLE'; l.size_y = .04; o = link(bpy.data.objects.new('line', l)); o.location = (a, Y - .10, TOP - .17); l.use_shadow = False; o.rotation_euler = (math.radians(35), 0, 0); bake(l, 'energy', lambda f: 5.0 * strike(T(f), 0, 7))
tube('pipe', [(1.32, WALL - .06, z) for z in (0, .5, 1.5, 3, 4.4)], .045, metal, 24)
for z in (.55, 1.75, 2.95): lathe('collar', [(.047, 0), (.056, 0), (.056, .05), (.047, .05)], metal, 32, 35, (1.32, WALL - .06, z))
box('case', (.20, .09, .15), (-1.12, WALL - .05, TOP + .18), metal, .01); tube('flex', [(-1.12, WALL - .05, TOP + .11), (-1.10, WALL - .03, TOP - .05), (-.95, WALL - .02, TOP - .12), (-.80, WALL - .03, TOP - .06), (-.78, Y + .01, TOP + .02)], .007, black, 10)
# ---- what else is lit: a far lamp, cold, behind the lens, and the sky of a town
sky('flat', (.05, .07, .13), .35); area((-2.6, -1.8, 3.2), (0, 1.0, .6), .8, 60, (.42, .58, 1)); area((2.2, -.4, .7), (.4, WALL, .3), .3, 16, (1, .62, .28)); mirror((0, 0, .004), 3.0, 2.6, .25)
k = lambda f: ease(span(T(f), 1.45, 2.75)); v = lambda f: .02 * math.sin(2 * math.pi * T(f) / 5)
camera(lambda f: Vector((.10 + v(f) - .10 * k(f), lerp(-2.05, -1.55, k(f)), lerp(.80, 1.02, k(f)))), lambda f: Vector((0, WALL, lerp(-1.80, 1.84, k(f)))), lens=lambda f: lerp(64, 46, k(f)), fstop=3.2, focus=lambda f: Vector((0, WALL, lerp(-1.80, 1.80, k(f)))))
go('neon', before)
