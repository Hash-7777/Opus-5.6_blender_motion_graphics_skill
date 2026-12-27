# Copyright (c) 2026 Seif Hashish. MIT License.
"""A real fireball, solved once and played back at any speed from any side; the light it throws; smoke that something makes as it goes.

First solve it (minutes, once a film; stop nothing else beside it):
  Blender -b --factory-startup --python <skill>/blender/fire.py -- solve sim/blast 96 45        folder, cells along the box, pictures
Then in a scene:
  o = fire((0, 0, 0), lambda f: 4 + f * .5, 'sim/blast')        which moment of it is shown on picture f, so that time can run, crawl or stop
  light = firelight((0, 0, 3), lambda f: 30000 * ...)            its glow on everything round it, without paling the fire
  m = vapor(); puffs(lambda t: place, 0, 1.5, m)                 smoke or dust left behind along a way
  scraps((0, 0, 2), lambda f: seconds)                            what a blast throws: torn sheet that turns, falls, strikes the ground and lies, and sparks
Fire and smoke need ENGINE=cycles to look right. A fireball costs most of a night when its skin is ragged: here it stands in a plain box, and its folds are
worked out once a picture (quick.py does the same for smoke). A black hole in the middle means too much soot: soot=.6."""
import bpy, json, math, os, random, sys, time


def solve(folder, res=96, frames=45, box_=(20, 16, 16), seed=4, bursts=14):
    """Fuel let go in several places a moment apart, each thrown its own way. The box is in meters; the fire starts in the middle of its floor."""
    from mathutils import Vector
    out = os.path.abspath(folder); bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.frame_start, s.frame_end = 1, frames; s.render.fps = 30; k = box_[0] / 20
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, box_[2] / 2 - .5 * k)); d = bpy.context.object; d.scale = box_; bpy.ops.object.transform_apply(location=False, scale=True); m = d.modifiers.new('f', 'FLUID'); m.fluid_type = 'DOMAIN'; D = m.domain_settings
    D.domain_type = 'GAS'; D.resolution_max = res; D.cache_type = 'ALL'; D.cache_directory = out; D.cache_frame_start, D.cache_frame_end = 1, frames; D.cache_data_format = 'OPENVDB'; D.use_adaptive_domain = False; D.use_noise = False; D.alpha = .6; D.beta = 2.6; D.vorticity = .30; D.burning_rate = .42; D.flame_smoke = 2.2; D.flame_vorticity = 1.0; D.flame_ignition = 1.5; D.flame_max_temp = 3.8; D.cfl_condition = 4; D.timesteps_max = 2; D.timesteps_min = 1
    for side in ('front', 'back', 'left', 'right', 'top'): setattr(D, f'use_collision_border_{side}', False)
    D.use_collision_border_bottom = True; r = random.Random(seed)
    for i in range(bursts):
        an = i * 2.4; bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=r.uniform(.35, .95) * k, location=Vector((r.uniform(-2.6, 2.6), r.uniform(-1, 1), r.uniform(.9, 2.2))) * k); o = bpy.context.object; q = o.modifiers.new('f', 'FLUID'); q.fluid_type = 'FLOW'; F = q.flow_settings
        F.flow_type = 'BOTH'; F.flow_behavior = 'INFLOW'; F.fuel_amount = r.uniform(1.6, 2.6); F.density = .7; F.temperature = 2.2; F.use_initial_velocity = True; F.velocity_coord = (math.cos(an) * r.uniform(4, 11), math.sin(an) * r.uniform(3, 9), r.uniform(5, 15)); F.velocity_normal = 5; F.surface_distance = .6; F.subframes = 1; t0 = 1 + r.choice((0, 0, 0, 1, 2, 4))
        for f, on in sorted({1: t0 == 1, t0: True, t0 + r.choice((4, 5, 7)): False}.items()): F.use_inflow = on; F.keyframe_insert('use_inflow', frame=f)
    bpy.context.view_layer.objects.active = d; d.select_set(True); t = time.time(); bpy.ops.fluid.bake_all(); json.dump(dict(frames=frames, box=box_, k=k), open(os.path.join(out, 'fire.json'), 'w')); print(f'FIRE {res} cells, {frames} pictures in {time.time() - t:.0f} s: {out}', flush=True)

if __name__ == '__main__' and 'solve' in sys.argv: a = sys.argv[sys.argv.index('solve') + 1:]; solve(a[0], *(int(q) for q in a[1:3])); sys.exit(0)

