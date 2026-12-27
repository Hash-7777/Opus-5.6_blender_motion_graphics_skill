# Copyright (c) 2026 Seif Hashish. MIT License.
"""Hands a finished scene to the browser: every part once, and where it, the lens and the lamps are on every picture. bl_kit.go() calls it when HANDOVER=folder is
set, so a scene needs no change. Nothing is drawn here except the sky, once, very small.

What goes over: shapes with hard and soft edges, the painted color of every point (patterns, spots, dirt, light through thin skins), metal, roughness and own light of each
material, pictures on screens, parts that change their shape (cloth, caches, meshes rewritten in 'before'), thrown water, sun, lamps, sky, exposure, lens. What does not:
fire, smoke, relief, patterns finer than the net of the mesh (they become their average), depth of field. PAINT=0 leaves the painting out."""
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
    if any(q.type in ('BSDF_TRANSPARENT', 'BSDF_GLASS', 'BSDF_REFRACTION') and q.outputs[0].links for q in m.node_tree.nodes) and any(q.type == 'BSDF_GLOSSY' or q.type == 'BSDF_GLASS' for q in m.node_tree.nodes): return dict(c=[.05, .06, .065], metal=0, rough=.04, own=[0, 0, 0], clear=.5, coat=1)          # a pane with dust on it is still a pane
    pic = next((L.from_node.image for L in I['Emission Color'].links if L.from_node.type == 'TEX_IMAGE'), None); k = (1 if pic else .4) if I['Emission Strength'].links else I['Emission Strength'].default_value; num = lambda n, other: other if I[n].links else I[n].default_value
    return dict(c=color(I['Base Color']), metal=num('Metallic', .8), rough=num('Roughness', .5), own=[0, 0, 0] if I['Emission Color'].links and not pic else [q * k for q in I['Emission Color'].default_value[:3]] if not pic else [k] * 3, clear=num('Transmission Weight', 0), coat=num('Coat Weight', .5), pic=pic)

def _solid(me, uv):
    """Points, normals and triangles, a hard edge kept hard: a corner that looks another way becomes a point of its own. Also which corner of the mesh each point came from."""
    me.calc_loop_triangles(); k = len(me.loop_triangles); tv, tl, tm = np.empty(k * 3, np.int32), np.empty(k * 3, np.int32), np.empty(k, np.int32); me.loop_triangles.foreach_get('vertices', tv); me.loop_triangles.foreach_get('loops', tl); me.loop_triangles.foreach_get('material_index', tm)
    cn = np.empty(len(me.loops) * 3, np.float32); me.corner_normals.foreach_get('vector', cn); nr = cn.reshape(-1, 3)[tl]; o = np.argsort(tm, kind='stable'); tv, tl, nr, tm = tv.reshape(-1, 3)[o].ravel(), tl.reshape(-1, 3)[o].ravel(), nr.reshape(-1, 3, 3)[o].reshape(-1, 3), tm[o]; q = np.round(nr * 12).astype(np.int64) + 12; key = tv.astype(np.int64) * 15625 + q[:, 0] * 625 + q[:, 1] * 25 + q[:, 2]; U = None
    if uv and me.uv_layers.active: U = np.empty(len(me.loops) * 2, np.float32); me.uv_layers.active.data.foreach_get('uv', U); U = U.reshape(-1, 2)[tl]; key = np.arange(len(tl))
    _, ix, inv = np.unique(key, return_index=True, return_inverse=True); return tv[ix], nr[ix], inv.astype(np.uint32).ravel(), [(int(np.searchsorted(tm, i)) * 3, int((tm == i).sum()) * 3, int(i)) for i in np.unique(tm)], None if U is None else U[ix]
def _points(me): v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', v); return v.reshape(-1, 3)

def _patterned(m):
    """Is its color more than one flat value? Glass keeps the plain way."""
    if not m or not m.use_nodes: return False
    n = m.node_tree.nodes; p = next((q for q in n if q.type == 'BSDF_PRINCIPLED'), None); return bool(p and _plain(m)['clear'] <= .3 and (p.inputs['Base Color'].links or any(q.type == 'BSDF_TRANSLUCENT' for q in n)))
