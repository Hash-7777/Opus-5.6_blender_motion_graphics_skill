# Copyright (c) 2026 Seif Hashish. MIT License.
"""PAPER: a sea of cut paper, moved by hand, two pictures a pose. A paper whale leaves the water, turns under a paper sun
and goes back in. The sheets are real sheets: 1.2 mm thick, a gap between them, one lamp, and every shadow is true."""
import os, sys; sys.path.insert(0, os.environ['KIT'])
from bl_kit import *
from surfaces import Surface
import random
s = start('paper', 150, exposure=.10, view='AgX - Medium High Contrast'); s.render.use_motion_blur = False
TWOS = lambda f: ((f - 1) // 2) * 2 + 1; T = lambda f: (TWOS(f) - 1) / 30; rnd = random.Random(5)
def nudge(f, k, a): r = random.Random(TWOS(f) * 131 + k * 17); return Vector((r.uniform(-a, a), 0, r.uniform(-a, a)))      # a hand never puts a sheet back in quite the same place
def sheet(name, a, b):
    S = Surface(name); fiber = S.noise(170, 5, .7, .8, (1, 1, .35)); cloud = S.noise(7, 4, .6); fleck = S.cells(300).step(.03, .10, 1, 0) * S.noise(50, 2).step(.58, .66)
    return S.done(S.color(a, (cloud.step(.35, .7) * .30, b), (fiber.step(.45, .75) * .22, b), (fleck * .35, b)), .92, [(cloud, .0012), (fiber, .00035)], spec=.18, sheen=.15)
C = {k: sheet(k, *v) for k, v in dict(sky=('#f7c9a0', '#eeb287'), sun1=('#ff6b4a', '#ea5534'), sun2=('#ff8c5f', '#f07a4d'), sun3=('#ffae7d', '#f59c69'), cloud=('#fff6e8', '#efe0c8'), w1=('#9fd3c7', '#86c1b4'), w2=('#6dbab1', '#57a79e'), w3=('#3d9a9a', '#2f8786'), w4=('#21757f', '#18646e'), w5=('#125566', '#0c4656'), w6=('#0b3a4c', '#072d3d'), whale=('#28476b', '#1d3757'), belly=('#f3e6d0', '#e0cfb2'), foam=('#fffaf0', '#eee3d0'), frame=('#082532', '#051b26'), frame2=('#0e3444', '#0a2937')).items()}
THICK = .0012
def cut(name, loops, m, y, at=(0, 0)): o = outline(name, loops, THICK, C[m], .00018, 1); o.location = (at[0], y, at[1]); return o
circle = lambda r, n=72, c=(0, 0): [(c[0] + r * math.cos(2 * math.pi * i / n), c[1] + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
W, H = 1.60, .90
def set_loop(o, pts):
    p = o.data.splines[0].points
    for q, (x, z) in zip(p, pts): q.co = (x, z, 0, 1)
moves = []                                                     # each: a function of the frame that sets one thing
# ---- behind: sky, sun in three sheets, clouds on threads
cut('sky', [[(-1.6, -1), (1.6, -1), (1.6, 1), (-1.6, 1)]], 'sky', .34)
for k, (r, m) in enumerate(((.335, 'sun3'), (.255, 'sun2'), (.175, 'sun1'))):
    ray = [(r * (1 + (.045 if i % 2 else 0) * (k == 0)) * math.cos(2 * math.pi * i / 72), r * (1 + (.045 if i % 2 else 0) * (k == 0)) * math.sin(2 * math.pi * i / 72)) for i in range(72)]; o = cut('sun', [ray], m, .315 - k * .020, (.02, .10))
    moves.append(lambda f, o=o, k=k: setattr(o, 'location', Vector((.02, o.location.y, .10 + .008 * math.sin(2 * math.pi * T(f) / 5))) + nudge(f, k, .0004))); k == 0 and moves.append(lambda f, o=o: setattr(o, 'rotation_euler', (math.pi / 2, math.radians(10) * (T(f) / 5) * 2, 0)))
def cloud(x, z, w, y, k):
    n = 60; pts = [(-w / 2, 0), (w / 2, 0)]; puffs = [(-.30, .10, .13), (-.08, .17, .19), (.17, .13, .15), (.36, .06, .10), (-.42, .05, .08)]
    top = [(w * (.5 - i / n), max([0] + [w * (cz + math.sqrt(max(0, r * r - (.5 - i / n - cx) ** 2))) for cx, cz, r in puffs if abs(.5 - i / n - cx) < r])) for i in range(1, n)]
    o = cut('cloud', [pts + top], 'cloud', y); th = box('thread', (.0006, .0006, 1), (0, y, 0), C['frame2'])
    def go_(f, o=o): x_ = x + .05 * math.sin(2 * math.pi * (T(f) / 5 + k * .3)); o.location = Vector((x_, y, z)) + nudge(f, 40 + k, .0006); o.rotation_euler = (math.pi / 2, math.radians(2.5) * math.sin(2 * math.pi * (T(f) / 5 * 2 + k * .21)), 0); th.location = (x_, y + .001, z + .5 + w * .2)
    moves.append(go_)
cloud(-.52, .20, .34, .25, 0); cloud(.55, .27, .28, .23, 1); cloud(.36, .06, .20, .285, 2)
# ---- the sea: six sheets, each cut in scallops, going round like the rollers of an old stage
def sea(k, y, z, pitch, height, runs, m):
    n = 16; pts = []; x = -1.6 - pitch * 2
    while x < 1.6 + pitch * 2:
        for i in range(n): u = i / n; pts.append((x + u * pitch + .10 * pitch * math.sin(2 * math.pi * u), height * (abs(math.cos(math.pi * u)) ** 1.5)))
        x += pitch
    o = cut('sea', [pts + [(x, -.9), (-1.6 - pitch * 2, -.9)]], m, y); band = cut('foam', [[(a, b + .0) for a, b in pts] + [(a, b - .010 - .006 * math.sin(a * 40)) for a, b in reversed(pts)]], 'foam', y - .0016) if k in (1, 3, 5) else None
    def go_(f):
        t = T(f) / 5; p = Vector((((runs * t) % 1.0) * pitch, y, z + .013 * math.sin(2 * math.pi * (t * 2 + k * .27)))) + nudge(f, 10 + k, .0006); o.location = p
        if band: band.location = p + Vector((0, -.0016, 0))
    moves.append(go_)
LAYERS = [(.19, -.105, .26, .040, 2, 'w1'), (.145, -.150, .22, .046, -2, 'w2'), (.10, -.200, .30, .055, 2, 'w3'), (.02, -.250, .25, .058, -3, 'w4'), (-.03, -.310, .34, .066, 2, 'w5'), (-.08, -.375, .28, .070, -3, 'w6')]
for k, (y, z, p, h, r, m) in enumerate(LAYERS): sea(k, y, z, p, h, r, m)
# ---- the whale: drawn along a line, then bent round the arc of its jump
def smooth(pts, n=8):
    out = []; N = len(pts)
    for i in range(N):
        a, b, c, d = (Vector(pts[(i + j) % N]) for j in (-1, 0, 1, 2))
        for q in range(n): t = q / n; out.append(tuple(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)))
    return out
BODY = smooth([(.300, .010), (.285, .062), (.220, .100), (.110, .116), (-.010, .098), (-.130, .058), (-.225, .026), (-.268, .024), (-.315, .070), (-.372, .092), (-.352, .040), (-.330, .008), (-.352, -.030), (-.366, -.082), (-.312, -.050), (-.262, -.006), (-.200, -.012), (-.090, -.048), (.030, -.074), (.150, -.078), (.250, -.052)])
BELLY = smooth([(.296, -.002), (.225, .004), (.120, -.018), (.010, -.036), (-.070, -.044), (.030, -.071), (.150, -.075), (.248, -.049)]); FIN = smooth([(.115, -.020), (.075, -.030), (.030, -.090), (-.030, -.150), (-.020, -.095), (.020, -.020), (.070, .004)])
R0, CZ = .43, -.375
def bend(p, a): x, z = p; q = a - x / R0; r = R0 + z; return (-r * math.cos(q) * 1.18 if False else r * math.sin(-q + math.pi / 2) * 1.0, r * math.cos(-q + math.pi / 2))
def path(p, u): x, z = p; q = lerp(math.radians(232), math.radians(-52), u) - x / R0; r = R0 + z; return (r * math.cos(q) * 1.12, CZ + r * math.sin(q))
Y = .062; whale = [(cut('body', [BODY], 'whale', Y), BODY), (cut('belly', [BELLY], 'belly', Y - .003), BELLY), (cut('fin', [FIN], 'whale', Y - .0075), FIN)]
GROOVES = [smooth([(.262 - i * .012, -.012 - i * .009), (.130 - i * .02, -.034 - i * .008), (.02 - i * .01, -.050 - i * .005), (.02 - i * .01, -.0525 - i * .005), (.130 - i * .02, -.037 - i * .008), (.262 - i * .012, -.0145 - i * .009)], 6) for i in range(3)]; whale += [(cut('groove', [g], 'sun3', Y - .0045), g) for g in GROOVES]
EYE = circle(.0085, 20, (.212, .030)); GL = circle(.0030, 12, (.2145, .033)); whale += [(cut('eye', [EYE], 'foam', Y - .003), EYE), (cut('pupil', [circle(.0052, 16, (.2125, .030))], 'frame', Y - .0045), circle(.0052, 16, (.2125, .030)))]
UP, DOWN = .80, 3.55; along = lambda t: span(t, UP, DOWN) + .0 * math.sin(t)
def flight(t): q = span(t, UP, DOWN); return .5 + .5 * ((2 * q - 1) * .72 + (2 * q - 1) ** 3 * .28)                      # slower at the top, as anything thrown is
def swim(f):
    u = flight(T(f)); flap = math.radians(18) * math.sin(2 * math.pi * T(f) * 1.6); n = nudge(f, 77, .0008)
    for o, pts in whale:
        q = pts
        if o.name.startswith('fin'): c, d = math.cos(flap), math.sin(flap); q = [(.07 + (x - .07) * c - z * d, (x - .07) * d + z * c) for x, z in pts]
        if o.name.startswith('body'): wag = .035 * math.sin(2 * math.pi * T(f) * 1.6 + 1); q = [(x, z + wag * max(0, (-.12 - x) / .24) ** 2) for x, z in pts]
        set_loop(o, [path(p, u) for p in q]); o.location = Vector((n.x, o.location.y, n.z))
moves.append(swim)
# ---- spray: paper drops thrown up where it leaves and where it lands
DROP = smooth([(0, .020), (.008, .002), (.006, -.009), (0, -.012), (-.006, -.009), (-.008, .002)], 5)
def spray(x0, t0, n, seed, push):
    q = random.Random(seed)
    for i in range(n):
        a = math.radians(q.uniform(52, 128)); v = q.uniform(1.0, 2.15); sc = q.uniform(.6, 1.5); o = cut('drop', [[(x * sc, z * sc) for x, z in DROP]], q.choice(['foam', 'w1', 'foam', 'w2']), q.uniform(.035, .090)); x1 = x0 + q.uniform(-.07, .07); d = q.uniform(0, .12); y = o.location.y
        def go_(f, o=o, a=a, v=v, x1=x1, d=d, y=y):
            t = max(0, T(f) - t0 - d); vx, vz = v * math.cos(a) + push, v * math.sin(a); z = -.21 + vz * t - .5 * 5.2 * t * t; o.location = (x1 + vx * t, y, z if t > 0 else -.6); o.rotation_euler = (math.pi / 2, math.atan2(vx, vz - 5.2 * t), 0); o.hide_render = not (0 < t and z > -.5)
        moves.append(go_)
spray(-.40, 1.08, 22, 3, .10); spray(.42, 2.92, 30, 4, .12)
# ---- the theater: two sheets with a cut-out window in front of it all
def window(y, w, h, wob, m, k):
    n = 96; inner = [(w * (abs(math.cos(a)) ** .55) * (1 if math.cos(a) > 0 else -1) * (1 + wob * math.sin(a * 9 + k)), h * (abs(math.sin(a)) ** .55) * (1 if math.sin(a) > 0 else -1) * (1 + wob * math.sin(a * 11 + k))) for a in [2 * math.pi * i / n for i in range(n)]]
    cut('window', [[(-1.8, -1.2), (1.8, -1.2), (1.8, 1.2), (-1.8, 1.2)], inner], m, y)
window(-.16, .715, .392, .008, 'frame2', 0); window(-.21, .740, .410, .006, 'frame', 2)
def before(f):
    for m in moves: m(f)
before(1)
# ---- one lamp, high on the left, and a little of it back from the room
area((-.95, -1.25, 1.15), (.05, .1, -.05), .16, 62, (1, .90, .76)); area((1.3, -1.1, .2), (0, 0, 0), 1.2, 9, (.70, .84, 1)); area((0, .02, .62), (0, .33, .1), .5, 5, (1, .72, .5), .05); sky('flat', (.9, .85, .8), .28)
u = lambda f: 2 * math.pi * T(f) / 5; camera(lambda f: Vector((.10 * math.sin(u(f)), -2.05, .05 + .03 * math.cos(u(f)))), (0, 0, 0), lens=48, fstop=2.0, focus=(0, .05, 0))
go('paper', before)