from bl_kit import *
from surfaces import N


def _folds(o):
    """The lobes stand still inside the fire, so they are worked out once a picture and kept in its grid, not again at every step of every ray. A plain box round it: a ragged skin stops each ray many times."""
    g = bpy.data.node_groups.new('folds', 'GeometryNodeTree'); g.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry'); g.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry'); n, l = g.nodes, g.links; i, e = n.new('NodeGroupInput'), n.new('NodeGroupOutput'); ps = n.new('GeometryNodeInputPosition')
    def got(vol, nm): q = n.new('GeometryNodeGetNamedGrid'); q.inputs['Name'].default_value = nm; q.inputs['Remove'].default_value = False; l.new(vol, q.inputs['Volume']); return q.outputs['Grid']
    def read(nm): q = n.new('GeometryNodeSampleGrid'); l.new(got(i.outputs[0], nm), q.inputs['Grid']); l.new(ps.outputs[0], q.inputs['Position']); return q.outputs[0]
    den, flm = read('density'), read('flame'); bb = n.new('GeometryNodeBoundBox'); l.new(i.outputs[0], bb.inputs[0]); tiny = n.new('ShaderNodeMath'); tiny.operation = 'MAXIMUM'; l.new(den, tiny.inputs[0]); tiny.inputs[1].default_value = 2e-5; vc = n.new('GeometryNodeVolumeCube'); l.new(tiny.outputs[0], vc.inputs['Density']); l.new(bb.outputs['Min'], vc.inputs['Min']); l.new(bb.outputs['Max'], vc.inputs['Max'])
    for ax in 'XYZ': vc.inputs['Resolution ' + ax].default_value = 112
    bend = n.new('ShaderNodeTexNoise'); bend.inputs['Scale'].default_value = .55; bend.inputs['Detail'].default_value = 5; bend.inputs['Roughness'].default_value = .62; l.new(ps.outputs[0], bend.inputs['Vector']); ad = n.new('ShaderNodeVectorMath'); ad.operation = 'MULTIPLY_ADD'; l.new(bend.outputs['Color'], ad.inputs[0]); ad.inputs[1].default_value = (2.6,) * 3; l.new(ps.outputs[0], ad.inputs[2]); total = None
    for sc, w in ((.42, .50), (1.05, .32), (2.5, .18)):
        q = n.new('ShaderNodeTexVoronoi'); q.feature = 'SMOOTH_F1'; q.inputs['Scale'].default_value = sc; q.inputs['Smoothness'].default_value = .85; l.new(ad.outputs[0], q.inputs['Vector']); m = n.new('ShaderNodeMath'); m.operation = 'MULTIPLY_ADD'; l.new(q.outputs['Distance'], m.inputs[0]); m.inputs[1].default_value = w; m.inputs[2].default_value = 0
        if total: l.new(total, m.inputs[2])
        total = m.outputs[0]
    r = n.new('ShaderNodeMapRange'); r.interpolation_type = 'SMOOTHSTEP'; l.new(total, r.inputs[0]); r.inputs[1].default_value, r.inputs[2].default_value, r.inputs[3].default_value, r.inputs[4].default_value = .22, .54, 0, 1
    f, sf = n.new('GeometryNodeFieldToGrid'), n.new('GeometryNodeFieldToGrid'); f.data_type = sf.data_type = 'FLOAT'; sf.grid_items.new('FLOAT', 'fold'); l.new(got(i.outputs[0], 'density'), sf.inputs['Topology']); l.new(r.outputs[0], sf.inputs[1]); sg = n.new('GeometryNodeSampleGrid'); l.new(sf.outputs[0], sg.inputs['Grid']); l.new(ps.outputs[0], sg.inputs['Position'])
    [f.grid_items.new('FLOAT', q) for q in ('fold', 'flame')]; l.new(got(vc.outputs[0], 'density'), f.inputs['Topology']); l.new(sg.outputs[0], f.inputs[1]); l.new(flm, f.inputs[2]); vol = vc.outputs[0]
    for q_, nm in enumerate(('fold', 'flame')): st = n.new('GeometryNodeStoreNamedGrid'); st.inputs['Name'].default_value = nm; l.new(vol, st.inputs['Volume']); l.new(f.outputs[q_], st.inputs['Grid']); vol = st.outputs[0]
    sm = n.new('GeometryNodeSetMaterial'); sm.name = 'material'; l.new(vol, sm.inputs[0]); l.new(sm.outputs[0], e.inputs[0]); o.data.render.clipping = 0; o.data.render.step_size = .125; md = o.modifiers.new('folds', 'NODES'); md.node_group = g