def _bare(m):
    """A copy that shows only its own color, without any light: every surface in it becomes a lamp of that color, and mixtures stay mixtures."""
    m = m.copy(); t = m.node_tree; n, l = t.nodes, t.links
    def follow(a, b):          # whatever listened to a listens to b
        for q in [k.to_socket for k in l if k.from_socket == a]: l.new(b, q)
    for q in [q for q in n if q.type == 'MIX_SHADER']:          # haze laid over a surface is not its color
        s = [q.inputs[1].links, q.inputs[2].links]
        if all(s) and s[1][0].from_node.type == 'EMISSION' and s[0][0].from_node.type != 'EMISSION': follow(q.outputs[0], s[0][0].from_socket)
    for q in [q for q in n if q.type.startswith('BSDF') or q.type == 'SUBSURFACE_SCATTERING']:
        c = q.inputs.get('Base Color') or q.inputs.get('Color')
        if not c or not q.outputs: continue
        e = n.new('ShaderNodeEmission'); e.inputs[0].default_value = c.default_value
        if c.links: l.new(c.links[0].from_socket, e.inputs[0])
        if q.type == 'BSDF_TRANSLUCENT': e.inputs[1].default_value = .6
        follow(q.outputs[0], e.outputs[0])
    for q in [q for q in n if q.type == 'TEX_COORD']:          # all parts are joined into one for this, so each point carries its old place along
        for k in ('Object', 'Generated'):
            if q.outputs[k].links: a = n.new('ShaderNodeAttribute'); a.attribute_name = 'its' + k; follow(q.outputs[k], a.outputs['Vector'])
    for q in [q for q in n if q.type == 'OUTPUT_MATERIAL']:
        for k in ('Volume', 'Displacement'): [l.remove(x) for x in list(q.inputs[k].links)]
    return m
