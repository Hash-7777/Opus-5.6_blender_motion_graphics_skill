# Copyright (c) 2026 Seif Hashish. MIT License.
"""Hands a finished scene to the browser: every part once, and where it, the lens and the lamps are on every picture. bl_kit.go() calls it when HANDOVER=folder is
set, so a scene needs no change. Nothing is drawn here except the sky, once, very small.

What goes over: shapes with hard and soft edges, the main color, metal, roughness and own light of each material, pictures on screens, parts that change their shape
(cloth, caches, meshes rewritten in 'before'), thrown water, sun, lamps, sky, exposure, lens. What does not: fire, smoke, patterns inside a material, depth of field."""
import bpy, json, math, os, shutil, sys, time
import numpy as np

def _plain(m):
    """The first color of a material, how metallic and rough it is, its own light, how much passes through, and the picture it shows."""
    if not m or not m.use_nodes: return dict(c=[.6, .6, .6], metal=0, rough=.6, own=[0, 0, 0], clear=0)
    p = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None); e = next((n for n in m.node_tree.nodes if n.type == 'EMISSION'), None)
    if not p:
        if e and not any(n.type.startswith('BSDF') for n in m.node_tree.nodes): k = e.inputs['Strength']; k = 1 if k.links else k.default_value; return dict(c=[0, 0, 0], metal=0, rough=.5, own=[q * k for q in e.inputs['Color'].default_value[:3]], clear=0)
        return dict(c=[.75, .80, .85], metal=0, rough=.25, own=[0, 0, 0], clear=.5 if any('GLASS' in n.type for n in m.node_tree.nodes) else 0)
    I = p.inputs
    def color(s, k=0):
        while s.links and k < 60:
            n = s.links[0].from_node; k += 1; t = [i for i in n.inputs if i.type == 'RGBA' and i.enabled]
            if n.type == 'VALTORGB': return list(n.color_ramp.elements[0].color[:3])
            if n.type == 'TEX_IMAGE': return [.6, .6, .6]
            if not t: return [.6, .6, .6]
            s = t[0]
        return list(s.default_value[:3])
    pic = next((L.from_node.image for L in I['Emission Color'].links if L.from_node.type == 'TEX_IMAGE'), None); k = (1 if pic else .4) if I['Emission Strength'].links else I['Emission Strength'].default_value; num = lambda n, other: other if I[n].links else I[n].default_value
    return dict(c=color(I['Base Color']), metal=num('Metallic', .8), rough=num('Roughness', .5), own=[0, 0, 0] if I['Emission Color'].links and not pic else [q * k for q in I['Emission Color'].default_value[:3]] if not pic else [k] * 3, clear=num('Transmission Weight', 0), coat=num('Coat Weight', .5), pic=pic)

def _solid(me, uv):
    """Points, normals and triangles, a hard edge kept hard: a corner that looks another way becomes a point of its own. Also which corner of the mesh each point came from."""
    me.calc_loop_triangles(); k = len(me.loop_triangles); tv, tl, tm = np.empty(k * 3, np.int32), np.empty(k * 3, np.int32), np.empty(k, np.int32); me.loop_triangles.foreach_get('vertices', tv); me.loop_triangles.foreach_get('loops', tl); me.loop_triangles.foreach_get('material_index', tm)
    cn = np.empty(len(me.loops) * 3, np.float32); me.corner_normals.foreach_get('vector', cn); nr = cn.reshape(-1, 3)[tl]; o = np.argsort(tm, kind='stable'); tv, tl, nr, tm = tv.reshape(-1, 3)[o].ravel(), tl.reshape(-1, 3)[o].ravel(), nr.reshape(-1, 3, 3)[o].reshape(-1, 3), tm[o]; q = np.round(nr * 12).astype(np.int64) + 12; key = tv.astype(np.int64) * 15625 + q[:, 0] * 625 + q[:, 1] * 25 + q[:, 2]; U = None
    if uv and me.uv_layers.active: U = np.empty(len(me.loops) * 2, np.float32); me.uv_layers.active.data.foreach_get('uv', U); U = U.reshape(-1, 2)[tl]; key = np.arange(len(tl))
    _, ix, inv = np.unique(key, return_index=True, return_inverse=True); return tv[ix], nr[ix], inv.astype(np.uint32).ravel(), [(int(np.searchsorted(tm, i)) * 3, int((tm == i).sum()) * 3, int(i)) for i in np.unique(tm)], None if U is None else U[ix]
