# Copyright (c) 2026 Seif Hashish. MIT License.
"""The same shot as something else: the way a thing is built is a picture too, and a change of look on the beat is a cut that costs nothing.

  look_as('lines')     thin light lines on black          look_as('clay')    plain gray in the real light: shape before color
  look_as('print')     a blueprint                        look_as('heat')    dark to white by how warm a thing is

Call it last, before go(). Or leave the scene alone and draw it with LOOK=lines; for a second shot of the same scene two lines are enough:
    import os, runpy; os.environ['LOOK'] = 'lines'; runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'turn.py'))
The browser draws 'lines' and 'print' sharper and twenty times quicker: {"turn_lines": {"engine": "browser"}} in render.json.

  quiet(o, ...)        the place: its lines stay dim, or the net of the walls eats the thing the shot is about. Floors and walls are quiet by themselves
  warm(o, .9)          how warm it is in 'heat', 0 to 1          net(o, .05)    how far apart its lines stand, in meters
  as_it_is(o, ...)     keeps its own look: words, a lit screen"""
from bl_kit import *
from surfaces import N
KINDS = ('lines', 'print', 'clay', 'heat')

def quiet(*things): [o.__setitem__('quiet', True) for o in things]
def as_it_is(*things): [o.__setitem__('keep', True) for o in things]
def warm(o, how): o['warm'] = float(how)
def net(o, step): o['net'] = float(step)

def step_of(o):
    """A net that suits the size of the thing: about twenty lines over it, on a round number."""
    if o.get('net'): return o['net']
    k = max(max(o.dimensions), .001) / 20; p = 10 ** math.floor(math.log10(k)); return min((p, 2 * p, 5 * p, 10 * p), key=lambda q: abs(math.log(q / k)))

def _lattice(t, step):
    """Lines along the two directions a face lies in, for flat things whose own mesh has only corners. As wide as a pixel and a half at any distance, and gone before they are too fine to show."""
    s = bpy.context.scene; n, l = t.nodes, t.links; g = n.new('ShaderNodeTexCoord'); c, o = n.new('ShaderNodeSeparateXYZ'), n.new('ShaderNodeSeparateXYZ'); l.new(g.outputs['Object'], c.inputs[0]); l.new(g.outputs['Normal'], o.inputs[0]); out = None
    px = N(t, n.new('ShaderNodeCameraData').outputs['View Distance']) * (36 / (s.camera.data.lens if s.camera else 50) / max(s.render.resolution_x, s.render.resolution_y) / step)
    for k in range(3):
        p = N(t, c.outputs[k]) * (1 / step) + 500.5; q = ((p.frac() - .5).abs() * -1 + .5) / px; q = q.step(.55, 1.25, 1, 0) * N(t, o.outputs[k]).abs().step(.6, .9, 1, 0); out = q if out is None else out.max(q)
    return out * px.step(.12, .34, 1, 0)

def look_as(kind):
    if kind not in KINDS: raise ValueError(f'{kind}: one of {", ".join(KINDS)}')
    s = bpy.context.scene; bpy.context.view_layer.update(); w = s.world and s.world.use_nodes and s.world.node_tree
    if kind == 'clay':
        for o in s.objects:
            if o.type == 'LIGHT': o.data.color = tuple(.85 + .15 * c for c in o.data.color)          # light first, color later
    else:
        if w: bg = w.nodes['Background']; [w.links.remove(k) for k in list(bg.inputs[0].links) + list(bg.inputs[1].links)]; bg.inputs[0].default_value = (*{'lines': (.0015,) * 3, 'print': (.006, .035, .16), 'heat': (.012, .0, .045)}[kind], 1); bg.inputs[1].default_value = 1
        for o in [o for o in s.objects if o.type == 'LIGHT']: bpy.data.objects.remove(o)
    kept = {}; near = s.camera.data.dof.focus_distance if s.camera else 1e9
    for o in list(s.objects):
        if o.type not in ('MESH', 'CURVE', 'FONT') or o.get('keep') or not o.data.materials: continue
        calm = bool(o.get('quiet')) or max(o.dimensions) > 2.5 * near; step = step_of(o); how = o.get('warm', .25 if calm else .5)
        for i, slot in enumerate(o.material_slots):
            m = slot.material
            if not m or not m.use_nodes: continue
            out = next((q for q in m.node_tree.nodes if q.type == 'OUTPUT_MATERIAL'), None)
            if out is None: continue
            air = bool(out.inputs['Volume'].links) and not out.inputs['Surface'].links; lit = next((q for q in m.node_tree.nodes if q.type == 'TEX_IMAGE'), None) if kind in ('lines', 'print') else None
            key = (kind, 'air' if air else m.name if lit else (calm, round(step, 5), round(how, 2)))
            if key not in kept: kept[key] = _material(kind, calm, step, how, air, lit)
            slot.link = 'OBJECT'; slot.material = kept[key]          # the mesh may be shared with a thing that looks another way
    if kind != 'clay': s.view_settings.look = 'None'; s.view_settings.view_transform = 'Standard'

def _material(kind, calm, step, how, air, lit):
    m = bpy.data.materials.new(kind); m.use_nodes = True; t = m.node_tree; n, l = t.nodes, t.links; n.clear(); out = n.new('ShaderNodeOutputMaterial')
    if air: l.new(n.new('ShaderNodeBsdfTransparent').outputs[0], out.inputs['Surface']); return m          # smoke is air, not a thing
    if kind == 'clay': d = n.new('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value = (.46, .46, .47, 1); l.new(d.outputs[0], out.inputs['Surface']); return m
    e = n.new('ShaderNodeEmission'); l.new(e.outputs[0], out.inputs['Surface']); lw = n.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .35; rim = N(t, lw.outputs['Facing'])
    if kind == 'heat':
        z = (rim * -.22 + how + .06).min(1.0).max(0.0); r = n.new('ShaderNodeValToRGB'); l.new(z.sock, r.inputs[0]); E = r.color_ramp.elements; E[0].position, E[0].color = 0, (.01, 0, .06, 1); E[1].position, E[1].color = 1, (1, .95, .70, 1)
        for p, c in ((.25, (.10, .0, .32, 1)), (.45, (.62, .01, .28, 1)), (.65, (1, .16, .02, 1)), (.82, (1, .55, .02, 1))): E.new(p).color = c
        l.new(r.outputs[0], e.inputs[0]); e.inputs[1].default_value = 1.1; return m
    if lit: p = n.new('ShaderNodeTexImage'); p.image = lit.image; b = n.new('ShaderNodeRGBToBW'); l.new(p.outputs[0], b.inputs[0]); v = N(t, b.outputs[0]) ** .8 * 1.5 + .004          # a screen stays readable, without its color
    else: w = n.new('ShaderNodeWireframe'); w.use_pixel_size = True; w.inputs[0].default_value = .62 * bpy.context.scene.render.resolution_y / 540; v = _lattice(t, step) * (.16 if calm else .72) + N(t, w.outputs[0]) * (.03 if calm else .12) + rim ** 3 * (.0 if calm else .55) + .003
    if kind == 'lines': e.inputs[0].default_value = (1, 1, 1, 1); l.new(v.sock, e.inputs[1])
    else: q = n.new('ShaderNodeMix'); q.data_type = 'RGBA'; l.new(v.min(1.0).sock, q.inputs[0]); q.inputs[6].default_value = (.008, .045, .20, 1); q.inputs[7].default_value = (.75, .88, 1, 1); l.new(q.outputs[2], e.inputs[0]); e.inputs[1].default_value = 1
    return m