def _changes(m): a = m and m.use_nodes and m.node_tree.animation_data; return bool(a and (a.action or a.drivers))
def _paint(W, moments, reach):
    """The color of every point, read from the materials themselves. W: [(object, name of what is wanted)]. Gives {name: [colors at each moment]}."""
    import bmesh; from mathutils import Matrix; z = bpy.data.scenes.new('paint'); z.render.engine = 'CYCLES'; z.cycles.device = 'CPU'; z.cycles.samples = 1; z.cycles.use_denoising = False; bare, T, few = {}, [], set(); dg = bpy.context.evaluated_depsgraph_get()
    for i, (o, _) in enumerate(W):
        e = o.evaluated_get(dg); me = bpy.data.meshes.new_from_object(e, preserve_all_data_layers=True, depsgraph=dg); n0 = len(me.vertices); own = np.arange(n0, dtype=np.int32); a = me.attributes.new('itsnumber', 'INT', 'POINT'); a.data.foreach_set('value', own)
        if n0 < 400:          # too few points to know a pattern by: more of them, for the average
            few.add(i); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=min(12, max(2, int(round((400 / max(n0, 1)) ** .5)))), use_grid_fill=True); bm.to_mesh(me); bm.free()
        P = _points(me); lo, hi = P.min(0), P.max(0); a = me.attributes.new('itspart', 'INT', 'POINT'); a.data.foreach_set('value', np.full(len(P), i, np.int32))
        for k, v in (('itsObject', P), ('itsGenerated', (P - lo) / np.maximum(hi - lo, 1e-9))): a = me.attributes.new(k, 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', v.astype(np.float32).ravel())
        ms = [q.material for q in o.material_slots] or [None]; me.materials.clear()
        for m in ms:
            if m and m.name not in bare: bare[m.name] = _bare(m) if m.use_nodes else m
            me.materials.append(bare[m.name] if m else None)
        w = o.matrix_world.copy(); w = w if abs(w.determinant()) > 1e-9 else Matrix.Translation(w.translation); q = bpy.data.objects.new('paint', me); q.matrix_world = w; z.collection.objects.link(q); T.append(q)
    z.view_layers[0].update()
    with bpy.context.temp_override(scene=z, view_layer=z.view_layers[0], active_object=T[0], object=T[0], selected_objects=T, selected_editable_objects=T):
        for q in T: q.select_set(True, view_layer=z.view_layers[0])
        z.view_layers[0].objects.active = T[0]
        if len(T) > 1: bpy.ops.object.join()
    o = T[0]; me = o.data; k = len(me.vertices); part, num = np.empty(k, np.int32), np.empty(k, np.int32); me.attributes['itspart'].data.foreach_get('value', part); me.attributes['itsnumber'].data.foreach_get('value', num); E = np.empty(len(me.edges) * 2, np.int32); me.edges.foreach_get('vertices', E); E = E.reshape(-1, 2)
    N_ = len(W); each = lambda v, w=None: np.bincount(v, w, N_); cnt = np.maximum(each(part), 1); pe = part[E[:, 0]]; P = _points(me); long_ = each(pe, (np.linalg.norm(P[E[:, 0]] - P[E[:, 1]], axis=1) > reach * .3).astype(float)) / np.maximum(each(pe), 1) > .08; o_ = np.lexsort((num, part)); at = np.searchsorted(part[o_], np.arange(N_ + 1)); out = {n: [] for _, n in W}
    c = me.color_attributes.new('itscolor', 'FLOAT_COLOR', 'POINT'); me.color_attributes.active_color = c
    for f in moments:
        z.frame_set(f)
        with bpy.context.temp_override(scene=z, view_layer=z.view_layers[0], active_object=o, object=o, selected_objects=[o], selected_editable_objects=[o]): bpy.ops.object.bake(type='EMIT', target='VERTEX_COLORS')
        C = np.empty(k * 4, np.float32); me.color_attributes['itscolor'].data.foreach_get('color', C); C = np.clip(C.reshape(-1, 4)[:, :3], 0, 1); mean = np.stack([each(part, C[:, i]) / cnt for i in range(3)], 1); var = each(part, ((C - mean[part]) ** 2).sum(1)) / cnt; d = ((C[E[:, 0]] - C[E[:, 1]]) ** 2).sum(1); rough = each(pe, d) / np.maximum(each(pe), 1)
        like = np.clip((1 - rough / np.maximum(2 * var, 1e-9)) * 1.5, 0, 1); like[list(few)] = 0; like[long_] = 0; C = (mean[part] + (C - mean[part]) * like[part][:, None])[o_]          # neighbors that have nothing in common, or stand far apart: the pattern is finer than the net, and only its average is true
        for i, (_, n) in enumerate(W): out[n].append(mean[i] if i in few else C[at[i]:at[i + 1]])
    bpy.data.meshes.remove(me); bpy.data.scenes.remove(z); return out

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
    seen, want, open_ = {}, [], {}
    for f in loose:          # which shapes change: three looks at everything that could
        before and before(f); s.frame_set(f)
        for o in s.objects:
            if o.type in ('MESH', 'CURVE', 'FONT') and o.name not in wet and (before or o.modifiers or o.type != 'MESH' or o.data.shape_keys): e, me = shape(o); seen.setdefault(o.name, []).append(_points(me)); a = np.zeros(len(me.polygons), np.float32); me.polygons.foreach_get('area', a); a = float(a.sum()); open_[o.name] = max(open_.get(o.name, (-1, f)), (a, f), key=lambda q: q[0]); e.to_mesh_clear()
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
            if os.environ.get('PAINT') != '0' and any(_patterned(m) for m in ms): want.append((o, g, tv.astype(np.int32)))
            J['geo'].append(g); e.to_mesh_clear()
            if o.name in lives: g['live'] = []; L.append((o, g, tv.astype(np.int32)))
        J['obs'].append(dict(n=o.name, g=shapes[key], quiet=int(bool(o.get('quiet'))), net=float(o.get('net', 0)), keep=int(bool(o.get('keep')))))
    if want:
        t1 = time.time()
        try:
            reach = s.camera.data.dof.focus_distance if s.camera and s.camera.data.dof.use_dof else 3.0; live = [any(_changes(q.material) for q in o.material_slots) for o, *_ in want]; when_ = [open_[o.name][1] if o.name in lives else F[0] for o, *_ in want]; keys = sorted({F[round(k * (len(F) - 1) / 6)] for k in range(7)}); got = {}
            for f in sorted(set(when_)):          # a shape that grows out of nothing is painted while it is open
                before and before(f); s.frame_set(f)
                for turning, when in ((False, [f]), (True, keys)):
                    W = [(o, i) for i, (o, *_) in enumerate(want) if live[i] == turning and when_[i] == f]
                    if W: got.update(_paint(W, when, reach))
            for i, (o, g, tv) in enumerate(want):
                K = got[i]; K = K[:1] if all(np.abs(q - K[0]).max() < .02 for q in K) else K; full = lambda c: put(np.concatenate([(np.broadcast_to(c, (len(tv), 3)) if c.ndim == 1 else c[tv]) * 65535, np.full((len(tv), 1), 65535)], 1).round().astype(np.uint16)); g['paint'] = full(K[0])
                if len(K) > 1: g['paints'] = [g['paint']] + [full(c) for c in K[1:]]; g['when'] = [f - F[0] for f in keys]
            print(f'PAINTED {len(want)} shapes, {time.time() - t1:.0f} s', flush=True)
        except Exception as e: print(f'NOT PAINTED, plain colors instead: {e}', flush=True)
        before and before(F[0]); s.frame_set(F[0])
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
