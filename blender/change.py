# Copyright (c) 2026 Seif Hashish. MIT License.
"""One thing becomes another, in one shot, with nothing faded.

  front = turn_into([cup], [bird], 12, 60)          the two stand in the same place; between pictures 12 and 60 the first becomes the second
  front(f)                                          where the change is at picture f, for a ring of light, a lamp, a sound

How it works, and why it looks like something: the skin of the NEW thing is cut into small plates that begin on the OLD one. A front runs through both.
Ahead of it the old thing is whole; behind it, it is gone: cut at the front, not faded. Each plate lifts off, turns over (the old color on its back, the
new one on its face) and lands exactly where the finished thing has its skin, so that nobody can see the real one take over. Its edge glows only while
it moves. Every part of the new thing takes over as soon as its own plates have landed; what lies inside grows in just behind the front.

Let time crawl while it happens (alive.tempo, about a tenth) and run at full speed at the landing. Give the last part a small overshoot of its own."""
from bl_kit import *
from alive import play
from mathutils.bvhtree import BVHTree
import bmesh
import numpy as np

def _skin(o, size, back):
    """The finished shape of an object, in the space of 'back', in triangles no longer than 'size'; and the material of each."""
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = bpy.data.meshes.new_from_object(e); b = bmesh.new(); b.from_mesh(me); b.transform(back @ o.matrix_world); bmesh.ops.triangulate(b, faces=b.faces)
    for _ in range(7):
        long_ = [q for q in b.edges if q.calc_length() > size]
        if not long_: break
        bmesh.ops.subdivide_edges(b, edges=long_, cuts=1); bmesh.ops.triangulate(b, faces=[f for f in b.faces if len(f.verts) > 3])
    b.verts.ensure_lookup_table(); b.faces.ensure_lookup_table(); b.normal_update(); V = np.array([v.co for v in b.verts], float).reshape(-1, 3); F = np.array([[v.index for v in f.verts] for f in b.faces], int).reshape(-1, 3); K = np.array([f.material_index for f in b.faces], int); n = np.array([f.normal for f in b.faces], float).reshape(-1, 3)
    b.free(); bpy.data.meshes.remove(me); return V, F, K, n

def _seen(o, a=None, b=None):
    """The object is there from picture a until just before picture b, and nowhere else."""
    first = bpy.context.scene.frame_start - 1; keys = [(first, a is not None)] + ([(a, False)] if a is not None else []) + ([(b, True)] if b is not None else [])
    for f, h in keys: o.hide_render = h; o.keyframe_insert('hide_render', frame=f)
    for c in _curves(o):
        if c.data_path == 'hide_render':
            for k in c.keyframe_points: k.interpolation = 'CONSTANT'
def _curves(o): return [c for L in o.animation_data.action.layers for s in L.strips for b in s.channelbags for c in b.fcurves]

