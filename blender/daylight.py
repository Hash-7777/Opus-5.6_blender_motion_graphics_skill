# Copyright (c) 2026 Seif Hashish. MIT License.
"""Out of doors: real air with a sun in it, clouds that the sun lights from its own side, and water that carries the sky.

  daylight(up, turn)              blue air, clouds that drift, haze at the horizon, a warm sun. up: degrees above the horizon, turn: degrees from +X towards +Y
  sea(broke, clock)               a sheltered water: long swell, cat's-paws, and where something broke through a mound, rings, and foam that spreads and tears
  bounce(at, size, power)         the light a bright ground throws up under a thing that is above it; seen in nothing

A low sun (6 to 15 degrees) from the side does more for a picture than any lamp: it draws every edge, warms one side and leaves the sky to cool the other.
The sun and the sky are one: turn them together, and tell matter.air() the same two numbers. Best with ENGINE=cycles; eevee draws it too, with weaker water."""
import numpy as np
from bl_kit import *
from surfaces import N, Surface


def daylight(up=11, turn=205, sun=3.6, strength=.15, warm=(1, .76, .52), clouds=1.0, seed=0.0, wind=.010):
    """clouds: 0 none, 1 a fair day, 1.6 a heavy one. A shot that has to match another keeps all numbers and the seed. Gives the sun."""
    w = bpy.data.worlds.new('daylight'); s = bpy.context.scene; s.world = w; w.use_nodes = True; T = w.node_tree; n, l = T.nodes, T.links; air = n.new('ShaderNodeTexSky')
    kinds = {e.identifier for e in air.bl_rna.properties['sky_type'].enum_items}; air.sky_type = next(q for q in ('MULTIPLE_SCATTERING', 'NISHITA', *kinds) if q in kinds)
    for k, v in dict(sun_disc=False, sun_elevation=math.radians(up), sun_rotation=math.radians(90 - turn), altitude=20, air_density=1.1, ozone_density=1.2, aerosol_density=1.6, dust_density=1.6).items():
        if hasattr(air, k): setattr(air, k, v)
    c = n.new('ShaderNodeTexCoord'); q = n.new('ShaderNodeSeparateXYZ'); l.new(c.outputs['Generated'], q.inputs[0]); X, Y, Z = (N(T, o) for o in q.outputs); e, a = math.radians(up), math.radians(turn); S = Vector((math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)))
    tm = n.new('ShaderNodeValue'); drift = N(T, tm.outputs[0]); bake(tm.outputs[0], 'default_value', lambda f: sec(f) * wind); high = Z.max(.0) + .10
    def noise(x, y, scale, detail, rough, warp, z=0.0):
        v = n.new('ShaderNodeCombineXYZ'); l.new(x.sock, v.inputs[0]); l.new(y.sock, v.inputs[1]); v.inputs[2].default_value = z; f = n.new('ShaderNodeTexNoise')
        for k, u in (('Scale', scale), ('Detail', detail), ('Roughness', rough), ('Distortion', warp)): f.inputs[k].default_value = u
        l.new(v.outputs[0], f.inputs['Vector']); return N(T, f.outputs[0])
    def lay(under, over, how):
        m = n.new('ShaderNodeMix'); m.data_type = 'RGBA'; m.clamp_factor = True; l.new(how.sock, m.inputs[0])
        for k, v in ((6, under), (7, over)): l.new(v, m.inputs[k]) if not isinstance(v, tuple) else setattr(m.inputs[k], 'default_value', (*v, 1))
        return m.outputs[2]
    x, y = X / high + drift, Y / high + drift * .35; ca, sa = math.cos(.33), math.sin(.33); hx, hy = x * ca + y * sa, y * ca - x * sa
    heap = lambda ox, oy: noise(x * .62 + ox, y * .95 + oy, 1.05, 10, .56, .25, seed) - noise(x * .2, y * .2, 1, 2, .5, 0, seed + 3) * .06; lo = .515 + (1 - clouds) * .085
    here, there = heap(0, 0), heap(S.x * .16, S.y * .16); cover = here.step(lo, lo + .085) * Z.step(.015, .10) * (1 - Z.step(.55, .95)); lit = ((here - there) * 5.5 + .52).min(1.0).max(0.0); thick = here.step(lo + .045, lo + .225)          # a little towards the sun: is there more cloud, or less?
    veil = noise(hx * .22, hy * 1.7, 1.6, 9, .66, .9, seed + 5).step(.50, .80) * noise(hx * .3, hy * .3, 1, 3, .5, 0, seed + 9).step(.42, .62) * Z.step(.05, .30) * .55; to = (X * S.x + Y * S.y + Z * S.z).max(0.0); k = 5.2; C = lambda r, g, b: (r * k, g * k, b * k)
    heaps = lay(C(.40, .46, .60), C(1.42, 1.22, 1.02), lit * (1 - thick * .45) + to ** 7 * .4); g = air.outputs[0]
    if clouds > 0: g = lay(g, C(1.05, 1.0, .98), veil * min(1, clouds)); g = lay(g, heaps, cover * .94)
    g = lay(g, C(.98, .82, .70), (Z.max(0.0) * -13).exp() * .55); g = lay(g, C(3.2, 2.2, 1.3), to ** 60 * .55 + to ** 9 * .10); l.new(g, n['Background'].inputs[0]); n['Background'].inputs[1].default_value = strength
    d = bpy.data.lights.new('sun', 'SUN'); d.energy = sun; d.color = warm; d.angle = math.radians(.6); o = link(bpy.data.objects.new('sun', d)); o.rotation_euler = (-S).to_track_quat('-Z', 'Y').to_euler(); return o