def _points(me): v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', v); return v.reshape(-1, 3)

def _sky(out):
    """The world as a small picture of all directions, whatever it is made of. Its strength may change; what it looks like may not."""
    s = bpy.context.scene
    if not s.world: return None
    z = bpy.data.scenes.new('sky'); z.world = s.world; r = z.render; r.engine = 'CYCLES'; z.cycles.device = 'CPU'; z.cycles.samples = 4; z.cycles.use_denoising = False; r.resolution_x, r.resolution_y = 256, 128; r.resolution_percentage = 100; z.view_settings.view_transform = 'Raw'
    d = bpy.data.cameras.new('sky'); d.type = 'PANO'
    for o_ in (d, getattr(d, 'cycles', None)):
        if o_ is not None and hasattr(o_, 'panorama_type'): o_.panorama_type = 'EQUIRECTANGULAR'
    c = bpy.data.objects.new('sky', d); c.rotation_euler = (math.pi / 2, 0, -math.pi / 2); z.collection.objects.link(c); z.camera = c; r.image_settings.file_format = 'OPEN_EXR'; r.image_settings.color_depth = '32'; p = os.path.join(out, 'sky.exr'); r.filepath = p; bpy.ops.render.render(write_still=True, scene=z.name)
    im = bpy.data.images.load(p); im.colorspace_settings.name = 'Non-Color'; a = np.empty(256 * 128 * 4, np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im); bpy.data.scenes.remove(z); os.remove(p); return a

