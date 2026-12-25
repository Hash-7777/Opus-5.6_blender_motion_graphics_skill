# Copyright (c) 2026 Seif Hashish. MIT License.
"""GLOBE: a room, a glass dome on its desk, a snowy hill in the dome, a cabin on the hill, and in the cabin the same room.
The world holds itself, 45 times smaller. The lens falls toward the one point that is in the same place in every copy, so
after five seconds it is back where it began and can go on for ever."""
import os, sys; sys.path.insert(0, os.environ['KIT'])
from bl_kit import *
from surfaces import Surface
import random
s = start('globe', 150, exposure=.55, view='AgX - Medium High Contrast'); T = lambda f: (f - 1) / 150; rnd = random.Random(4)
K = 1 / 45; D = Vector((0, .45, .838)); F = D / (1 - K); A = Vector((0, -1.28, 1.36))          # the copy's size, where its floor stands in the room, the point that never moves, where the lens begins
lev = bpy.data.collections.new('world'); s.collection.children.link(lev)
# ---- materials
def planks(name, a, b, w, axis='x', snow=False):
    S = Surface(name); q = {'x': S.x, 'z': S.z, 'y': S.y}[axis] * (1 / w); gap = (q.frac() - .5).abs().step(.455, .50); tone = (q.floor() * 12.9898).sin().abs(); st = {'x': (14, 1, 1), 'y': (1, 14, 1), 'z': (1, 1, 14)}[axis]; grain = S.noise(9, 6, .65, .6, st)
    c = [a, (tone * .55, b), (grain.step(.42, .72) * .55, b), (gap * .9, '#1a0f08')]; r = .52 + grain * .2
    if snow: k = S.up.step(.35, .75); c.append((k, '#eef3fb')); r = r + k * .2
    return S.done(S.color(*c), r, [(1 - gap, .006), (grain, .0012)], spec=.4)
