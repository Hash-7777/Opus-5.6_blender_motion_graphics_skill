# Copyright (c) 2026 Seif Hashish. MIT License.
"""SILK: a sheet lies on a marble floor. Somebody stands up under it, turns once round, and is gone; the sheet falls on an empty
floor. The cloth is worked out once by Blender's cloth solver against a body nobody ever sees, and kept in out/silk.npy."""
import os, sys; sys.path.insert(0, os.environ['KIT'])
from bl_kit import *
from surfaces import Surface
import numpy as np
s = start('silk', 150, exposure=.10, view='AgX - Medium High Contrast'); s.render.use_motion_blur = False; T = lambda f: (f - 1) / 30
STEP, RAD, PRE = float(os.environ.get('STEP', .017)), 1.62, 20; HERE = os.path.dirname(os.path.abspath(__file__)); CACHE = os.path.join(HERE, 'out', f'silk-{round(STEP * 1000)}.npy')
UP0, UP1, SPIN0, SPIN1, GONE = -.35, 1.40, 1.25, 3.35, 3.60
# ---- a round sheet: points in a honeycomb, so that no fold has a favorite way to go, and a true circle for its hem
from mathutils.geometry import delaunay_2d_cdt
n_ = round(2 * math.pi * RAD / STEP); hem = [Vector((RAD * math.cos(2 * math.pi * i / n_), RAD * math.sin(2 * math.pi * i / n_))) for i in range(n_)]; q_ = int(RAD / STEP) + 2
net = [v for j in range(-q_ - 20, q_ + 20) for i in range(-q_, q_) for v in [Vector(((i + (j % 2) / 2) * STEP, j * STEP * .866))] if v.length < RAD - STEP * .6]
V, _, FA, *_ = delaunay_2d_cdt(hem + net, [(i, (i + 1) % n_) for i in range(n_)], [], 1, 1e-5); V = [(v.x, v.y, .006 * math.sin(v.x * 9 + 2 * math.sin(v.y * 4)) * math.sin(v.y * 7)) for v in V]
S = Surface('silk'); fine = S.noise(900, 2, .5, 0, (1, .06, 1)); SILK = S.done(S.color('#b4061d', (fine * .25, '#8d0214')), .40 + fine * .10, [(fine, .00003)], spec=.40, sheen=.05, brushed=.55)
sheet = mesh('sheet', V, FA, SILK); sheet.location.z = .012
for p in sheet.data.polygons: p.use_smooth = True
def body():
    """Head, neck, shoulders, chest, waist, hips and two arms held a little away: balls and rods grown together."""
    b = bpy.data.metaballs.new('body'); b.resolution = .035; b.threshold = .1; o = bpy.data.objects.new('body', b); s.collection.objects.link(o)
    def rod(p, q, r0, r1, n=9):
        for i in range(n): u = i / (n - 1); e = b.elements.new(); e.co = Vector(p).lerp(Vector(q), u); e.radius = lerp(r0, r1, u) * 1.30; e.stiffness = 2
    rod((0, -.01, 1.63), (0, .01, 1.56), .105, .092, 4); rod((0, .01, 1.50), (0, .01, 1.40), .05, .055, 3); rod((-.15, .01, 1.36), (.15, .01, 1.36), .07, .07, 7); rod((0, 0, 1.32), (0, 0, 1.05), .135, .105); rod((0, 0, 1.05), (0, 0, .88), .105, .15, 5); rod((0, 0, .88), (0, 0, .30), .15, .10)
    for sx in (-1, 1): rod((sx * .18, .01, 1.35), (sx * .40, -.05, 1.12), .050, .040, 8); rod((sx * .40, -.05, 1.12), (sx * .60, -.16, 1.04), .040, .030, 8); rod((sx * .60, -.16, 1.04), (sx * .70, -.20, 1.05), .032, .020, 4)
    bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); return link(bpy.data.objects.new('body', me))
