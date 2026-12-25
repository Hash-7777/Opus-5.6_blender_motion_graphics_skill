# Copyright (c) 2026 Seif Hashish. MIT License.
"""BANNER: four solid blocks are typed like a word. From here they read TEXT; each one turns a quarter, and the same blocks read FILM.
A block is what two letters have in common: one letter cut through it from the front, the other from the side."""
import os, sys; sys.path.insert(0, os.environ['KIT'])
from bl_kit import *
from surfaces import Surface
import bmesh
s = start('banner', 150, exposure=.25, view='AgX - Medium High Contrast'); t_ = lambda f: (f - 1) / 30
H, K = .34, .27; S = K * 1.30          # how tall the letters are, how wide, how far apart
# ---- the letters, drawn in a box one wide and 1.26 high
h, w, b = 1.26, 1.0, .27; a = .245; d = .34; q = (w - 2 * d) / (2 * (w - d)); m = 1.06; o = (w - m) / 2
LETTER = dict(
    T=[(0, h), (0, h - a), (.5 - b / 2, h - a), (.5 - b / 2, 0), (.5 + b / 2, 0), (.5 + b / 2, h - a), (w, h - a), (w, h)],
    E=[(.04, 0), (.94, 0), (.94, a), (.04 + b, a), (.04 + b, h / 2 - a / 2), (.86, h / 2 - a / 2), (.86, h / 2 + a / 2), (.04 + b, h / 2 + a / 2), (.04 + b, h - a), (.94, h - a), (.94, h), (.04, h)],
    X=[(0, 0), (d, 0), (.5, h * q), (w - d, 0), (w, 0), ((w + d) / 2, h / 2), (w, h), (w - d, h), (.5, h * (1 - q)), (d, h), (0, h), ((w - d) / 2, h / 2)],
    F=[(.06, 0), (.06 + b, 0), (.06 + b, h / 2 - a / 2 - .03), (.86, h / 2 - a / 2 - .03), (.86, h / 2 + a / 2 - .03), (.06 + b, h / 2 + a / 2 - .03), (.06 + b, h - a), (.95, h - a), (.95, h), (.06, h)],
    I=[(.5 - b / 2, 0), (.5 + b / 2, 0), (.5 + b / 2, h), (.5 - b / 2, h)],
    L=[(.08, 0), (.94, 0), (.94, a), (.08 + b, a), (.08 + b, h), (.08, h)],
    M=[(o, 0), (o + .24, 0), (o + .24, .80), (.5, .20), (o + m - .24, .80), (o + m - .24, 0), (o + m, 0), (o + m, h), (o + m - .26, h), (.5, .63), (o + .26, h), (o, h)])
def cut(name, letter, side, material):
    """A letter pushed through the block from the front (side 0) or from the right (side 1)."""
    g = bmesh.new(); far = K * .8; ring = [[g.verts.new(((u - .5) * K, e, z * H / h) if not side else (e, -(u - .5) * K, z * H / h)) for u, z in LETTER[letter]] for e in (-far, far)]; n = len(ring[0])
    g.faces.new(ring[0]); g.faces.new(ring[1][::-1]); [g.faces.new((ring[0][i], ring[1][i], ring[1][(i + 1) % n], ring[0][(i + 1) % n])) for i in range(n)]
    bmesh.ops.recalc_face_normals(g, faces=g.faces); me = bpy.data.meshes.new(name); g.to_mesh(me); g.free(); x = bpy.data.objects.new(name, me); s.collection.objects.link(x); me.materials.append(material); return x
P = Surface('bone'); IVORY = P.done(P.color('#f3efe5', (P.noise(9, 4).step(.4, .75) * .22, '#d9d2c2')), .46 + P.noise(40, 4) * .16, [(P.noise(260, 3), .00012)], spec=.4)
G = Surface('gold'); GOLD = G.done(G.color('#e0b24a', (G.noise(6, 4).step(.4, .7) * .30, '#b98528')), .20 + G.noise(14, 4) * .16 + G.scratches() * .10, [(G.noise(300, 3), .00006)], metal=.72)
blocks = []
for i, (front, side) in enumerate(zip('TEXT', 'FILM')):
    x, y = cut(front, front, 0, GOLD), cut(side, side, 1, IVORY); k = x.modifiers.new('both', 'BOOLEAN'); k.operation, k.solver, k.object, k.material_mode = 'INTERSECT', 'EXACT', y, 'TRANSFER'
    bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(x.evaluated_get(bpy.context.evaluated_depsgraph_get())); x.modifiers.clear(); x.data = me; bpy.data.objects.remove(y)
    c = x.modifiers.new('edge', 'BEVEL'); c.width, c.segments, c.limit_method, c.angle_limit, c.use_clamp_overlap = .0022, 3, 'ANGLE', math.radians(35), True; [setattr(p, 'use_smooth', True) for p in me.polygons]; c.harden_normals = True
    x.location.x = (i - 1.5) * S; blocks.append(x)
