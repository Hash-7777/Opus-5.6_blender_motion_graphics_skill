# Copyright (c) 2026 Seif Hashish. MIT License.
"""PINS: twenty-two thousand pins push out of a wall, become an eye, and look at you. Everything is one number a pin."""
import os, sys; sys.path.insert(0, os.environ['KIT'])
from bl_kit import *
import numpy as np
s = start('pins', 150, view='AgX - Medium High Contrast', exposure=.35); s.render.use_motion_blur = False
NX, NY, P = 184, 122, .010; T = lambda f: (f - 1) / 30
gx, gy = np.meshgrid((np.arange(NX) - (NX - 1) / 2) * P, (np.arange(NY) - (NY - 1) / 2) * P); gx = gx + (np.arange(NY)[:, None] % 2) * P / 2 - P / 4; X, Y = gx.ravel(), gy.ravel(); N = len(X); rnd = np.random.default_rng(3); jit = rnd.uniform(-1, 1, N)
SEG = 14; R = P * .455; prof = [(R, 0.0), (R, -.0016), (R * .86, -.0004), (R * .5, .0002), (0, .0004)]          # a pin: a long shaft, a softly domed head
ang = np.arange(SEG) * 2 * np.pi / SEG; ring = lambda r: np.stack([r * np.cos(ang), r * np.sin(ang)], 1)
rows = [(R, None), (R, -.0016), (R * .84, -.0003), (R * .45, .0004)]; V = len(rows) * SEG + 1
vx = np.concatenate([ring(r) for r, _ in rows] + [np.zeros((1, 2))]); base = (X[:, None] + vx[None, :, 0], Y[:, None] + vx[None, :, 1])
q = [];
for k in range(len(rows) - 1): q += [(k * SEG + i, k * SEG + (i + 1) % SEG, (k + 1) * SEG + (i + 1) % SEG, (k + 1) * SEG + i) for i in range(SEG)]
tri = [((len(rows) - 1) * SEG + i, (len(rows) - 1) * SEG + (i + 1) % SEG, V - 1) for i in range(SEG)]
loops = np.concatenate([np.array(q).ravel(), np.array(tri).ravel()]); per = np.array([4] * len(q) + [3] * len(tri)); L = len(loops)
me = bpy.data.meshes.new('pins'); me.vertices.add(N * V); me.loops.add(N * L); me.polygons.add(N * len(per)); me.loops.foreach_set('vertex_index', (loops[None] + np.arange(N)[:, None] * V).ravel().astype('i4')); tot = np.tile(per, N); me.polygons.foreach_set('loop_start', (np.cumsum(tot) - tot).astype('i4')); me.polygons.foreach_set('use_smooth', np.ones(N * len(per), bool))
col = me.color_attributes.new('col', 'FLOAT_COLOR', 'POINT'); me.update(calc_edges=True); ob = link(bpy.data.objects.new('pins', me)); ob.rotation_euler = (math.pi / 2, 0, 0)          # the wall stands up and faces the lens
m = bpy.data.materials.new('pin'); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; b = n['Principled BSDF']; a = n.new('ShaderNodeVertexColor'); a.layer_name = 'col'; l.new(a.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .34; b.inputs['Coat Weight'].default_value = .25; b.inputs['Coat Roughness'].default_value = .12; me.materials.append(m)

sm = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); C = lambda h: np.array(lin(h))
INK, WHITE, SKIN, HOT, DEEP, BLACK = C('#171a22'), C('#f4f1ea'), C('#232836'), C('#ff5a1f'), C('#7a1500'), C('#030304')
def key(t, *ks):
    """Value at t from (time, value) keys, soft between them."""
    for (a, u), (b, v) in zip(ks, ks[1:]):
        if t <= b: return u + (v - u) * ease((t - a) / (b - a)) if t > a else u
    return ks[-1][1]
