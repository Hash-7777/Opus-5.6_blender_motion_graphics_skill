# Copyright (c) 2026 Seif Hashish. MIT License.
"""Water in the air: up to a quarter of a million drops, each on its own true way, worked out while the picture is drawn.

  spray(D, clock, m)                       D: rows of place (3), speed (3), moment it leaves, radius. clock(frame): seconds
  threads(places, speeds, moments, size)   such rows, a few drops to a thread: water leaves in threads and threads break into beads
  crown(at, seconds, speed, up, size, n)   the ring thrown up where something hits or leaves the water
  wet(name)                                far drops as white foam, near ones clear
  beads(D, clock, clear())                 the same rows as real closed shapes of clear water, pulled long by their flight: for everything near the lens
  away(D, clock, eye, drag)                leaves out what would fly right in front of the lens and be only a gray cloud there

Far from the lens round points read as spray. CLOSE to the lens they read as cotton balls: use beads() there, few and small, and look at one full picture of
that moment before anything long. Light has to get through several drops, two skins each: BOUNCES=10 THROUGH=8 for that shot ("rays": "water").
Draw it with ENGINE=cycles: the quick engine makes hard little diamonds of the drops, a fault the finished film does not have.
Keep the first ring low and torn: a high smooth one is whipped cream. Threads live a tenth of a second; longer ones look like grass."""
from bl_kit import *
from surfaces import N
import numpy as np
SPRAYS = []          # the browser draft asks for them


def _tree(o, name):
    t = bpy.data.node_groups.new(name, 'GeometryNodeTree'); t.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry'); t.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    i, u = t.nodes.new('NodeGroupInput'), t.nodes.new('NodeGroupOutput'); o.modifiers.new(name, 'NODES').node_group = t; return t, i.outputs[0], u.inputs[0]
def _named(t, nm, kind='FLOAT_VECTOR'):
    n = t.nodes.new('GeometryNodeInputNamedAttribute'); n.data_type = kind; n.inputs[0].default_value = nm; return next(q for q in n.outputs if q.enabled and q.name == 'Attribute')