def fire(at, moment, folder, bright=1.0, size=1.0, turn=0.0, soot=1.0, wind=(.22, .08)):
    d = folder if os.path.isabs(folder) else os.path.join(FILM, folder); about = json.load(open(os.path.join(d, 'fire.json'))); k = about['k']; bx = about['box']; s = bpy.context.scene
    v = bpy.data.volumes.new('fire'); v.filepath = os.path.join(d, 'data', 'fluid_data_0001.vdb'); v.is_sequence = True; v.frame_duration = 99999; v.frame_start = 1; v.sequence_mode = 'CLIP'
    for f in range(s.frame_start - 1, s.frame_end + 2): v.frame_offset = int(clamp(round(moment(f)), 1, about['frames'])) - f; v.keyframe_insert('frame_offset', frame=f)
    o = link(bpy.data.objects.new('fire', v)); pv = link(bpy.data.objects.new('firepivot', None)); pv.location = at; pv.scale = (size,) * 3; pv.rotation_euler.z = turn; o.parent = pv; o.matrix_basis = Matrix(((1, 0, wind[0], -bx[0] / 2), (0, 1, wind[1], -bx[1] / 2), (0, 0, 1, -.5 * k), (0, 0, 0, 1)))          # the solver counts from the corner of its box
    m = bpy.data.materials.new('fire'); m.use_nodes = True; t = m.node_tree; n, l = t.nodes, t.links; n.remove(n['Principled BSDF']); p = n.new('ShaderNodeVolumePrincipled'); l.new(p.outputs[0], n['Material Output'].inputs['Volume']); p.inputs['Density Attribute'].default_value = ''; p.inputs['Temperature Attribute'].default_value = ''
    def grid(nm): q = n.new('ShaderNodeAttribute'); q.attribute_name = nm; return N(t, q.outputs['Fac'])
    den, fl, fold = grid('density'), grid('flame'), grid('fold'); g = n.new('ShaderNodeTexCoord'); q = n.new('ShaderNodeTexNoise'); mp = n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, 1, .6); l.new(g.outputs['Object'], mp.inputs[0]); l.new(mp.outputs[0], q.inputs['Vector']); q.inputs['Scale'].default_value = 2.3; q.inputs['Detail'].default_value = 6; q.inputs['Roughness'].default_value = .66; q.inputs['Distortion'].default_value = .8; fine = N(t, q.outputs[0]).step(.30, .70, .60, 1.25)
    l.new((den.step(.12, .45) * (fold * 2.4 + .45) * fine * 6.5 * soot / size).sock, p.inputs['Density']); p.inputs['Color'].default_value = (.26, .215, .18, 1); p.inputs['Anisotropy'].default_value = .2
    hot = ((fl * 1.6) ** 1.2 * (1 - fold * .86) * fine * 1.25 - .15).min(1.3).max(0.0); bb = n.new('ShaderNodeBlackbody'); l.new(hot.step(.02, 1.05, 1150, 2550).sock, bb.inputs[0]); deep = n.new('ShaderNodeMix'); deep.data_type = 'RGBA'; deep.blend_type = 'MULTIPLY'; deep.inputs[0].default_value = 1; l.new(bb.outputs[0], deep.inputs[6]); deep.inputs[7].default_value = (1.0, .72, .40, 1)
    l.new(deep.outputs[2], p.inputs['Emission Color']); l.new((hot ** 2.6 * 7.0 * bright / size).sock, p.inputs['Emission Strength']); v.materials.append(m); _folds(o); o.modifiers['folds'].node_group.nodes['material'].inputs['Material'].default_value = m; thin_air(); return o

def thin_air():
    """Smoke drawn in steps: a small machine has no memory left for the exact way. VSTEP=1.6 (larger is quicker and coarser), VMAX=160."""
    c = bpy.context.scene.cycles; c.volume_biased = True; c.use_volume_guiding = False; c.volume_step_rate = float(os.environ.get('VSTEP', 1.6)); c.volume_max_steps = int(os.environ.get('VMAX', 160)); c.volume_bounces = 1

