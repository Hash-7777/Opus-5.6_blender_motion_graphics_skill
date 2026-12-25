# Copyright (c) 2026 Seif Hashish. MIT License.
"""WATCH: a movement hangs in the air in forty pieces, falls together, and runs. Every wheel has true teeth and turns at the
speed its neighbor gives it; every part lands with a small knock. Built in millimeters."""
import os, sys; sys.path.insert(0, os.environ['KIT'])
from bl_kit import *
from surfaces import Surface
import physics
s = start('watch', 150, exposure=.15, view='AgX - Medium High Contrast'); s.eevee.shadow_ray_count = 4; s.eevee.shadow_step_count = 12; mm = .001; T = lambda f: (f - 1) / 30
def deg(a): return math.radians(a)
def polar(r, a): return Vector((r * math.cos(deg(a)), r * math.sin(deg(a))))
# ---- where the axes stand: each wheel touches the pinion of the next
BARREL, CENTER = polar(7.62, 75), Vector((0, 0)); THIRD = CENTER + polar(6.30, -40); FOURTH = THIRD + polar(5.21, -150); ESCAPE = FOURTH + polar(4.40, 170); BALANCE = Vector((-8.2, .4))
# ---- metals
def striped(name, a, b, pitch=1.7, turn=35):
    S = Surface(name); w = (S.x * math.cos(deg(turn)) + S.y * math.sin(deg(turn))) * (1 / (pitch * mm)); saw = w.frac(); fine = S.noise(2600, 2, .6, 0, (1, .05, 1)); hands = S.noise(260, 4).step(.5, .7)
    return S.done(S.color(a, (saw * .35, b)), .20 + saw * .10 + fine * .10 + hands * .05, [(saw, .00005), (fine, .000004)], metal=1.0, brushed=.5)
def pearled(name, a, b, p=1.15):
    S = Surface(name); u, v = S.x * (1 / (p * mm)), S.y * (1 / (p * mm)); du, dv = u.frac() - .5, v.frac() - .5; r = (du * du + dv * dv) ** .5; ring = (r * 46).sin() * .5 + .5
    return S.done(S.color(a, (r.step(.2, .6) * .4, b)), .24 + ring * .12, [((r * -1).step(-.62, 0), .00006), (ring, .000005)], metal=1.0)
STEEL, PLATE = striped('bridge', '#c9cbd1', '#83868f'), pearled('plate', '#cfd0d4', '#9a9ca4'); GOLD = mat('gold', '#d9a441', .20, 1.0, streak=.07); ROSE = mat('rose', '#d68a63', .18, 1.0, streak=.06); PIN = mat('pin', '#dfe1e6', .10, 1.0); BLUED = mat('blued', '#1b3fb8', .14, 1.0); RUBY = mat('ruby', '#c4002f', .05, coat=1.0, spec=.9); DARK = mat('dark', '#26272b', .35, 1.0)
RUBY.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = (*lin('#d1002f'), 1); RUBY.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = .18
# ---- shapes
def solid(name, loops, z, thick, m, at=(0, 0), bev=.05):
    o = outline(name, [[(x * mm, y * mm) for x, y in l] for l in loops], (thick - 2 * bev) * mm, m, bev * mm, 2); o.rotation_euler = (0, 0, 0); o.location = (at[0] * mm, at[1] * mm, (z + thick / 2) * mm); return o