def bounce(at, size=(4.5, 2.4), power=70, color=(1, .90, .78), parent=None):
    """Hang it a meter below the thing, looking up. Without it the underside of whatever flies, hangs or stands on legs is a black hole."""
    d = bpy.data.lights.new('bounce', 'AREA'); d.shape = 'RECTANGLE'; d.size, d.size_y = size; d.energy = power; d.color = color; o = link(bpy.data.objects.new('bounce', d)); o.location = at; o.rotation_euler = (math.pi, 0, 0); o.visible_camera = o.visible_glossy = False
    if parent: o.parent = parent
    return o


def _water(name, broke, clock, deep, shallow, shore):
    s = Surface(name, True); v, k = s.value(); bake(k, 'default_value', lambda f: sec(f) * .35); q = s.at(s.x + v * .4, s.y - v, v * .6); a, b, c = s.noise(.55, 4, .55, .4, (1, 1.7, 1), q), s.noise(2.6, 4, .6, .5, (1, 1.6, 1), q), s.noise(11, 3, .6, .2, (1, 1.4, 1), q); calm = s.noise(.09, 3).step(.40, .62); foam = None; col = [deep, (s.noise(.05, 4).step(.4, .65) * .6, shallow)]
    if broke:
        t, k = s.value(); bake(k, 'default_value', lambda f: max(0, clock(f))); d = ((s.x - broke[0]) * (s.x - broke[0]) + (s.y - broke[1]) * (s.y - broke[1])) ** .5 + (s.noise(1.1, 5, .7) - .5) * 1.5; R = t.max(0) ** .55 * 3.0 + t.step(0, .05) * .5
        lace = s.cells(2.6, True, None, s.at(s.x + b * .5, s.y + a * .6, 0)).step(.02, .16, 1, 0).max(s.cells(7, True).step(.02, .20, 1, 0) * .8); core = (d - R * .62).step(-.55, .1, 1, 0)
        foam = ((d - R).step(-.5, .15, 1, 0) * (lace * .85 + s.noise(5, 6, .75).step(.50, .66) * .5) + core * s.noise(2.2, 6, .7).step(.30, .55) * 1.1).min(1) * t.step(0, .06); col += [((d - R * 1.1).step(-1, .5, 1, 0) * .5 * t.step(0, .1), shore), (foam * .93, '#e9f0f1')]
    return s.done(s.color(*col), (foam * .5 + .035) if foam else .035, [(a, .16), (b, .040), (c * (calm * .75 + .25), .010)] + ([(foam * s.noise(24, 5, .7), .035)] if foam else []), spec=.6)

def sea(broke=None, clock=None, x=(-90, 120), y=(0, 60), z=0.0, deep='#06222a', shallow='#0d3a3c', shore='#2c7a80', name='sea'):
    """broke: (x, y) where something comes up or goes in, at clock(f) = 0; clock counts seconds. The net is fine only there, so a wide water costs little.
    Its color comes from what stands round it: water in an empty scene is a gray sheet. Close to the lens the relief of the surface must be real: keep the lens above 30 cm."""
    m = _water(name + 'water', broke, clock, deep, shallow, shore)
    if not broke:
        X, Y = np.linspace(*x, 40), np.linspace(*y, 30); o = mesh(name, [(p, q, z) for p in X for q in Y], [(i * 30 + j, (i + 1) * 30 + j, (i + 1) * 30 + j + 1, i * 30 + j + 1) for i in range(39) for j in range(29)], m, 180); return o
    fine = lambda c, a, b: sorted({v for v in [a, b, *np.linspace(a, c - 6.5, 9), *np.linspace(c - 6.5, c + 6.5, 200), *np.linspace(c + 6.5, b, 12)] if a <= v <= b}); X, Y = fine(broke[0], *x), fine(broke[1], *y); k = len(Y); o = mesh(name, [(p, q, z) for p in X for q in Y], [(i * k + j, (i + 1) * k + j, (i + 1) * k + j + 1, i * k + j + 1) for i in range(len(X) - 1) for j in range(k - 1)], m, 180)
    from water import _tree
    t, geo, end = _tree(o, 'heave'); c = t.nodes.new('ShaderNodeValue'); bake(c.outputs[0], 'default_value', clock); now = N(t, c.outputs[0]); ps = t.nodes.new('GeometryNodeInputPosition'); sp = t.nodes.new('ShaderNodeSeparateXYZ'); t.links.new(ps.outputs[0], sp.inputs[0]); u, v = N(t, sp.outputs[0]) - broke[0], N(t, sp.outputs[1]) - broke[1]
    nz = t.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = .9; nz.inputs['Detail'].default_value = 5; t.links.new(ps.outputs[0], nz.inputs['Vector']); torn = N(t, nz.outputs[0]) - .5; d = (u * u + v * v) ** .5 + torn * 1.1; bell = lambda q, w: ((q / w) * (q / w) * -1).exp(); after = now.max(0)
    mound = bell(d, .85) * now.step(-.42, -.04) * now.step(.0, .16, 1, 0) * .42; lip = bell(d - after * 2.4 - .25, .20) * after.step(0, .05) * after.step(.10, .75, 1, 0) * (torn * 1.7 + .24); rings = (d * 5.2 - after * 13.0).sin() * bell(d - after * 2.4, 1.25) * after.step(.05, .5) * (after * -.9).exp() * .20; pit = bell(d, .7) * after.step(0, .1) * after.step(.3, .9, 1, 0) * -.30
    q = t.nodes.new('ShaderNodeCombineXYZ'); t.links.new((mound + lip + rings + pit).sock, q.inputs[2]); g = t.nodes.new('GeometryNodeSetPosition'); t.links.new(geo, g.inputs['Geometry']); t.links.new(q.outputs[0], g.inputs['Offset']); t.links.new(g.outputs[0], end); return o