def firelight(at, energy, size=3.5, color=(1, .42, .12)):
    """Call it after fire(): the fire itself is left out of this light, or its soot turns pale."""
    d = bpy.data.lights.new('firelight', 'POINT'); d.color = color; d.shadow_soft_size = size; o = link(bpy.data.objects.new('firelight', d)); o.location = at; o.visible_camera = False; q = bpy.data.collections.new('not the fire')
    bake(d, 'energy', energy) if callable(energy) else setattr(d, 'energy', energy)
    for v in [v for v in bpy.data.objects if v.type == 'VOLUME']: q.objects.link(v)
    if q.objects: o.light_linking.receiver_collection = q; [setattr(k.light_linking, 'link_state', 'EXCLUDE') for k in q.collection_objects]
    return o

def vapor(name='smoke', color=(.86, .85, .84), dense=2.2, scale=1.9):
    """Smoke or dust for a round shape one meter in radius: torn at its edge, thicker inside, gone before the shape ends."""
    m = bpy.data.materials.new(name); m['vapor'] = (dense, scale); m.use_nodes = True; T = m.node_tree; n, l = T.nodes, T.links; n.remove(n['Principled BSDF']); v = n.new('ShaderNodeVolumePrincipled'); l.new(v.outputs[0], n['Material Output'].inputs['Volume']); tc, oi = n.new('ShaderNodeTexCoord'), n.new('ShaderNodeObjectInfo'); ad, sc = n.new('ShaderNodeVectorMath'), n.new('ShaderNodeVectorMath'); sc.operation = 'SCALE'; l.new(oi.outputs['Random'], sc.inputs['Scale']); sc.inputs[0].default_value = (31, 17, 23); l.new(tc.outputs['Object'], ad.inputs[0]); l.new(sc.outputs[0], ad.inputs[1])
    nz = n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = scale; nz.inputs['Detail'].default_value = 5; nz.inputs['Roughness'].default_value = .60; nz.inputs['Distortion'].default_value = .7; l.new(ad.outputs[0], nz.inputs['Vector']); q = n.new('ShaderNodeVectorMath'); q.operation = 'LENGTH'; l.new(tc.outputs['Object'], q.inputs[0]); r = N(T, q.outputs['Value'])
    l.new(((N(T, nz.outputs[0]) - .30 - r * .42).step(0, .20) * (1 - r).max(0.0) * dense * N(T, oi.outputs['Alpha'])).sock, v.inputs['Density']); v.inputs['Color'].default_value = (*color, 1); v.inputs['Anisotropy'].default_value = .35; thin_air(); return m

def puffs(way, begin, end, m, every=.085, wind=(1.6, .5), rise=.7, grow=1.0, life=99.0, clock=None, seed=2):
    """way(t): where it is made at second t. Each puff stays where it was made, swells, rises, thins and goes with the wind."""
    q = random.Random(seed); s = bpy.context.scene; clock = clock or sec; t = begin; out = []
    while t < min(end, clock(s.frame_end) + .01):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1.0); o = bpy.context.object; o.name = 'puff'; o.data.materials.append(m); p0 = Vector(way(t)) + Vector((q.uniform(-.2, .2), q.uniform(-.25, .25), 0)) * grow; st = Vector((q.uniform(1.0, 1.5), q.uniform(.7, 1.0), q.uniform(.6, .85))); age = lambda f, t=t: max(0, clock(f) - t)
        bake(o, 'location', lambda f, p0=p0, age=age: p0 + Vector((wind[0] * age(f), wind[1] * age(f), rise * age(f) ** .8 * .9))); bake(o, 'scale', lambda f, st=st, age=age: st * (.12 + 1.35 * (1 - math.exp(-age(f) * 2.2))) * grow if 0 < age(f) < life else (.0001,) * 3); bake(o, 'color', lambda f, age=age: (1, 1, 1, math.exp(-age(f) * 1.3))); out.append(o); t += every
    return out