ring = lambda r, n=64, c=(0, 0): [(c[0] + r * math.cos(2 * math.pi * i / n), c[1] + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
def teeth(n, r, h=None):
    h = h or 2 * math.pi * r / n * .72; out = []
    for i in range(n):
        for a, q in ((-.27, -h * .55), (-.22, .10 * h), (-.09, h * .46), (.09, h * .46), (.22, .10 * h), (.27, -h * .55)): b = 2 * math.pi * (i + a) / n; out.append(((r + q) * math.cos(b), (r + q) * math.sin(b)))
    return out
def spokes(r0, r1, n, w):
    """Openings between n arms of width w."""
    out = []
    for k in range(n):
        a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n; e0, e1 = math.asin(min(.95, w / 2 / r0)), math.asin(w / 2 / r1); m_ = 18
        out.append([(r1 * math.cos(a), r1 * math.sin(a)) for a in [lerp(a0 + e1, a1 - e1, i / m_) for i in range(m_ + 1)]] + [(r0 * math.cos(a), r0 * math.sin(a)) for a in [lerp(a1 - e0, a0 + e0, i / 8) for i in range(9)]])
    return out
def turned(name, pts, m, at, z=0, seg=48): return lathe(name, [(r * mm, h * mm) for r, h in pts], m, seg, 35, (at[0] * mm, at[1] * mm, z * mm))
def bridge(name, core, arms, z, thick, holes):
    """A cast bridge: round lobes joined to a core with soft necks. arms: [(x, y, lobe radius)]."""
    def d(p):
        v = (p - core).length - 2.0
        for x, y, r in arms:
            a = Vector((x, y)); ab = a - core; h = clamp((p - core).dot(ab) / ab.length_squared); e = min((p - core - ab * h).length - 1.15, (p - a).length - r); k = 1.6; q = clamp(.5 + .5 * (v - e) / k); v = lerp(v, e, q) - k * q * (1 - q)
        return v
    pts = []
    for i in range(360):
        q = polar(1, i); r = 24.0
        while r > .5 and d(core + q * r) > 0: r -= max(.02, d(core + q * r) * .5)
        pts.append(tuple(core + q * r))
    return solid(name, [pts] + [ring(r, 40, (x, y)) for x, y, r in holes], z, thick, STEEL, (0, 0), .14)
# ---- parts: (objects, layer height in the air, moment of landing)
parts = []
def group(name, at, objs, lift, when, spin=None, extra=0.0):
    e = bpy.data.objects.new(name, None); link(e); e.location = (at[0] * mm, at[1] * mm, 0); bpy.context.view_layer.update()
    for o in objs: o.location = o.location - e.location; o.parent = e
    parts.append((e, lift, when, spin, extra)); return e
def screw(x, y, z, r=.62, m=BLUED):
    h = turned('head', [(0, .42), (r * .82, .42), (r, .30), (r, 0), (.34, 0), (.34, -1.5), (0, -1.5)], m, (x, y), z, 32); c = box('slot', (r * 1.9 * mm, .16 * mm, .22 * mm), (x * mm, y * mm, (z + .40) * mm), DARK); return [h, c]
def jewel(x, y, z, r=.85): return [turned('jewel', [(.17, .26), (.30, .12), (.42, .30), (r * .86, .30), (r, .20), (r, 0), (.17, 0)], RUBY, (x, y), z, 48), turned('pivot', [(0, .30), (.10, .28), (.14, .1), (.14, -.6), (0, -.6)], PIN, (x, y), z, 20), turned('cup', [(r + .02, .02), (r + .02, .30), (r + .28, .34), (r + .34, .22), (r + .34, .02)], GOLD, (x, y), z, 48)]
def arbor(at, z, n, r, zp, hp): return [turned('axle', [(0, 4.6), (.16, 4.6), (.20, 3.9), (.32, 3.8), (.32, .5), (.16, .4), (.16, -.1), (0, -.1)], PIN, at, 0, 24), solid('pinion', [teeth(n, r, .5)], zp, hp, PIN, at, .03)]
# speeds in turns a second: the balance swings, the escape wheel steps, the rest follow through their teeth
beat = lambda t: 3.0 * max(0, min(t, 4.2) - 2.35)
def step(t): b = 2 * beat(t); k = math.floor(b); return (k + min(1, (b - k) * 3.2)) / 30          # half a tooth of fifteen at every beat
turn_escape = lambda t: 2 * math.pi * step(t) * 1.0; turn_fourth = lambda t: -turn_escape(t) * 8 / 80; turn_third = lambda t: -turn_fourth(t) * 10 / 75; turn_center = lambda t: -turn_third(t) * 10 / 80; turn_barrel = lambda t: -turn_center(t) * 12 / 78
turned('mainplate', [(0, 0), (13.7, 0), (14.0, -.12), (14.0, -1.3), (13.6, -1.6), (0, -1.6)], PLATE, (0, 0), 0, 160); base = [bpy.data.objects['mainplate']]
for a in range(0, 360, 6): base.append(turned('stud', [(0, .06), (.10, .06), (.13, 0)], DARK, polar(13.3, a), 0, 12)) if a % 30 == 0 else None
group('base', (0, 0), base, 0, None)
lid = solid('lid', [ring(5.7, 128)] + [ring(.75, 32)], 2.0, .18, GOLD, BARREL, .06); spiral = solid('snail', [ring(5.0, 96), ring(4.8, 96)], 2.17, .05, ROSE, BARREL, .01)
group('barrel', BARREL, [solid('drum', [teeth(78, 6.62)], .55, 1.45, GOLD, BARREL, .05), lid, spiral, *[solid('groove', [ring(r, 96), ring(r - .10, 96)], 2.16, .06, ROSE, BARREL, .01) for r in (4.2, 3.4, 2.6, 1.8)], turned('core', [(0, 3.9), (.55, 3.9), (.62, 3.8), (.62, 0), (0, 0)], PIN, BARREL)], 5, .55, turn_barrel)
group('center', CENTER, [solid('w', [teeth(80, 5.62)] + spokes(1.25, 4.75, 5, .62) + [ring(.3, 24)], 1.35, .30, GOLD, CENTER)] + arbor(CENTER, 0, 12, 1.015, .55, .8), 11, .80, turn_center)
group('third', THIRD, [solid('w', [teeth(75, 4.60)] + spokes(1.05, 3.85, 5, .55) + [ring(.3, 24)], 2.25, .28, GOLD, THIRD)] + arbor(THIRD, 0, 10, .70, 1.2, .7), 17, 1.00, turn_third)
group('fourth', FOURTH, [solid('w', [teeth(80, 4.00)] + spokes(.95, 3.35, 5, .48) + [ring(.3, 24)], 3.10, .26, ROSE, FOURTH)] + arbor(FOURTH, 0, 10, .61, 2.05, .7), 23, 1.20, turn_fourth)
club = [(q * math.cos(b), q * math.sin(b)) for i in range(15) for a, q in ((-.40, 2.02), (-.05, 2.10), (.16, 2.62), (.34, 2.70), (.30, 2.40), (.22, 2.02)) for b in [2 * math.pi * (i + a) / 15]]
group('escape', ESCAPE, [solid('w', [club] + spokes(.7, 1.72, 4, .4) + [ring(.3, 24)], 1.30, .24, PIN, ESCAPE, .03)] + arbor(ESCAPE, 0, 8, .40, 2.95, .55), 29, 1.38, turn_escape)
B1 = bridge('barrel bridge', Vector((2.6, 8.6)), [(BARREL.x, BARREL.y, 1.7), (9.7, 7.6, 1.45), (-3.2, 11.6, 1.45)], 3.75, 1.0, [(BARREL.x, BARREL.y, .62)]); group('b1', BARREL, [B1, turned('ratchet', [(0, .5), (1.2, .5), (1.35, .4), (1.35, 0), (0, 0)], PIN, BARREL, 4.72, 6), turned('foot', [(0, 0), (1.1, 0), (1.1, 3.75), (0, 3.75)], PIN, (9.7, 7.6)), turned('foot', [(0, 0), (1.1, 0), (1.1, 3.75), (0, 3.75)], PIN, (-3.2, 11.6))], 37, 1.60)
B2 = bridge('train bridge', Vector((2.4, -3.6)), [(CENTER.x, CENTER.y, 1.55), (THIRD.x, THIRD.y, 1.45), (FOURTH.x, FOURTH.y, 1.45), (ESCAPE.x, ESCAPE.y, 1.25), (10.6, -5.4, 1.35), (4.6, -11.0, 1.35)], 3.95, .95, []); J = sum((jewel(p.x, p.y, 4.90) for p in (CENTER, THIRD, FOURTH, ESCAPE)), [])
group('b2', (2.4, -3.6), [B2, *J, turned('foot', [(0, 0), (1.0, 0), (1.0, 3.95), (0, 3.95)], PIN, (10.6, -5.4)), turned('foot', [(0, 0), (1.0, 0), (1.0, 3.95), (0, 3.95)], PIN, (4.6, -11.0))], 45, 1.80)
rim = solid('rim', [ring(4.55, 128), ring(3.95, 128)], 5.35, .62, GOLD, BALANCE, .06); arms = solid('arms', [[(-4.1, -.34), (4.1, -.34), (4.1, .34), (-4.1, .34)]], 5.50, .28, GOLD, BALANCE, .04); hair = []
for i in range(0, 13 * 26 + 1): a = 2 * math.pi * i / 26; hair.append(((BALANCE.x + (.55 + .185 * i / 26) * math.cos(a)) * mm, (BALANCE.y + (.55 + .185 * i / 26) * math.sin(a)) * mm, 6.45 * mm))
weights = [solid('weight', [ring(.30, 20, tuple(polar(4.62, a)))], 5.42, .46, PIN, BALANCE, .05) for a in range(15, 375, 30)]
group('balance', BALANCE, [rim, arms, *weights, turned('staff', [(0, 7.5), (.10, 7.4), (.24, 6.9), (.45, 6.7), (.45, 5.2), (.24, 5.0), (.14, .1), (0, 0)], PIN, BALANCE), tube('spring', hair, .045 * mm, BLUED, 6)], 53, 2.00, lambda t: deg(150) * math.sin(2 * math.pi * beat(t)) * min(1, max(0, t - 2.35) * 2.5) * (1 - ease(span(t, 3.95, 4.2))))
FOOT = Vector((-10.9, -7.2)); cock = bridge('cock', Vector((-9.6, -4.4)), [(BALANCE.x, BALANCE.y, 1.45), (FOOT.x, FOOT.y, 1.75)], 7.15, .9, []); group('cock', BALANCE, [cock, *jewel(BALANCE.x, BALANCE.y, 8.03, .8), turned('foot', [(0, 0), (1.25, 0), (1.25, 7.15), (0, 7.15)], PIN, FOOT)], 62, 2.18)
for k, (x, y, z) in enumerate([(9.7, 7.6, 4.73), (-3.2, 11.6, 4.73), (10.6, -5.4, 4.88), (4.6, -11.0, 4.88), (FOOT.x, FOOT.y, 8.03)]): group(f'screw{k}', (x, y), screw(x, y, z, .75), 71 + k * 2.2, 2.22 + k * .05, None, 5.0)
# ---- the fall together, the run, and the parting
def air(t, lift, when):
    if when is None: return 0.0
    down = 1 - physics.snap(t - when + .42, .42, .10) if t > when - .42 else 1.0; up = ease(span(t, 4.22 + (75 - min(75, lift)) * .0022, 4.80 + (75 - min(75, lift)) * .0022)); return max(down, up)
for i, (e, lift, when, spin, extra) in enumerate(parts):
    loose = lambda t, lift=lift, when=when, i=i: air(t, lift, when)
    bake(e, 'location', lambda f, a=loose, lift=lift, i=i: (lift * a(T(f)) * .38 + .35 * a(T(f)) * math.sin(2 * math.pi * T(f) / 5 + i)) * mm, index=2)
    bake(e, 'rotation_euler', lambda f, a=loose, spin=spin, extra=extra, i=i: (spin(T(f)) if spin else 0) + (extra * 2 * math.pi + (0 if extra else .5 * (-1) ** i)) * a(T(f)) * (1 if i else 0), index=2)
# ---- light: metal needs bright and dark things to look at
sky('flat', (.62, .74, .84), .16)
floor = box('floor', (1.2, 1.2, .002), (0, 0, -.0068), mat('floor', '#0d2f2a', .50, rough_var=.05)); turned('stand', [(0, -1.6), (10.5, -1.6), (10.5, -5.8), (0, -5.8)], mat('stand', '#0a2420', .35), (0, 0), 0, 96)
area((-.075, .05, .11), (0, 0, 0), .040, .078, (1, .95, .88)); area((.10, -.02, .07), (0, 0, .005), .05, .040, (.75, .88, 1)); area((0, .16, .06), (0, 0, .01), .12, .085, (1, 1, 1), .025)
for x, y, w in ((-.05, .13, .03), (.10, .10, .02), (-.13, -.02, .03)): c = box('flag', (w, .002, .12), (x, y, .10), mat('flag', '#050506', .9)); c.rotation_euler[2] = math.atan2(-x, y) if y else 0; c.visible_camera = False; c.visible_shadow = False
probe((0, 0, .012), .06, .002)
loose = lambda f: air(T(f), 40, 1.5); near = lambda f: ease(span(T(f), .3, 2.5)) * (1 - ease(span(T(f), 4.1, 5.0)))
def eye(f):
    k = near(f); a = deg(-62 + 40 * math.sin(math.pi * span(T(f), 0, 5)) * 1.0); r = lerp(.126, .0685, k); up = lerp(deg(20), deg(47), k); look = aim(f); return look + Vector((r * math.cos(up) * math.cos(a), r * math.cos(up) * math.sin(a), r * math.sin(up)))
def aim(f): k = near(f); return Vector((lerp(0, -.0018, k), lerp(0, -.0012, k), lerp(.0150, .0035, k)))
camera(eye, aim, lens=70, fstop=lambda f: lerp(30, 34, near(f)), focus=aim)
go('watch')
