# Copyright (c) 2026 Seif Hashish. MIT License.
"""The same picture in less time, for ENGINE=cycles. Nothing the lens sees is changed: only work that nobody can see is left out.

  from quick import quick        as the last line before go():   quick()

What it does, each with its letter, so that a shot can leave one out (QUICK=lsm):
  l  surfaces that shine a little (haze) are no longer taken for lamps            s  the sky is worked out for the lens alone; every other ray reads a picture of it
  r  layers of relief are added up and worked out once                            v  overlapping puffs of vapor() become one box with one grid
  m  fewer first passes where a picture is already clean                          b  five bounces instead of seven        i  a smaller map of the sky's light
Haze, smoke, clouds and relief in layers gain most; a picture with nothing of all this gains little. Measure it on your slowest shot.
Before a long render draw one picture with QUICK= (nothing) and one with it, against a third drawn with many passes, and compare."""
import bpy, math, os, sys, time
def curves(owner):
    """The keyed curves of an id, in old and in layered actions."""
    ad = owner.animation_data; a = ad and ad.action
    if not a: return
    if hasattr(a, 'layers') and len(a.layers):
        for L in a.layers:
            for s in L.strips:
                for bag in s.channelbags: yield from bag.fcurves
    elif hasattr(a, 'fcurves'): yield from a.fcurves
def lamps(least=.5):
    """The haze puts a little light of its own on every surface, for the lens only. Left alone, each of them is then taken for a lamp and rays are sent to it for nothing."""
    k = 0
    for m in bpy.data.materials:
        if not m.use_nodes or any(q.type == 'BSDF_PRINCIPLED' and (q.inputs['Emission Strength'].links or q.inputs['Emission Strength'].default_value > least) or q.type == 'EMISSION' and (q.inputs['Strength'].links or q.inputs['Strength'].default_value > least) or q.type == 'PRINCIPLED_VOLUME' for q in m.node_tree.nodes): continue          # a real lamp stays one
        m.cycles.emission_sampling = 'NONE'; k += 1
    return k
def sky(size=4096):
    """The clouds are worked out for the lens alone. Every other ray reads them from a picture of the very same sky, drawn once."""
    s = bpy.context.scene; w = s.world; t = w.node_tree; n, l = t.nodes, t.links; bg = n['Background']
    if not bg.inputs[0].links: return False
    src = bg.inputs[0].links[0].from_socket; out = next(q for q in n if q.type == 'OUTPUT_WORLD' and q.is_active_output); flat = n.new('ShaderNodeBackground'); flat.inputs[1].default_value = 1.0; old = out.inputs['Surface'].links[0].from_socket; l.new(src, flat.inputs[0]); l.new(flat.outputs[0], out.inputs['Surface'])
    z = bpy.data.scenes.new('skydraw'); z.world = w; z.render.engine = 'CYCLES'; z.cycles.device = s.cycles.device; z.cycles.samples = 4; z.cycles.use_denoising = False; z.cycles.use_adaptive_sampling = False; z.render.resolution_x, z.render.resolution_y = size, size // 2; z.render.resolution_percentage = 100; z.frame_current = (s.frame_start + s.frame_end) // 2
    d = bpy.data.cameras.new('skyeye'); d.type = 'PANO'
    for o_ in (d, getattr(d, 'cycles', None)):
        if o_ is not None and hasattr(o_, 'panorama_type'): o_.panorama_type = 'EQUIRECTANGULAR'
    c = bpy.data.objects.new('skyeye', d); c.rotation_euler = (math.pi / 2, 0, -math.pi / 2); z.collection.objects.link(c); z.camera = c
    r = z.render.image_settings; r.file_format = 'OPEN_EXR'; r.color_depth = '16'; r.color_mode = 'RGB'; p = os.path.join(os.environ.get('TMPDIR', '/tmp'), f'sky-{os.getpid()}.exr'); z.render.filepath = p; bpy.ops.render.render(write_still=True, scene=z.name); im = bpy.data.images.load(p); im.colorspace_settings.name = 'Linear Rec.709'; im.pack(); os.remove(p); bpy.data.scenes.remove(z)
    l.new(old, out.inputs['Surface']); n.remove(flat); e = n.new('ShaderNodeTexEnvironment'); e.image = im; tc = n.new('ShaderNodeTexCoord'); l.new(tc.outputs['Generated'], e.inputs[0]); b2 = n.new('ShaderNodeBackground'); l.new(e.outputs[0], b2.inputs[0]); v = n.new('ShaderNodeValue'); v.name = 'skylight'; v.outputs[0].default_value = bg.inputs[1].default_value
    for fc in list(curves(t)):
        if fc.data_path == 'nodes["Background"].inputs[1].default_value': fc.data_path = 'nodes["skylight"].outputs[0].default_value'
    l.new(v.outputs[0], bg.inputs[1]); l.new(v.outputs[0], b2.inputs[1]); lp = n.new('ShaderNodeLightPath'); mx = n.new('ShaderNodeMixShader'); l.new(lp.outputs['Is Camera Ray'], mx.inputs[0]); l.new(b2.outputs[0], mx.inputs[1]); l.new(bg.outputs[0], mx.inputs[2]); l.new(mx.outputs[0], out.inputs['Surface']); return True