F_ = Surface('stage'); box('floor', (30, 100, .1), (0, 0, -.05), F_.done(F_.color('#101217', (F_.noise(3, 4).step(.4, .7) * .5, '#0a0b0e')), .07 + F_.noise(7, 5) * .10 + F_.scratches() * .04, [(F_.noise(120, 3), .00008)], spec=.5))
box('wall', (30, .1, 12), (0, 5.5, 6), mat('wall', '#20232b', .85))
# ---- when things happen
TYPE = [.35, .52, .66, .84]; TURN = [1.62 + .10 * i for i in range(4)]; GONE = [4.54, 4.46, 4.38, 4.30]
def keys(t, *ks):
    for (p, u), (r, v) in zip(ks, ks[1:]):
        if t <= r: return u + (v - u) * ease((t - p) / (r - p)) if t > p else u
    return ks[-1][1]
def rise(i):
    def z(f): t = t_(f); return keys(t, (TYPE[i] - .02, -H * 1.1), (TYPE[i] + .09, .022), (TYPE[i] + .19, 0), (GONE[i], 0), (GONE[i] + .10, -H * 1.1))
    return z
def turn(i):
    def r(f): t = t_(f); k = TURN[i]; return math.radians(keys(t, (k, 0), (k + .16, -9), (k + .66, 95), (k + .86, 90))) if t < 4.75 else 0
    return r
for i, x in enumerate(blocks): bake(x, 'location', rise(i), index=2); bake(x, 'rotation_euler', turn(i), index=2)
caret = box('caret', (.020, .020, H * 1.04), (0, 0, H * .52), mat('caret', '#d9b45b', .4), .002)
def slot(t): n = sum(t >= k for k in TYPE) - sum(t >= k for k in GONE); return (n - 2) * S + (0 if n < 4 else .018)
def lit(t): return 1 if TYPE[0] - .1 < t < 1.05 or 4.2 < t < 4.7 else (t * 1.9 + .1) % 1 < .55
bake(caret, 'location', lambda f: Vector((slot(t_(f)), 0, H * .52 if lit(t_(f)) else -1)))
# ---- flat like a page while it is text; a stage with one warm light when it is a film
deep = lambda f: keys(t_(f), (1.55, 0), (2.75, 1), (4.05, 1), (4.62, 0))
flat = area((0, -5, .95), (0, 0, H / 2), .9, 1, (1, .985, .96)); bake(flat.data, 'energy', lambda f: lerp(330, 18, deep(f)))
key = area((1.9, -1.5, 1.7), (0, 0, .12), .55, 1, (1, .80, .56)); bake(key.data, 'energy', lambda f: lerp(0, 95, deep(f)))
rim = area((-1.5, 2.4, 2.3), (0, 0, .2), .7, 1, (.62, .76, 1)); bake(rim.data, 'energy', lambda f: lerp(0, 85, deep(f)))
back = area((0, 2.2, .4), (0, 5.5, 1.1), 1.4, 1, (.62, .72, 1), size_y=.3); bake(back.data, 'energy', lambda f: lerp(4, 46, deep(f)))
for x, w_, e in ((-1.7, 1.1, 46), (1.0, .5, 22), (2.9, .9, 34)): card = area((x, -3.4, .95), (x * .3, 0, .17), w_, 1, (1, .90, .74), size_y=1.9); bake(card.data, 'energy', lambda f, e=e: lerp(0, e, deep(f)))          # three tall windows behind the lens, for the gold to see
foot = area((0, -1.4, -.9), (0, 0, .30), 1.6, 1, (1, .84, .60)); foot.data.use_shadow = False; bake(foot.data, 'energy', lambda f: lerp(0, 13, deep(f)))          # from under the floor, so only what leans down catches it
sky('flat', (.70, .80, 1), .035); mirror((0, 0, .002), 30, 100)
far = lambda f: math.exp(lerp(math.log(40), math.log(2.5), deep(f)))          # from forty meters away a solid block is as flat as print
def eye(f):
    k = deep(f); u = clamp((t_(f) - 1.6) / 2.9); a = math.radians(lerp(0, lerp(15, -13, ease(u)), k)); r = far(f); return Vector((r * math.sin(a), -r * math.cos(a), lerp(H / 2, .27, k)))
camera(eye, lambda f: Vector((0, 0, lerp(H / 2, .158, deep(f)))), lens=lambda f: far(f) * lerp(17.0, 18.2, deep(f)), fstop=lambda f: lerp(11, 3.2, deep(f)), focus=lambda f: Vector((0, -.06, .17)))
go('banner')