def hand(name, frames, before=None):
    out = os.environ['HANDOVER']; os.makedirs(out, exist_ok=True); s = bpy.context.scene; t0 = time.time(); blob, at = open(os.path.join(out, 'scene.bin'), 'wb'), 0; F = list(range(min(frames), min(max(frames) + 1, s.frame_end + 1) + 1)); water = getattr(sys.modules.get('water'), 'SPRAYS', []); wet = {q[0].name for q in water}
    def put(v):
        nonlocal at; d = np.ascontiguousarray(v).tobytes(); blob.write(d); r = [at, len(d) // 4]; at += len(d); return r
    J = dict(name=name, first=F[0], count=len(F), draw=list(frames), mats=[], geo=[], obs=[], spray=[], lights=[], cam=[], exp=[]); known, pics = {}, {}
    def know(m):
        n = m.name if m else ''
        if n not in known:
            q = _plain(m); im = q.pop('pic', None)
            if im:
                p = bpy.path.abspath(im.filepath); q['pic'] = pics.get(p) or f'pic{len(pics)}{os.path.splitext(p)[1].lower()}'
                if p not in pics and os.path.exists(p): shutil.copy(p, os.path.join(out, q['pic']))
                pics[p] = q['pic']
            known[n] = len(J['mats']); J['mats'].append(dict(n=n, **q))
        return known[n]
    empty = lambda m: bool(m and m.use_nodes and any(o.type == 'OUTPUT_MATERIAL' and o.inputs['Volume'].links and not o.inputs['Surface'].links for o in m.node_tree.nodes)); L = []; loose = (F[0], F[len(F) // 2], F[-1])
    def shape(o): e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); return e, e.to_mesh()
    seen = {}
    for f in loose:          # which shapes change: three looks at everything that could
        before and before(f); s.frame_set(f)
        for o in s.objects:
            if o.type in ('MESH', 'CURVE', 'FONT') and o.name not in wet and (before or o.modifiers or o.type != 'MESH' or o.data.shape_keys): e, me = shape(o); seen.setdefault(o.name, []).append(_points(me)); e.to_mesh_clear()
    lives = {n for n, v in seen.items() if any(len(q) != len(v[0]) for q in v) or any(np.abs(q - v[0]).max() > 1e-6 for q in v[1:] if len(q))}; torn = {n for n in lives if any(len(q) != len(seen[n][0]) for q in seen[n])}; lives -= torn; shapes = {}; before and before(F[0]); s.frame_set(F[0])
    for o in s.objects:
        moves = o.animation_data and any('hide_render' in c.data_path for a in [o.animation_data.action] if a for l in a.layers for st in l.strips for b in st.channelbags for c in b.fcurves)
        if o.type not in ('MESH', 'CURVE', 'FONT') or o.name in wet or (o.hide_render and not moves): continue
        ms = [q.material for q in o.material_slots] or [None]
        if all(empty(m) for m in ms): continue
        key = o.name if o.name in lives or o.modifiers or any(q.link == 'OBJECT' for q in o.material_slots) else (o.data.name, tuple(m.name if m else '' for m in ms))
        if key not in shapes:
            e, me = shape(o)
            if not len(me.polygons): e.to_mesh_clear(); continue
            shot = any(J['mats'][know(m)].get('pic') for m in ms); tv, nr, tri, parts, uv = _solid(me, shot); P = _points(me); shapes[key] = len(J['geo']); g = dict(v=put(P[tv]), nr=put(nr.astype(np.float32)), f=put(tri), parts=[(a, c, know(ms[min(i, len(ms) - 1)])) for a, c, i in parts], size=float(np.linalg.norm(P.max(0) - P.min(0))))
            if uv is not None: g['uv'] = put(uv)
            J['geo'].append(g); e.to_mesh_clear()
            if o.name in lives: g['live'] = []; L.append((o, g, tv.astype(np.int32)))
        J['obs'].append(dict(n=o.name, g=shapes[key], quiet=int(bool(o.get('quiet'))), net=float(o.get('net', 0)), keep=int(bool(o.get('keep')))))
    O = [s.objects[q['n']] for q in J['obs']]; M = np.empty((len(F), len(O), 16), np.float32); H = np.zeros((len(F), len(O)), bool); lamps = [o for o in s.objects if o.type == 'LIGHT' and not o.hide_render]; flat = lambda m: [c for col in m.transposed() for c in col]; bg = s.world and s.world.use_nodes and s.world.node_tree.nodes.get('Background'); base = None
    for i, f in enumerate(F):
        before and before(f); s.frame_set(f); cam = s.camera; J['cam'].append(flat(cam.matrix_world) + [cam.data.lens, cam.data.dof.focus_distance if cam.data.dof.use_dof else 3.0]); J['exp'].append(2 ** s.view_settings.exposure); k = bg.inputs[1].default_value if bg and not bg.inputs[1].links else 1; J.setdefault('sky', []).append(k)
        for j, o in enumerate(O): M[i, j] = flat(o.matrix_world); H[i, j] = o.hide_render
        J['lights'].append([[*flat(o.matrix_world), o.data.energy, *o.data.color] for o in lamps])
        if i == 0: every = max(1, math.ceil(sum(len(seen[o.name][0]) for o, *_ in L) * 12 * len(F) / 3e8)); J['every'] = every          # very many moving points: only some pictures go over, the page finds the ones between
        if i % every == 0 or i == len(F) - 1:
            for o, g, tv in L: e, me = shape(o); P = _points(me); g['live'].append(put(P)); e.to_mesh_clear()
    for o, g, tv in L: g['from'] = put(tv)
    for j, q in enumerate(J['obs']): still = bool(np.abs(M[:, j] - M[0, j]).max() < 1e-6); q.update(still=still, M=put(M[:1, j] if still else M[:, j]), hid=[int(x) for x in np.flatnonzero(H[:, j])])
    J['lamps'] = [dict(kind=o.data.type, size=float(getattr(o.data, 'size', 0) or getattr(o.data, 'shadow_soft_size', 0)), spread=float(getattr(o.data, 'spread', 3.14)), cone=float(getattr(o.data, 'spot_size', 0)), n=o.name) for o in lamps]
    for o, D, clock, drag, floor in water: J['spray'].append(dict(d=put(np.asarray(D, np.float32)), t=[float(clock(f)) for f in F], drag=drag, floor=floor))
    s.frame_set(F[0]); J['sky0'] = J['sky'][0] or 1; pan = _sky(out)
    if pan is not None: J['pan'] = put(pan)
    blob.close(); json.dump(J, open(os.path.join(out, 'scene.json'), 'w')); left = [o.name for o in s.objects if o.type == 'VOLUME'] + (['smoke'] if any(empty(m) for m in bpy.data.materials if m.users) else [])
    print(f"LOOK {os.environ.get('LOOK') or 'draft'}", flush=True); print(f"HANDED {name}: {len(O)} parts, {len(L)} that change their shape, {len(lamps)} lamps, {len(water)} sprays, {at / 1e6:.0f} MB, {time.time() - t0:.0f} s" + (f"; not shown: {', '.join(left)}" if left else '') + (f"; stands still in the draft: {', '.join(sorted(torn))}" if torn else ''), flush=True)