def scraps(at, clock, n=150, seed=5, sparks=400, reach=1.0, spread=(3, .8, .7), floor=.05, color='#a7a9ac'):
    """clock(f): seconds since the blast, so that they hang when time does. Bent the way the thing was round, torn at the edge, bright outside and burnt towards the rip;
    many small ones, few large. Boxes and triangles here are what makes a blast look like a game. Heavy: cut n in half before you cut anything else."""
    from mathutils import Quaternion; from physics import thrown; from surfaces import Surface
    q = random.Random(seed); s = bpy.context.scene; S = Surface('torn'); rip = ((S.x * S.x + S.y * S.y) ** .5 + (S.noise(5, 5, .65) - .5) * .30).step(.16, .44); g = S.noise(3, 6); h = S.noise(60, 4); S.done(S.color(color, (g.step(.4, .7) * .5, '#6f665c'), (rip * .95, '#1a1613'), (rip.step(.35, .6) * rip.step(.6, .85, 1, 0) * .6, '#5d3a5a')), rip * .5 + h * .08 + .26, [(g, .02), (h, .002)], metal=.9); burnt = mat('charred', '#121110', .9); kinds, out = [], []
    for v in range(9):
        r = random.Random(100 + v); K, R = 96, 9; ph = [r.uniform(0, 6.28) for _ in range(9)]; am = [r.uniform(.4, 1) for _ in range(9)]; wide = r.uniform(.45, .95); curl = r.uniform(.25, .75) * r.choice((1, 1, -1)); A = [2 * math.pi * i / K for i in range(K)]
        rim = [.46 * (1 + .20 * am[0] * math.sin(2 * a + ph[0]) + .16 * am[1] * math.sin(3 * a + ph[1]) + .10 * am[2] * math.sin(5 * a + ph[2]) + .055 * am[3] * math.sin(11 * a + ph[3]) + .035 * am[4] * math.sin(23 * a + ph[4]) + .02 * r.uniform(-1, 1)) for a in A]; V = [(0, 0)] + [(rim[i] * k / R * math.cos(A[i]), rim[i] * k / R * math.sin(A[i]) * wide) for k in range(1, R + 1) for i in range(K)]
        def bent(x, y): d = math.hypot(x, y) / .5; return (x, y, curl * (x * x * 1.1 + .3 * y * y) + .10 * am[5] * math.sin(x * 5 + ph[5]) * math.cos(y * 6 + ph[6]) + .10 * am[7] * d ** 3 * math.sin(3 * math.atan2(y, x) + ph[7]) + .02 * math.sin(x * 19 + ph[8]) * math.sin(y * 17))
        F = [(0, 1 + i, 1 + (i + 1) % K) for i in range(K)] + [(1 + (k - 1) * K + i, 1 + k * K + i, 1 + k * K + (i + 1) % K, 1 + (k - 1) * K + (i + 1) % K) for k in range(1, R) for i in range(K)]; o = mesh('scrap', [bent(*p) for p in V], F, S.m if v % 3 else burnt, 180); kinds.append(o.data); bpy.data.objects.remove(o)
    def throw(o, low, high, up, spin):
        a, e = q.uniform(0, 6.28), q.uniform(*up); k = q.uniform(low, high) * reach; v = (math.cos(a) * math.cos(e) * k, math.sin(a) * math.cos(e) * k, math.sin(e) * k); p = [at[i] + q.uniform(-1, 1) * spread[i] for i in range(3)]; p[2] = max(p[2], floor + .02); s.collection.objects.link(o); bake(o, 'location', lambda f: Vector(thrown(clock(f), p, v, floor=floor)[0])); out.append(o)
        if spin:
            ax = Vector([q.uniform(-1, 1) for _ in range(3)]).normalized(); w = q.uniform(-14, 14); lies = next((t / 30 for t in range(1, 400) if not thrown(t / 30, p, v, floor=floor)[1]), 99); o.rotation_mode = 'QUATERNION'; bake(o, 'rotation_quaternion', lambda f: Quaternion(ax, w * min(lies, max(0, clock(f)))))
    for i in range(n): g = .05 + 1.05 * q.random() ** 4.2; o = bpy.data.objects.new('scrap', kinds[i % 9]); o.scale = (g, g * q.uniform(.5, 1), g); m = o.modifiers.new('thick', 'SOLIDIFY'); m.thickness = .012 / max(g, .1); m.offset = 0; throw(o, 9, 30, (.12, 1.25), True)
    d = mesh('spark', [(0, 0, .5), (.35, 0, -.2), (-.2, .3, -.2), (-.2, -.3, -.2)], [(0, 1, 2), (0, 2, 3), (0, 3, 1), (1, 3, 2)], glow('spark', '#ff6a14', 9)); hot = d.data; bpy.data.objects.remove(d)
    for i in range(sparks): o = bpy.data.objects.new('spark', hot); o.scale = (q.uniform(.012, .034),) * 3; throw(o, 14, 44, (-.05, 1.35), False)
    return out