def turn_into(old, new, begin, end, along=(1, 0, 0), size=None, inside=(), root=None, glow_='#28b4ff', back=None, arc=.10, fly=14, seed=5):
    """old, new: lists of objects, whole and in their places. They stand still while it happens, or ride together on 'root' (an empty they are parented to).
    along: the way the front runs. size: how large a plate is (without it a fortieth of the thing). inside: objects of the new thing under its skin.
    back: the material on the back of the plates (without it the old thing's first). arc: how far the plates rise, as a share of the thing's size. fly: pictures a plate is in the air."""
    s = bpy.context.scene; s.frame_set(begin); bpy.context.view_layer.update(); r = np.random.default_rng(seed); W = root.matrix_world.copy() if root else Matrix(); inv = W.inverted(); ax = np.array(along, float); ax /= np.linalg.norm(ax)
    pts = lambda L: np.array([inv @ o.matrix_world @ Vector(c) for o in L for c in o.bound_box]); A, B = pts(old), pts(new); la, ha, lb, hb = A.min(0), A.max(0), B.min(0), B.max(0); whole = float(np.linalg.norm(hb - lb)); size = size or whole / 40
    lo, hi = min((A @ ax).min(), (B @ ax).min()), max((A @ ax).max(), (B @ ax).max()); at = lambda x: begin + (x - lo) / (hi - lo) * (end - begin - fly); place = lambda f: lo + (hi - lo) * clamp((f - begin) / (end - begin - fly), -.05, 1.05); FR = np.arange(s.frame_start - 1, s.frame_end + 2)
    # ---- the old thing: cut at the front, its open end drawn in
    V0, F0, base = [], [], 0; mid = (la + ha) / 2
    for o in old:
        V, F, K, _ = _skin(o, max(size * 1.2, whole / 70), inv); V0.append(V); F0.append(F + base); base += len(V); m0 = o.material_slots[0].material if o.material_slots else None; far = V @ ax; out = np.repeat(V[None], len(FR), 0)
        for i, f in enumerate(FR):
            over = far - place(f); hit = over < 0
            if f >= begin and hit.any(): u = np.clip(1 + over[hit] / (size * 1.5), 0, 1) ** .6; q = V[hit] - ax * over[hit][:, None]; c = mid + ax * (place(f) - mid @ ax); out[i, hit] = c + (q - c) * u[:, None]
        g = mesh(o.name + '-going', [tuple(p) for p in V], [tuple(t) for t in F], None, 50); [g.data.materials.append(k.material) for k in o.material_slots]; g.data.polygons.foreach_set('material_index', K); g.parent = root; play(g, FR.tolist(), out); _seen(g, begin, int(math.ceil(end))); _seen(o, None, begin)
    was = BVHTree.FromPolygons([Vector(p) for p in np.concatenate(V0)], [tuple(t) for t in np.concatenate(F0)]); back = back or m0; shine = glow(f'{s.name}-edge', glow_, 3)          # more than 6 burns to white
    # ---- the new thing, in plates: cut on a slant, so that they are diamonds and slivers and not bathroom tiles
    count = 0; slant = np.array(Matrix.Rotation(math.radians(45), 3, Vector(np.cross(ax, (.3, .5, .8)))) @ Matrix.Rotation(math.radians(45), 3, Vector(ax)))
    for o in new:
        V, F, K, n = _skin(o, size * .55, inv); mids = V[F].mean(1); cell = np.floor(mids @ slant / size + r.random(3)).astype(int); side = np.argmax(np.abs(n), 1) * 2 + (n[np.arange(len(n)), np.argmax(np.abs(n), 1)] > 0); keys = {}
        for i, k in enumerate(zip(*cell.T, side, K)): keys.setdefault(tuple(int(q) for q in k), []).append(i)
        lay = {}; last = begin
        def add(key, P, faces): L = lay.setdefault(key, [[], [], 0]); L[0].append(P); L[1] += [tuple(int(i) + L[2] for i in f) for f in faces]; L[2] += P.shape[1]
        for (*_, k), T in keys.items():
            tri = F[T]; ids, loc = np.unique(tri, return_inverse=True); loc = loc.reshape(-1, 3); P = V[ids]; C = P.mean(0); nn = n[T].mean(0); nn = nn if np.linalg.norm(nn) > 1e-3 else n[T[0]]; nn = nn / np.linalg.norm(nn) if np.linalg.norm(nn) > 1e-6 else np.array((0, 0, 1.0)); start_ = la + (C - lb) / np.maximum(hb - lb, 1e-6) * (ha - la)
            hit, hn, *_ = was.find_nearest(Vector(start_)); S = np.array(hit); dn = np.array(hn); dn = -dn if dn @ (S - mid) < 0 else dn; t0 = at(max(S @ ax, lo)) + 2.5 * r.random(); du = fly * (.75 + .25 * r.random()); u = np.clip((FR - t0) / du, 0, 1); e = 1 - (1 - u) ** 3; last = max(last, t0 + du)
            path = S + (C - S) * e[:, None] + dn * (whole * arc * np.sin(np.pi * u) ** 1.3 * (.6 + .8 * r.random()))[:, None]; a = np.cross(nn, ax if abs(nn @ ax) < .9 else np.eye(3)[np.argmin(np.abs(nn))]); a /= np.linalg.norm(a); w = r.uniform(-.5, .5); a = a * math.cos(w) + np.cross(nn, a) * math.sin(w)
            q = np.clip((u - .12) / .88, 0, 1); an = np.pi * (1 - q * q * (3 - 2 * q)); big = np.where(FR < t0, 0, .4 + .6 * np.clip(u * 1.6, 0, 1)); co, si = np.cos(an)[:, None, None], np.sin(an)[:, None, None]; L = P - C
            turned = lambda L: L[None] * co + np.cross(a, L)[None] * si + (a * (L @ a)[:, None])[None] * (1 - co)
            G = path[:, None] + turned(L) * big[:, None, None]; up = turned(nn[None])[:, 0]; add(('face', k), G, loc); add(('back', 0), G - up[:, None] * (size * .04 * np.minimum(1, big))[:, None, None], loc[:, ::-1])
            ed = {}
            for x, y, z in loc: [ed.__setitem__(frozenset(p), ed.get(frozenset(p), []) + [p]) for p in ((int(x), int(y)), (int(y), int(z)), (int(z), int(x)))]
            rim = [v[0] for v in ed.values() if len(v) == 1]; hot = np.clip((FR - t0 + .5) / 2, 0, 1) * (1 - np.clip((FR - t0 - du) / 6, 0, 1)); inner = path[:, None] + turned(L * .94) * big[:, None, None]; inner = G + (inner - G) * hot[:, None, None]; off = up[:, None] * (size * .02 * big)[:, None, None]; j = len(ids)
            for sg in (1, -3): add(('edge', 0), np.concatenate([G + off * sg, inner + off * sg], 1), [(x, y, y + j, x + j) for x, y in rim])
            count += 1
        landed = int(math.ceil(last)) + 1
        for (what, k), (P, faces, _) in lay.items():
            Q = np.concatenate(P, 1); own = o.material_slots[k].material if what == 'face' and k < len(o.material_slots) else shine if what == 'edge' else back
            g = mesh(f'{o.name}-{what}{k}', [tuple(p) for p in Q[-1]], faces, own, 40); g.parent = root; play(g, FR.tolist(), Q); _seen(g, None, landed + (6 if what == 'edge' else 0))
        _seen(o, landed)
    for o in inside:
        x = float((np.array(inv @ o.matrix_world.translation)) @ ax); t0 = at(clamp(x, lo, hi)) + 2 + 4 * r.random(); full = o.scale.copy(); bake(o, 'scale', lambda f, t0=t0, full=full: full * max(.0001, ease(span(f, t0, t0 + 6))))
    print(f'CHANGE {count} plates, over at {end}', flush=True); c = (la + ha + lb + hb) / 4; return lambda f: W @ Vector(c + ax * (place(f) - c @ ax))