def picture(t):
    open_ = key(t, (.55, 0), (1.05, 1.06), (1.25, 1), (3.62, 1), (3.74, .04), (3.80, .04), (3.98, 1), (4.45, 1), (4.80, 0)); look = key(t, (1.35, 0), (1.55, -1), (2.10, -1), (2.38, 1), (2.95, 1), (3.20, 0)); up = key(t, (1.35, 0), (1.55, .25), (2.10, .25), (2.38, -.3), (2.95, -.3), (3.20, 0)); wide = key(t, (3.15, 1), (3.35, 1.28), (4.4, 1.2), (4.7, 1))
    w = .46; bend = np.clip(1 - (X / w) ** 2, 0, 1); hi = open_ * .235 * bend ** .80 * (1 + .18 * X / w); lo = -open_ * .150 * bend ** .9; mid = .006 * bend
    inside = sm(Y, lo + mid - .006, lo + mid + .006) * (1 - sm(Y, hi + mid - .006, hi + mid + .006)) * (np.abs(X) < w) * sm(open_, .05, .10)
    cx, cy = look * .150, up * .05 + .028; r = np.hypot(X - cx, Y - cy); th = np.arctan2(Y - cy, X - cx); iris = 1 - sm(r, .128, .140); pupil = 1 - sm(r, .046 * wide, .054 * wide); spark = 1 - sm(np.hypot(X - cx - .046, Y - cy - .052), .017, .025); rim = np.exp(-((r - .128) / .010) ** 2)
    edge = np.exp(-np.minimum(np.abs(Y - hi - mid), 9) ** 2 / .026 ** 2) * (np.abs(X) < w * 1.05) * (1 - inside); fold = np.exp(-((Y - hi - mid - .070) / .020) ** 2) * bend ** .5 * (np.abs(X) < w)
    brow = np.exp(-((Y - (.265 + .055 * (1 - (X / .5) ** 2) + .02 * open_ - .02)) / .028) ** 2) * (1 - sm(np.abs(X), .36, .50)) * sm(open_, .1, .8)
    d = np.hypot(X, Y); rip = np.sin(d * 34 - t * 2 * np.pi * 1.2) * .5 + .5; calm = 1 - .82 * sm(open_, .0, .8); z = .020 * rip * calm * (1 + .6 * np.exp(-d * 4)) + .0018 * jit
    z = z + (edge * .050 + fold * .022 + brow * .046) * sm(open_, 0, .4); ball = .050 * np.sqrt(np.clip(1 - (X / .52) ** 2 - (Y / .42) ** 2, 0, 1)); eye = ball - .020 + iris * (.026 + .010 * np.cos(th * 22) * (1 - pupil)) - pupil * .052 + spark * .070 + rim * .010; z = z * (1 - inside) + eye * inside
    c = INK[None] + (rip * calm * .35)[:, None] * (C('#3a4358') - INK)[None]; c = c + (edge * .55 + brow * .9)[:, None].clip(0, 1) * sm(open_, 0, .4) * (C('#0b0c10') - c); c = c + (fold * .6)[:, None] * (C('#3d465c') - c)
    k = (np.cos(th * 22) * .5 + .5) * .55 + .45 * sm(r, .05, .125); ic = DEEP[None] + k[:, None] * (HOT - DEEP)[None]; ic = ic + (rim * .85)[:, None] * (BLACK - ic); e = WHITE[None] * (1 - .20 * sm(np.abs(X), .22, .46)[:, None]); e = e + iris[:, None] * (ic - e); e = e + pupil[:, None] * (BLACK - e); e = e + spark[:, None] * (np.array([1.6, 1.6, 1.6]) - e); c = c + inside[:, None] * (e - c)
    return z, np.clip(c, 0, 2)
co = np.empty((N, V, 3), 'f4'); co[..., 0], co[..., 1] = base; cc = np.ones((N, V, 4), 'f4')
def before(f):
    z, c = picture(T(f))
    for k, (r, dz) in enumerate(rows): co[:, k * SEG:(k + 1) * SEG, 2] = -.05 if dz is None else (z + dz)[:, None]
    co[:, -1, 2] = z + .0006; cc[..., :3] = c[:, None]; me.vertices.foreach_set('co', co.ravel()); col.data.foreach_set('color', cc.ravel()); me.update()
back = box('back', (4, .01, 3), (0, .052, 0), mat('back', '#050608', .8))
sky('flat', (.05, .06, .09), .35); area((-1.05, -.62, .85), (0, 0, 0), .42, 36, (1, .93, .84)); area((1.2, -.7, -.3), (.1, 0, 0), .8, 5, (.55, .68, 1)); area((0, -1.3, 1.1), (0, 0, 0), .9, 7, (1, 1, 1))
u = lambda f: 2 * math.pi * (f - 1) / 150          # the lens goes once round a small ellipse, so the film can start again without a seam
camera(lambda f: Vector((.44 * math.cos(u(f)), -.98, .02 - .26 * math.cos(u(f) + .9))), (0, 0, .030), lens=34, fstop=5.6, focus=lambda f: Vector((0, -.04, 0)))
go('pins', before)