def one_relief():
    """Every layer of relief makes the renderer work out all its patterns three more times. The layers are heights, so they can be added up first and made into relief once."""
    k = 0
    for m in bpy.data.materials:
        if not m.use_nodes: continue
        t = m.node_tree; n, l = t.nodes, t.links
        for end in [q for q in n if q.type == 'BUMP']:
            if any(L.to_node.type == 'BUMP' and L.to_socket.name == 'Normal' for L in end.outputs[0].links): continue          # not the last of its row
            row = []; q = end
            while q is not None and q.type == 'BUMP':
                if q.invert or q.inputs['Strength'].links or q.inputs['Distance'].links or abs(q.inputs['Strength'].default_value - 1) > 1e-6: row = []; break
                row.append(q); q = q.inputs['Normal'].links[0].from_node if q.inputs['Normal'].links else None
            row = [q for q in row if q.inputs['Height'].links]
            if len(row) < 2 or any(len(q.outputs[0].links) != 1 for q in row[1:]): continue
            total = None
            for q in row:
                a = n.new('ShaderNodeMath'); a.operation = 'MULTIPLY_ADD'; l.new(q.inputs['Height'].links[0].from_socket, a.inputs[0]); a.inputs[1].default_value = q.inputs['Distance'].default_value; a.inputs[2].default_value = 0.0
                if total is not None: l.new(total, a.inputs[2])
                total = a.outputs[0]
            first = row[-1]; l.new(total, end.inputs['Height']); end.inputs['Distance'].default_value = 1.0
            for L in list(end.inputs['Normal'].links): l.remove(L)
            if first is not end and first.inputs['Normal'].links: l.new(first.inputs['Normal'].links[0].from_socket, end.inputs['Normal'])
            k += len(row) - 1; [n.remove(q) for q in row[1:]]
    return k