def solve():
    t0 = time.time(); g = body(); fl = box('under', (8, 8, .4), (0, 0, -.2)); s.frame_start, s.frame_end = 1, 150 + PRE
    for o, th, fr in ((g, .012, 5), (fl, .004, 8)): o.modifiers.new('c', 'COLLISION'); o.collision.thickness_outer = th; o.collision.cloth_friction = fr; o.collision.damping = .4
    for f in range(0, 152 + PRE):
        t = T(f - PRE); up = ease(span(t, UP0, UP1)); g.location = (0, 0, -1.80 + 1.80 * up); g.rotation_euler = (0, 0, 2 * math.pi * 1.15 * ease(span(t, SPIN0, SPIN1))); k = 1.0 if t < GONE else .001; g.scale = (k, k, k)
        if t >= GONE: g.location = (0, 0, -3)
        for p in ('location', 'rotation_euler', 'scale'): g.keyframe_insert(p, frame=f)
    c = sheet.modifiers.new('cloth', 'CLOTH'); q = c.settings; q.quality = 7; q.mass = .16; q.air_damping = 2.6; q.tension_stiffness = q.compression_stiffness = 22; q.shear_stiffness = 8; q.bending_stiffness = .03; q.tension_damping = q.compression_damping = 4; q.bending_damping = .3; k = c.collision_settings; k.collision_quality = 3; k.distance_min = .004; k.use_self_collision = True; k.self_distance_min = .004; k.self_friction = 2
    for f, v in ((1, 2.6), (int(GONE * 30) + PRE, 2.6), (int(GONE * 30) + PRE + 3, .35)): q.air_damping = v; q.keyframe_insert('air_damping', frame=f)          # held up by somebody it sails; with nobody it drops
    c.point_cache.frame_start, c.point_cache.frame_end = 1, 150 + PRE; out = np.empty((150, len(V), 3), 'f4')
    for f in range(1, 151 + PRE):
        s.frame_set(f)
        if f > PRE: e = sheet.evaluated_get(bpy.context.evaluated_depsgraph_get()); a = np.empty(len(V) * 3, 'f4'); e.data.vertices.foreach_get('co', a); out[f - PRE - 1] = a.reshape(-1, 3)
        if f % 25 == 0: print(f'SHOT cloth {f} of {150 + PRE}: {time.time() - t0:.0f} s', flush=True)
    sheet.modifiers.remove(c); bpy.data.objects.remove(g); bpy.data.objects.remove(fl); s.frame_start, s.frame_end = 1, 150; os.makedirs(os.path.dirname(CACHE), exist_ok=True); np.save(CACHE, out); return out
C = np.load(CACHE) if os.path.exists(CACHE) else solve()
sheet.modifiers.new('thick', 'SOLIDIFY').thickness = .0016
def before(f): sheet.data.vertices.foreach_set('co', C[f - 1].ravel()); sheet.data.update()
# ---- a white hall, marble underfoot, daylight through tall arches
S = Surface('marble', True); v = S.noise(1.1, 9, .62, 1.6); vein = ((v - .5).abs()).step(0, .030, 1, 0) * S.noise(.8, 3).step(.40, .62); tile = ((S.x * (1 / .9)).frac() - .5).abs().max(((S.y * (1 / .9)).frac() - .5).abs()).step(.4965, .5, 0, 1); MARBLE = S.done(S.color('#ece8e1', (S.noise(.7, 5).step(.4, .7) * .4, '#d8d2c8'), (vein * .55, '#8d8a88'), (tile * .6, '#77706a')), .10 + S.noise(6, 4).step(.4, .7) * .06, [(1 - tile, .0008)], spec=.6)
WALL = plaster_ = __import__('surfaces').plaster('hall', '#e9e4da', '#d6cfc2', '#b8ad9c')
box('floor', (14, 14, .1), (0, 0, -.05), MARBLE); arch = lambda x, w, h: [(x - w / 2, 0)] + [(x + w / 2 * math.cos(math.radians(a)), h + w / 2 * math.sin(math.radians(a))) for a in range(180, -1, -6)] + [(x + w / 2, 0)]
back = outline('back', [[(-6, -.2), (6, -.2), (6, 5.2), (-6, 5.2)]] + [arch(x, 1.15, 2.5) for x in (-3.4, -1.7, 0, 1.7, 3.4)], .55, WALL, .012); back.location = (0, 3.3, 0); box('beyond', (14, .1, 6), (0, 5.4, 3), glow('air', '#dfeaf5', 1.25))
side = outline('side', [[(-6, -.2), (6, -.2), (6, 5.2), (-6, 5.2)]] + [arch(x, 1.15, 2.6) for x in (-3.0, -1.2, .6, 2.4)], .5, WALL, .012); side.rotation_euler = (math.pi / 2, 0, math.pi / 2); side.location = (-3.7, 0, 0); r_ = box('right', (.2, 14, 5.4), (4.2, 0, 2.6), WALL)
sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 4.6; sun.angle = math.radians(.8); sun.color = (1, .92, .80); o = link(bpy.data.objects.new('sun', sun)); o.rotation_euler = Vector((.80, .20, -.60)).to_track_quat('-Z', 'Y').to_euler()
sky('flat', (.72, .82, 1.0), .55); area((-3.2, -1.5, 2.6), (0, 0, .8), 2.2, 60, (.88, .94, 1)); area((2.8, -2.8, 2.4), (0, 0, .7), 1.8, 26, (1, .95, .9)); mirror((0, 0, .002), 9, 9, .4); probe((0, 0, 1.6), 5)
a = lambda f: math.radians(-90 + lerp(-15, 17, span(T(f), 0, 5))); camera(lambda f: Vector((4.6 * math.cos(a(f)), 4.6 * math.sin(a(f)), 1.05)), (0, 0, .86), lens=42, fstop=2.8, focus=(0, -.15, 1.0))
go('silk', before)