WOOD, FLOOR, DESK, LOG = planks('wall', '#a06a3e', '#6d4224', .16, 'z'), planks('floor', '#7a4a28', '#4d2c17', .14), planks('desk', '#8a4f2a', '#5b3019', .20, 'y'), planks('beam', '#5e3a20', '#3a2212', .5)
S = Surface('snow'); n1, n2 = S.noise(14, 5, .6), S.noise(160, 3, .6); SNOW = S.done(S.color('#eef4ff', (n1.step(.4, .7) * .25, '#c5d6f2')), .62, [(n1, .02), (n2, .003)], spec=.5, sheen=.2)
S = Surface('pine'); k = S.up.step(.10, .55) * S.noise(5, 4).step(.38, .55); PINE = S.done(S.color('#1d4a34', (S.noise(24, 4).step(.4, .7) * .6, '#0d2b1f'), (k, '#f2f6ff')), .8, [(S.noise(30, 4), .05)])
BRASS, CREAM, RED, NAVY, GREEN = mat('brass', '#c8963c', .25, 1.0, rough_var=.08), mat('cream', '#efe3cc', .7), mat('red', '#a3221d', .55), mat('navy', '#1f3354', .55), mat('green', '#33523d', .6)
SHADE = glow('shade', '#ffc27a', 3.2); FLAME = glow('flame', '#ffb35c', 14); PAPER = mat('paper', '#e9ddc4', .9); BARK = mat('bark', '#3b2616', .9)
def glass(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; o = n['Material Output']; t = n.new('ShaderNodeBsdfTransparent'); t.inputs[0].default_value = (.97, .985, 1, 1); g = n.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value = .02; w = n.new('ShaderNodeLayerWeight'); w.inputs[0].default_value = .18; x = n.new('ShaderNodeMixShader'); l.new(w.outputs['Fresnel'], x.inputs[0]); l.new(t.outputs[0], x.inputs[1]); l.new(g.outputs[0], x.inputs[2]); l.new(x.outputs[0], o.inputs[0]); m.surface_render_method = 'BLENDED'; m.use_backface_culling = True; return m
# ---- the room, which is also the cabin: 4.4 by 3.4 meters, its window open toward the hill
X, Y, H = 2.2, 1.7, 2.45; wx, z0, z1 = .62, .92, 1.98
def room():
    box('floor', (2 * X, 2 * Y, .1), (0, 0, -.05), FLOOR); box('back', (2 * X, .12, H), (0, Y, H / 2), WOOD, .01); [box('side', (.12, 2 * Y, H), (sx * X, 0, H / 2), WOOD, .01) for sx in (-1, 1)]
    box('f1', (X - wx, .12, H), (-(X + wx) / 2, -Y, H / 2), WOOD, .01); box('f2', (X - wx, .12, H), ((X + wx) / 2, -Y, H / 2), WOOD, .01); box('f3', (2 * wx, .12, z0), (0, -Y, z0 / 2), WOOD, .01); box('f4', (2 * wx, .12, H - z1), (0, -Y, (H + z1) / 2), WOOD, .01)
    for o in [o for o in s.collection.all_objects if o.name in ('f1', 'f2', 'f3', 'f4')]: o.data.transform(Matrix.Translation(o.location)); o.location = (0, 0, 0)          # one measure for the four parts of the wall, so that its planks run through
    for sx in (-1, 1): box('jamb', (.07, .20, z1 - z0 + .14), (sx * (wx + .02), -Y, (z0 + z1) / 2), CREAM, .01); c = box('shutter', (.46, .035, z1 - z0), (sx * (wx + .33), -Y - .09, (z0 + z1) / 2), RED, .01); [box('slat', (.36, .02, .06), (sx * (wx + .33), -Y - .112, z0 + .13 + i * .115), RED, .01) for i in range(8)]
    for z in (z0 - .03, z1 + .03): box('sill', (2 * wx + .22, .24, .07), (0, -Y - .02, z), CREAM, .012)
    sn = box('sillsnow', (2 * wx + .16, .14, .05), (0, -Y - .08, z0 + .02), SNOW, .024)
    # roof: two slopes, the snow on them, gables
    rise = 1.45; half = X + .38; L = math.hypot(half, rise * half / X); a = math.atan2(rise, X)
    for sx in (-1, 1):
        for dz, th, m, ex in ((.0, .10, LOG, 0), (.155, .22, SNOW, -.03)): o = box('roof', (L + ex, 2 * Y + .9 + ex, th), (sx * half / 2, 0, H + rise - rise * half / X / 2 + dz + .04), m, .05 if m is SNOW else .01); o.rotation_euler = (0, sx * a, 0)
    for y in (-Y, Y): mesh('gable', [(-X, y - .05, H), (X, y - .05, H), (0, y - .05, H + rise), (-X, y + .05, H), (X, y + .05, H), (0, y + .05, H + rise)], [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], WOOD)
    box('ceiling', (2 * X, 2 * Y, .05), (0, 0, H + .02), LOG); [box('beam', (.14, 2 * Y, .16), (x, 0, H - .09), LOG, .015) for x in (-1.3, 0, 1.3)]
    box('chimney', (.46, .46, 1.5), (1.15, .7, H + 1.05), mat('stone', '#6d6660', .9, bump=((9, .02, 5),)), .03); box('chsnow', (.52, .52, .14), (1.15, .7, H + 1.84), SNOW, .06)
    # things that are lived with
    box('rug', (2.0, 1.3, .015), (0, -.4, .008), RED, .005); box('rug2', (1.8, 1.1, .017), (0, -.4, .009), CREAM, .005); box('rug3', (1.7, 1.0, .019), (0, -.4, .010), RED, .005)
    box('top', (1.70, .80, .045), (0, .52, .7275), DESK, .008); [box('leg', (.06, .06, .705), (sx * .78, .52 + sy * .32, .3525), DESK, .006) for sx in (-1, 1) for sy in (-1, 1)]; box('drawer', (1.5, .03, .13), (0, .15, .635), DESK, .006); [lathe('knob', [(0, .02), (.012, .018), (.014, .010), (.006, 0)], BRASS, 24).matrix_world.identity() for _ in ()]
    for sx in (-.42, .42): o = lathe('knob', [(0, .026), (.013, .022), (.015, .012), (.006, 0)], BRASS, 24, 35, (sx, .134, .64)); o.rotation_euler = (math.pi / 2, 0, 0)
    lathe('lampfoot', [(0, .30), (.008, .30), (.008, .05), (.030, .030), (.075, .018), (.080, 0), (0, 0)], BRASS, 64, 35, (-.56, .62, .75)); lathe('shade', [(.075, .46), (.135, .27), (.132, .27), (.072, .46)], SHADE, 64, 35, (-.56, .62, .75))
    zz = .75
    for i, (w, d, h, m) in enumerate(((.24, .17, .035, NAVY), (.22, .16, .028, RED), (.20, .15, .040, GREEN))): b = box('book', (w, d, h), (.55, .60, zz + h / 2), m, .003); p = box('leaves', (w - .008, d - .004, h - .008), (.553, .597, zz + h / 2), PAPER); b.rotation_euler[2] = p.rotation_euler[2] = (.15, -.12, .3)[i]; zz += h
    lathe('mug', [(0, .006), (.034, .006), (.037, .09), (.040, .09), (.040, .003), (.036, 0), (0, 0)], CREAM, 48, 35, (.30, .30, .75)); lathe('tea', [(0, .078), (.0365, .078)], mat('tea', '#3a1605', .1), 32, 35, (.30, .30, .75))
    for z in (1.42, 1.86):
        box('shelf', (2.6, .22, .035), (0, Y - .17, z), DESK, .005); x = -1.22; q = random.Random(int(z * 100))
        while x < 1.2:
            w, h = q.uniform(.022, .055), q.uniform(.17, .28)
            if q.random() < .10: x += .12; continue
            b = box('bk', (w, .15, h), (x + w / 2, Y - .16, z + .0175 + h / 2), q.choice((NAVY, RED, GREEN, CREAM, DESK, BRASS)), .003); x += w + .002
    for i in range(13): u = i / 12; x = lerp(-2.0, 2.0, u); z = 1.385 - .11 * math.sin(math.pi * ((u * 4) % 1)); lathe('bulb', [(0, -.022), (.012, -.016), (.016, 0), (.008, .018), (0, .02)], FLAME, 16, 60, (x, Y - .10, z))
    # the dome and the hill in it
    lathe('base', [(0, .060), (.150, .060), (.158, .054), (.158, .044), (.172, .036), (.176, .010), (.170, 0), (0, 0)], DESK, 128, 35, (D.x, D.y, .75)); lathe('band', [(.1585, .056), (.1595, .054), (.1595, .046), (.1585, .044)], BRASS, 128, 35, (D.x, D.y, .75))
    g = lathe('dome', [(.146, .0)] + [(.146, .10 * i / 6) for i in range(1, 7)] + [(.146 * math.cos(math.radians(a)), .10 + .146 * math.sin(math.radians(a))) for a in range(6, 91, 6)], glass('glass'), 128, 60, (D.x, D.y, .81)); g.visible_shadow = False
    R, n = .144, 60; hill = lambda x, y: .024 * math.exp(-((x * x + (y) ** 2) / .055 ** 2) ** 2) * 1.0 + .010 * math.sin(x * 38 + 1) * math.cos(y * 33) * min(1, max(0, math.hypot(x, y) - .055) / .03) + .012 * max(0, y) / R
    hx = lambda x, y: .0262 if max(abs(x) / .0475, abs(y) / .036) < 1 else .0282 if max(abs(x) / .062, abs(y) / .052) < 1 else lerp(.0282, hill(x, y) + .016, min(1, (max(abs(x) / .062, abs(y) / .052) - 1) / .55)); V = [(0, 0, hx(0, 0))]; Fc = []
    for i in range(1, n + 1):
        for j in range(120): a = 2 * math.pi * j / 120; r = R * i / n; V.append((r * math.cos(a), r * math.sin(a), hx(r * math.cos(a), r * math.sin(a))))
    Fc += [(0, 1 + j, 1 + (j + 1) % 120) for j in range(120)] + [(1 + (i - 1) * 120 + j, 1 + i * 120 + j, 1 + i * 120 + (j + 1) % 120, 1 + (i - 1) * 120 + (j + 1) % 120) for i in range(1, n) for j in range(120)]
    h = mesh('hill', V, Fc, SNOW, 80); h.location = (D.x, D.y, .81 - .0005)
    q = random.Random(12); spots = []
    while len(spots) < 24:
        a, r = q.uniform(0, 2 * math.pi), q.uniform(.075, .132); x, y = r * math.cos(a), r * math.sin(a)
        if (abs(x) < .040 and y < 0) or any(math.hypot(x - c, y - d) < .019 for c, d in spots): continue
        spots.append((x, y)); tall = q.uniform(.034, .070); z = .81 + hx(x, y) - .002
        for m_ in range(5): w = tall * .33 * (1 - m_ / 5.6); b = tall * (.14 + m_ * .165); lathe('pine', [(0, b + tall * .30), (w * .45, b + tall * .13), (w, b), (w * .5, b + tall * .02), (0, b + tall * .03)], PINE, 11, 20, (D.x + x, D.y + y, z)).rotation_euler[2] = q.uniform(0, 6)
        lathe('trunk', [(0, tall * .2), (tall * .03, tall * .2), (tall * .035, 0)], BARK, 8, 60, (D.x + x, D.y + y, z))
room()
flakes = []; q = random.Random(9)
for i in range(420):
    a, r, z = q.uniform(0, 2 * math.pi), .138 * math.sqrt(q.random()), q.uniform(0, 1); flakes.append((a, r, z, q.uniform(.00045, .0011), q.choice((1, 1, 2)), q.uniform(0, 6)))
g_ = (1 + 5 ** .5) / 2; ICO = [Vector(v) / math.hypot(1, g_) for v in [(-1, g_, 0), (1, g_, 0), (-1, -g_, 0), (1, -g_, 0), (0, -1, g_), (0, 1, g_), (0, -1, -g_), (0, 1, -g_), (g_, 0, -1), (g_, 0, 1), (-g_, 0, -1), (-g_, 0, 1)]]; TRI = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
for _ in range(2):          # twice as fine each time: the nearest flakes pass right in front of the lens
    mid, fine = {}, []
    def half(a, b):
        k = (min(a, b), max(a, b))
        if k not in mid: ICO.append((ICO[a] + ICO[b]).normalized()); mid[k] = len(ICO) - 1
        return mid[k]
    for a, b, c in TRI: x, y, z = half(a, b), half(b, c), half(c, a); fine += [(a, x, z), (x, b, y), (z, y, c), (x, y, z)]
    TRI = fine
NV = len(ICO)
FL = mat('flake', '#ffffff', .6); FL.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = (.8, .88, 1, 1); FL.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = .25
snow = mesh('flakes', [tuple(v) for _ in flakes for v in ICO], [tuple(NV * i + j for j in t) for i in range(len(flakes)) for t in TRI], FL, 80); snow.location = (D.x, D.y, .815); snow.visible_shadow = False
def before(f):
    import numpy as np; t = T(f); P = np.empty((len(flakes), NV, 3), 'f4'); I = np.array(ICO, 'f4')
    for i, (a, r, z, w, n, ph) in enumerate(flakes):
        h = (z - n * t) % 1.0; b = a + .9 * math.sin(2 * math.pi * t + ph) * .3 + 2 * math.pi * t * (1 if r > .05 else 0); top = .235 if r < .09 else .235 - (r - .09) * 1.6; P[i] = I * w * min(1, h * 12, (1 - h) * 12) * (0 if abs(r * math.cos(b)) < .060 and abs(r * math.sin(b)) < .049 and h * top < .105 else 1) + (r * math.cos(b), r * math.sin(b), .012 + h * top)
    snow.data.vertices.foreach_set('co', P.ravel()); snow.data.update()
for o in list(s.collection.objects): s.collection.objects.unlink(o); lev.objects.link(o)
# ---- the same world again, and once more inside that one
def smaller(m, k, kept={}):
    """The same material for a copy: relief is measured in true meters, so it has to shrink with its world."""
    if (m.name, k) not in kept:
        c = m.copy(); kept[m.name, k] = c
        for n in c.node_tree.nodes:
            if n.type == 'BUMP': n.inputs['Distance'].default_value *= k
    return kept[m.name, k]
for i in (1, 2):
    e = bpy.data.objects.new(f'copy{i}', None); s.collection.objects.link(e); k = K ** i; e.location = F * (1 - k); e.scale = (k, k, k)
    for o in list(lev.objects):
        c = o.copy(); s.collection.objects.link(c); c.parent = e
        for q in c.material_slots: m = q.material; q.link = 'OBJECT'; q.material = smaller(m, k)
def lamp(kind, at, power, color, size, aim=None, shadow=True):
    for i in range(3):
        k = K ** i; l = bpy.data.lights.new('lamp', kind); l.color = color; l.energy = power * k * k; l.use_shadow = shadow; l.shadow_maximum_resolution = .0005 * k
        if kind == 'POINT': l.shadow_soft_size = size * k
        else: l.size = size * k
        o = bpy.data.objects.new('lamp', l); s.collection.objects.link(o); o.location = F + (Vector(at) - F) * k
        if aim: o.rotation_euler = (Vector(aim) - Vector(at)).to_track_quat('-Z', 'Y').to_euler()
lamp('POINT', (-.56, .60, 1.02), 34, (1, .66, .34), .06); lamp('AREA', (1.75, -.6, 1.5), 24, (1, .55, .26), .7, (0, .5, .9)); lamp('AREA', (0, -1.55, 2.1), 13, (.50, .66, 1), .9, (0, .6, .7)); lamp('POINT', (.25, 1.35, 2.15), 9, (1, .72, .42), .15, None, False)
sky('flat', (.10, .16, .34), .35)
# ---- one fall in five seconds: the distance to the still point shrinks by the same share in every picture
def u(f): t = T(f); return t - .035 * math.sin(2 * math.pi * t)
def eye(f): k = u(f); w = 45 * k * k * (1 - k) ** 4; a = .40 * w; v = A - F; v = Vector((v.x * math.cos(a) - v.y * math.sin(a), v.x * math.sin(a) + v.y * math.cos(a), v.z * (1 + .22 * w))); return F + v * K ** k
cam = camera(eye, lambda f: F + Vector((0, 0, .055 * K ** u(f))), lens=30, fstop=lambda f: 2.2 * K ** -u(f), focus=lambda f: F); d = cam.data
for f in range(0, 152): d.clip_start = .02 * K ** u(f); d.keyframe_insert('clip_start', frame=f); d.dof.focus_distance = (eye(f) - F).length * .93; d.dof.keyframe_insert('focus_distance', frame=f)
d.clip_end = 40; s.render.use_motion_blur = False
go('globe', before)