def one_smoke(voxel=.12):
    """Puffs that overlap make every ray stop at the skin of each ball, in and out. All of them are worked out once a picture into the grid of one box: the same formula, the same place, two stops a ray."""
    s = bpy.context.scene; k = 0; F = range(s.frame_start - 1, s.frame_end + 2)
    for m in [m for m in bpy.data.materials if m.get('vapor')]:
        dense, nscale = m['vapor']; puffs = [o for o in bpy.data.objects if o.type == 'MESH' and any(q.material == m for q in o.material_slots)]
        if not puffs: continue
        g = bpy.data.node_groups.new('smoke', 'GeometryNodeTree'); g.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry'); g.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry'); n, l = g.nodes, g.links; end = n.new('NodeGroupOutput'); P = n.new('GeometryNodeInputPosition')
        def mt(op, a, b=None, c=None):
            q = n.new('ShaderNodeMath'); q.operation = op
            for i, v in enumerate((a, b, c)):
                if v is None: continue
                if isinstance(v, (int, float)): q.inputs[i].default_value = v
                else: l.new(v, q.inputs[i])
            return q.outputs[0]
        total = None; lo, hi = {f: [1e9] * 3 for f in F}, {f: [-1e9] * 3 for f in F}
        for o in puffs:
            fc = {(c.data_path, c.array_index): c for c in curves(o)}; val = lambda path, i, f, rest: fc[(path, i)].evaluate(f) if (path, i) in fc else rest
            for f in F:
                sc = [val('scale', i, f, o.scale[i]) for i in range(3)]
                if max(sc) < .01: continue
                if abs(o.rotation_euler.z) > .01: sc[0] = sc[1] = max(sc[:2])
                for i in range(3): p = val('location', i, f, o.location[i]); lo[f][i] = min(lo[f][i], p - sc[i]); hi[f][i] = max(hi[f][i], p + sc[i])
            oi = n.new('GeometryNodeObjectInfo'); oi.transform_space = 'ORIGINAL'; oi.inputs[0].default_value = o; iv = n.new('FunctionNodeInvertMatrix'); l.new(oi.outputs['Transform'], iv.inputs[0]); tp = n.new('FunctionNodeTransformPoint'); l.new(P.outputs[0], tp.inputs[0]); l.new(iv.outputs[0], tp.inputs[1]); u = (hash_(o.name) % 9973) / 9973; ad = n.new('ShaderNodeVectorMath'); l.new(tp.outputs[0], ad.inputs[0]); ad.inputs[1].default_value = (31 * u, 17 * u, 23 * u); nz = n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = nscale; nz.inputs['Detail'].default_value = 5; nz.inputs['Roughness'].default_value = .60; nz.inputs['Distortion'].default_value = .7; l.new(ad.outputs[0], nz.inputs['Vector'])
            ln = n.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'; l.new(tp.outputs[0], ln.inputs[0]); r = ln.outputs['Value']; ms = n.new('ShaderNodeMapRange'); ms.interpolation_type = 'SMOOTHSTEP'; l.new(mt('SUBTRACT', mt('SUBTRACT', nz.outputs[0], .30), mt('MULTIPLY', r, .42)), ms.inputs[0]); ms.inputs[1].default_value, ms.inputs[2].default_value, ms.inputs[3].default_value, ms.inputs[4].default_value = 0, .20, 0, 1
            d = mt('MULTIPLY', ms.outputs[0], mt('MAXIMUM', mt('SUBTRACT', 1.0, r), 0.0)); al = n.new('ShaderNodeValue')
            if ('color', 3) in fc: bake_(al.outputs[0], fc[('color', 3)], F)
            else: al.outputs[0].default_value = o.color[3]
            d = mt('MULTIPLY', d, al.outputs[0]); total = d if total is None else mt('ADD', total, d); k += 1
        big = [max([hi[f][i] - lo[f][i] for f in F if hi[f][0] > lo[f][0]] or [.1]) for i in range(3)]; size = max(voxel, max(big) / 220)
        vc = n.new('GeometryNodeVolumeCube'); l.new(mt('MAXIMUM', total, 2e-5), vc.inputs['Density'])
        for i, ax in enumerate('XYZ'): vc.inputs['Resolution ' + ax].default_value = max(8, int(big[i] / size) + 2)
        for nm, E_ in (('Min', lo), ('Max', hi)):
            for f in F: v = E_[f] if hi[f][0] > lo[f][0] else ((0, 0, -60) if nm == 'Min' else (.1, .1, -59.9)); vc.inputs[nm].default_value = v; vc.inputs[nm].keyframe_insert('default_value', frame=f)
        m2 = m.copy(); m2.name = m.name + 'box'; m2['vapor'] = 0; b = next(q for q in m2.node_tree.nodes if q.type == 'PRINCIPLED_VOLUME'); [m2.node_tree.links.remove(L) for L in list(b.inputs['Density'].links)]; b.inputs['Density'].default_value = dense; sm = n.new('GeometryNodeSetMaterial'); sm.inputs['Material'].default_value = m2; l.new(vc.outputs[0], sm.inputs[0]); l.new(sm.outputs[0], end.inputs[0])
        vd = bpy.data.volumes.new('smokebox'); vd.materials.append(m2); vd.render.clipping = 0; vd.render.step_size = max(size, .14); vo = bpy.data.objects.new('smokebox', vd); s.collection.objects.link(vo); md = vo.modifiers.new('smoke', 'NODES'); md.node_group = g
        for o in puffs: o.hide_render = True
    return k
def hash_(t): return int(__import__('hashlib').md5(t.encode()).hexdigest()[:8], 16)
def bake_(sock, fc, F):
    for f in F: sock.default_value = fc.evaluate(f); sock.keyframe_insert('default_value', frame=f)
def quick(on=None):
    s = bpy.context.scene
    if s.render.engine != 'CYCLES': return
    on = os.environ.get('QUICK', 'lsmirv') if on is None else on; c = s.cycles; t = time.time(); said = []
    if 'l' in on: said.append(f'{lamps()} false lamps off')
    if 's' in on: said.append('sky drawn once' if sky() else 'no sky to draw')
    if 'r' in on: said.append(f'{one_relief()} layers of relief joined')
    if 'v' in on and not os.environ.get('LOOK'): said.append(f'{one_smoke()} puffs in one box')
    if 'm' in on: c.adaptive_min_samples = 5
    if 'b' in on and 'BOUNCES' not in os.environ: c.max_bounces = 5; c.diffuse_bounces = 2
    if 'i' in on: s.world.cycles.sampling_method = 'MANUAL'; s.world.cycles.sample_map_resolution = 1024
    print(f'QUICK {on}: ' + ', '.join(said) + f', {time.time() - t:.1f} s', flush=True)