def wet(name='drops', small=.0008, large=.0030):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; n, l = t.nodes, t.links; n.clear(); out = n.new('ShaderNodeOutputMaterial'); g = n.new('ShaderNodeBsdfGlass'); g.inputs['IOR'].default_value = 1.33; g.inputs['Roughness'].default_value = 0; g.inputs[0].default_value = (.97, .99, 1, 1)
    w = n.new('ShaderNodeBsdfTranslucent'); w.inputs[0].default_value = (.84, .90, .94, 1); d = n.new('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value = (.84, .90, .94, 1); q, x = n.new('ShaderNodeMixShader'), n.new('ShaderNodeMixShader'); q.inputs[0].default_value = .45
    l.new(w.outputs[0], q.inputs[1]); l.new(d.outputs[0], q.inputs[2]); r = n.new('ShaderNodeAttribute'); r.attribute_name = 'radius'; l.new(N(t, r.outputs['Fac']).step(small, large, .50, .02).sock, x.inputs[0]); l.new(g.outputs[0], x.inputs[1]); l.new(q.outputs[0], x.inputs[2]); l.new(x.outputs[0], out.inputs[0]); return m


def spray(D, clock, m, name='spray', drag=.55, floor=0.0):
    """Small drops are stopped by the air, large ones fly on. A drop that comes down to 'floor' is gone. The same water can be shown at any speed: only clock changes."""
    D = np.asarray(D, float); o = mesh(name, [tuple(p) for p in D[:, :3]], [], m, None); A = o.data.attributes; SPRAYS.append((o, D, clock, drag, floor))
    for nm, k, v in (('v', 'FLOAT_VECTOR', D[:, 3:6]), ('b', 'FLOAT', D[:, 6]), ('r', 'FLOAT', D[:, 7])): a = A.new(nm, k, 'POINT'); a.data.foreach_set('vector' if k != 'FLOAT' else 'value', v.ravel())
    t, geo, end = _tree(o, name); c = t.nodes.new('ShaderNodeValue'); bake(c.outputs[0], 'default_value', clock); T = N(t, c.outputs[0]); age = (T - N(t, _named(t, 'b', 'FLOAT'))).max(0); r = N(t, _named(t, 'r', 'FLOAT')); k = (r * 1000).max(.4) ** -.8 * drag * 3 + .10
    e = 1 - (age * k * -1).exp(); sv = t.nodes.new('ShaderNodeSeparateXYZ'); t.links.new(_named(t, 'v'), sv.inputs[0]); sp = t.nodes.new('ShaderNodeSeparateXYZ'); t.links.new(t.nodes.new('GeometryNodeInputPosition').outputs[0], sp.inputs[0]); q = t.nodes.new('ShaderNodeCombineXYZ')
    P = [N(t, sp.outputs[i]) + N(t, sv.outputs[i]) * e / k for i in range(3)]; z = P[2] - (age - e / k) * 9.81 / k
    for i, v_ in enumerate((P[0], P[1], z)): t.links.new(v_.sock, q.inputs[i])
    live = age.step(.0, .004) * z.step(floor - .02, floor); g = t.nodes.new('GeometryNodeMeshToPoints'); t.links.new(geo, g.inputs[0]); t.links.new(q.outputs[0], g.inputs['Position']); t.links.new((r * live).sock, g.inputs['Radius'])
    sm = t.nodes.new('GeometryNodeSetMaterial'); sm.inputs['Material'].default_value = m; t.links.new(g.outputs[0], sm.inputs[0]); t.links.new(sm.outputs[0], end); return o


def threads(places, speeds, moments, size, beads=9, spread=.12, stretch=.18, seed=3):
    r = np.random.default_rng(seed); p, v, b = (np.asarray(q, float) for q in (places, speeds, moments)); m = len(p); size = np.broadcast_to(np.asarray(size, float), (m,)); u = np.linspace(-.5, .5, beads)[None, :, None]
    d = r.normal(size=(m, 1, 3)); d /= np.linalg.norm(d, axis=2, keepdims=True); d = d * .5 + v[:, None, :] / (np.linalg.norm(v, axis=1)[:, None, None] + 1e-6)
    P = p[:, None, :] + d * u * stretch + r.normal(size=(m, beads, 3)) * .006; V = v[:, None, :] * (1 + u * .16) + r.normal(size=(m, beads, 3)) * spread; R = size[:, None] * np.exp(r.normal(size=(m, beads)) * .38)
    return np.concatenate([P.reshape(-1, 3), V.reshape(-1, 3), np.repeat(b, beads)[:, None], R.reshape(-1, 1)], 1)

def crown(at, seconds=(0, .5), speed=(.4, 3.0), up=(1.0, 5.0), size=.0016, n=6000, wide=.4, way=(0, 0, 0), seed=3):
    """n threads thrown out round 'at' between two moments. way: what the splash keeps of the thing's own speed. Mix two or three calls: a few large drops, many fine ones."""
    r = np.random.default_rng(seed); a = r.uniform(0, 2 * np.pi, n); lob = 1 + .45 * np.sin(a * 5 + 1) * np.sin(a * 3 + 2); d = np.stack([np.cos(a), np.sin(a), 0 * a], 1); b = r.uniform(*seconds, n)
    p = np.asarray(at, float) + d * (wide * r.uniform(.3, 1, n))[:, None]; v = d * (r.uniform(*speed, n) * lob)[:, None] + np.asarray(way, float) * r.uniform(0, 1, n)[:, None]; v[:, 2] += r.uniform(*up, n) * lob
    return threads(p, v, b, size * np.exp(r.normal(size=n) * .35), seed=seed + 1)


def clear(name='clearwater', color='#f9fdff'):
    m = bpy.data.materials.new(name); m.use_nodes = True; I = m.node_tree.nodes['Principled BSDF'].inputs; I['Base Color'].default_value = (*lin(color), 1); I['Roughness'].default_value = 0; I['IOR'].default_value = 1.33; I['Transmission Weight'].default_value = 1; return m

def away(D, clock, eye, drag=.55, near=.17, bunch=1):
    """eye: the place of the lens, or a function of the frame. bunch: so many rows belong together (the beads of a thread) and stay or go as one."""
    s = bpy.context.scene; D = np.asarray(D, float); least = np.full(len(D), 9.0); k = np.maximum(D[:, 7] * 1000, .4) ** -.8 * drag * 3 + .10
    for f in np.arange(s.frame_start, s.frame_end + 1, .5):
        t = clock(f); age = np.maximum(t - D[:, 6], 0); e = 1 - np.exp(-age * k); p = D[:, :3] + D[:, 3:6] * (e / k)[:, None]; p[:, 2] -= (age - e / k) * 9.81 / k; q = np.linalg.norm(p - np.array(eye(f) if callable(eye) else eye), axis=1); least = np.where(t > D[:, 6], np.minimum(least, q), least)
    ok = least > near + D[:, 7] * 6; return D[np.repeat(ok.reshape(-1, bunch).all(1), bunch)]

def beads(D, clock, m, name='beads', drag=.55, seed=5):
    """Six kinds of drop, never two alike in size, stretch or turn; each lies along the way it flies."""
    import bmesh; r = np.random.default_rng(seed); kinds = bpy.data.collections.new(name + 'kinds')
    for i, tail in enumerate((0, .25, .55, .1, .8, .35)):
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1); a, b, bend = r.normal(size=3), r.normal(size=3) * 1.4, r.uniform(-.25, .25, 2)
        for v in bm.verts: p = np.array(v.co); u = p[2]; g = 1 + .13 * math.sin(p @ a * 2 + i) + .10 * math.sin(p @ b * 2); w = max(.10, 1 - tail * .36 * (u + 1) ** 1.3); v.co = (p[0] * g * w + bend[0] * u * u, p[1] * g * w + bend[1] * u * u, u * (1 + tail * .55) * (1 + .1 * g))
        me = bpy.data.meshes.new(f'{name}{i}'); bm.to_mesh(me); bm.free(); me.materials.append(m); [setattr(q, 'use_smooth', True) for q in me.polygons]; kinds.objects.link(bpy.data.objects.new(f'{name}{i}', me))
    o = spray(D, clock, m, name, drag=drag); t = o.modifiers[0].node_group; n, l = t.nodes, t.links; node = lambda k: next(q for q in n if q.bl_idname == k); pts, skin = node('GeometryNodeMeshToPoints'), node('GeometryNodeSetMaterial'); age = (N(t, node('ShaderNodeValue').outputs[0]) - N(t, _named(t, 'b', 'FLOAT'))).max(0)
    ci = n.new('GeometryNodeCollectionInfo'); ci.inputs['Collection'].default_value = kinds; ci.inputs['Separate Children'].default_value = ci.inputs['Reset Children'].default_value = True
    v = n.new('ShaderNodeSeparateXYZ'); l.new(_named(t, 'v'), v.inputs[0]); way = n.new('ShaderNodeCombineXYZ'); l.new(v.outputs[0], way.inputs[0]); l.new(v.outputs[1], way.inputs[1]); l.new((N(t, v.outputs[2]) - age * 9.81).sock, way.inputs[2]); al = n.new('FunctionNodeAlignRotationToVector'); al.axis = 'Z'; l.new(way.outputs[0], al.inputs['Vector'])
    def dice(a, b, seed_, kind='FLOAT'):
        q = n.new('FunctionNodeRandomValue'); q.data_type = kind; E = {x.name: x for x in q.inputs if x.enabled}; E['Min'].default_value, E['Max'].default_value, E['Seed'].default_value = a, b, seed_; return next(x for x in q.outputs if x.enabled)
    R = N(t, n.new('GeometryNodeInputRadius').outputs[0]).max(1e-6); sc = n.new('ShaderNodeCombineXYZ'); l.new(R.sock, sc.inputs[0]); l.new((R * N(t, dice(.7, 1.1, 4))).sock, sc.inputs[1]); l.new((R * N(t, dice(.75, 1.9, 3))).sock, sc.inputs[2]); ip = n.new('GeometryNodeInstanceOnPoints'); ip.inputs['Pick Instance'].default_value = True
    for a, b in ((pts.outputs[0], 'Points'), (ci.outputs[0], 'Instance'), (dice(0, 5, 6, 'INT'), 'Instance Index'), (al.outputs[0], 'Rotation'), (sc.outputs[0], 'Scale')): l.new(a, ip.inputs[b])
    [l.remove(x) for x in list(skin.inputs[0].links)]; l.new(ip.outputs[0], skin.inputs[0]); return o
