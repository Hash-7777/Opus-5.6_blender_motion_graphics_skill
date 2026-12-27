# Copyright (c) 2026 Seif Hashish. MIT License.
"""What surfaces know about their own shape and place, on top of surfaces.py, and shapes with no hard corner in them.

  S.edge()                    1 on edges that stick out, where paint rubs through and metal shines (needs a mesh with points to spare)
  S.hollow()                  1 in folds that turn inward, where dirt stays
  brushed(S, axis, amount)    shine drawn out round an axis or along one, as a lathe or a belt leaves it
  through(S, color, share)    light that goes through a thin thing: a leaf, a lamp cover
  under(S, color, depth)      light that goes in and comes out beside: wax, skin, glaze
  lacquer(name, ...)          car paint: metal flakes under a clear coat, darker where it turns away
  pane(name, tint, dust)      one thin sheet of glass: a window, a windshield, a lamp cover, the same from both sides
  tarmac(name, wet)           a road: stones standing out of tar, texture at every size, water only in the low places
  air(turn, up)               depth: with distance everything goes over into the color of the air. Call it last, before go()
  form(name, size)            a block as a caster or a press makes it: no flat side, no hard corner
  skinned(name, rings, m)     one smooth skin over a row of rings; rounded(...) gives such a ring
  badge(name, loops, ...)     a traced mark as a real badge: metal lines on enamel, bent to whatever it sits on

Masks are multiplied: rubbed = S.edge() * S.noise(30).step(.4, .6). A wear that is the same everywhere is not wear."""
from bl_kit import *
from surfaces import Surface, N
import numpy as np

def _edge(s, lo=.515, hi=.575): return N(s.t, s.geo.outputs['Pointiness']).step(lo, hi)
def _hollow(s, lo=.435, hi=.490): return N(s.t, s.geo.outputs['Pointiness']).step(lo, hi, 1, 0)
Surface.edge, Surface.hollow = _edge, _hollow


def brushed(s, axis='Z', amount=.7, turn=0.0, round_=True):
    """Call it after s.done(...). round_: the lines run round the axis (a lathe); otherwise along it (a belt)."""
    if round_: g = s.n.new('ShaderNodeTangent'); g.direction_type = 'RADIAL'; g.axis = axis; out = g.outputs[0]
    else:
        g = s.n.new('ShaderNodeCombineXYZ'); g.inputs['XYZ'.index(axis)].default_value = 1; v = s.n.new('ShaderNodeVectorTransform'); v.vector_type = 'VECTOR'; v.convert_from, v.convert_to = 'OBJECT', 'WORLD'; s.l.new(g.outputs[0], v.inputs[0]); out = v.outputs[0]
    s.l.new(out, s.I['Tangent']); s.I['Anisotropic'].default_value = amount; s.I['Anisotropic Rotation'].default_value = turn; return s.m

def under(s, color, depth=.004, share=.35):
    s.I['Subsurface Weight'].default_value = share; s.I['Subsurface Radius'].default_value = tuple(lin(color)); s.I['Subsurface Scale'].default_value = depth; return s.m

def through(s, color, share=.45):
    o = s.n['Material Output']; t = s.n.new('ShaderNodeBsdfTranslucent'); t.inputs[0].default_value = (*lin(color), 1); m = s.n.new('ShaderNodeMixShader'); m.inputs[0].default_value = share
    was = o.inputs['Surface'].links[0].from_socket; s.l.new(was, m.inputs[1]); s.l.new(t.outputs[0], m.inputs[2]); s.l.new(m.outputs[0], o.inputs['Surface']); return s.m


def lacquer(name='lacquer', color='#a80014', flakes='#dc0c2c', away='#3a020c', metal=.85, coat=.35, dirt=.15):
    """A coat at full strength turns a panel seen flat into silver: .35 keeps the color. 'away' is the color where it turns from the lens: deep, never black."""
    s = Surface(name); lw = s.n.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .5; turn = N(s.t, lw.outputs['Facing']); grit = s.noise(900, 2).step(.48, .62); low = s.noise(3, 6, .65).step(.45, .75) * dirt
    return s.done(s.color(color, (grit * .55, flakes), (turn.step(.35, 1.0) * .5, away), (low * .5, '#6a5a48')), .30 + low * .5, metal=metal, coat=coat)


def pane(name='pane', tint=(.80, .86, .84), dust=.12):
    """A sheet without thickness: one sees in through a little color, the sky lies on it, more the flatter one looks, and dust catches the sun. Its back side is told that light
    is leaving, or the sheet whose skin happens to be wound the other way turns into a mirror."""
    s = Surface(name); n, l = s.n, s.l; d = (s.noise(3, 6, .65).step(.45, .8) * dust + s.noise(6, 5).step(.4, .8) * dust * .3).min(.6); s.I['Base Color'].default_value = (*lin('#b9ab96'), 1); s.I['Roughness'].default_value = .85; t = n.new('ShaderNodeBsdfTransparent'); t.inputs[0].default_value = (*tint, 1); g = n.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value = .012
    f = n.new('ShaderNodeFresnel'); l.new((N(s.t, s.geo.outputs['Backfacing']) * (1 / 1.52 - 1.52) + 1.52).sock, f.inputs[0]); a, b = n.new('ShaderNodeMixShader'), n.new('ShaderNodeMixShader'); l.new((N(s.t, f.outputs[0]) * 1.25 + .035).min(1.0).sock, a.inputs[0]); l.new(t.outputs[0], a.inputs[1]); l.new(g.outputs[0], a.inputs[2]); l.new(d.sock, b.inputs[0]); l.new(a.outputs[0], b.inputs[1]); l.new(s.b.outputs[0], b.inputs[2]); l.new(b.outputs[0], n['Material Output'].inputs['Surface']); s.m.surface_render_method = 'BLENDED'; s.m.use_transparency_overlap = False; return s.m


def tarmac(name='tarmac', wet=0.0):
    """Stones, not noise: every stone its own gray. Texture at 4 mm, 1.5 cm, 10 cm and 3 m, because small stones vanish with distance and a noise cleaner wipes away what is weak."""
    s = Surface(name)
    def own(x): q = s.n.new('ShaderNodeSeparateColor'); s.l.new(x.outputs['Color'], q.inputs[0]); return N(s.t, q.outputs[0])
    a, b = s._tex('ShaderNodeTexVoronoi', 62, None, None), s._tex('ShaderNodeTexVoronoi', 148, None, None); big, small = N(s.t, a.outputs['Distance']).step(.16, .62, 1, 0), N(s.t, b.outputs['Distance']).step(.16, .60, 1, 0); ta, tb = own(a), own(b)
    clump = s.noise(30, 4, .72).step(.34, .66); blot = s.noise(8.5, 5, .70).step(.34, .66); patch = s.noise(.35, 4, .6).step(.40, .62); lost = s.noise(2.2, 5, .68).step(.50, .64) * s.noise(44, 3, .6).step(.50, .60)
    jog = (s.noise(1.6, 6, .7) - .5) * .9; crack = s.cells(.33, True, None, s.at(s.x + jog, s.y - jog, s.z)).step(0, .010, 1, 0) * s.noise(.22, 3).step(.48, .58)
    hill = big * .62 + small * .38; low = s.noise(.26, 4, .50, .12) + (s.noise(2.4, 4, .6) - .5) * .05; pool = (low - hill * .030).step(.592, .606) * wet; damp = low.step(.43, .59) * wet; pale = (big * ta * ta * 1.25 + small * tb * tb * .55 * (1 - big * .5)).min(1.0)
    return s.done(s.color('#3b3a39', (pale, '#a8a39a'), (big * (1 - ta).step(.62, .95) * .75, '#23262a'), (clump * .34, '#2b2a29'), (blot * .30, '#6e6b66'), (patch * .30, '#333231'), (lost * .72, '#1b1a1a'), (crack * .92, '#0e0d0d'), (damp * .46, '#1f1e1d'), (pool * .72, '#121211')),
                  (.95 - damp * (.20 + big * .22)) * (1 - pool) + pool * .014, [(blot * (1 - pool), .0060), (hill * (1 - pool), .0095), (1 - lost * (1 - pool), .0060), (1 - crack * (1 - damp * .5), .0120), (clump * (1 - pool), .0030)], spec=.42)


def air(sun_turn, sun_up, reach=420.0, thick=.80, cool=(.42, .52, .66), warm=(1.0, .78, .56), bright=.62, skip=()):
    """reach: meters until most of a thing has gone over into the air. The sun stands at sun_turn degrees from +X towards +Y, sun_up degrees high; towards it the air is warm.
    skip: names of materials that shine by themselves or are smoke, fire or glass."""
    e, a = math.radians(sun_up), math.radians(sun_turn); S_ = Vector((math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)))
    for m in list(bpy.data.materials):
        if not m.use_nodes or m.name.split('.')[0] in skip: continue
        t = m.node_tree; n, l = t.nodes, t.links; out = next((q for q in n if q.type == 'OUTPUT_MATERIAL'), None)
        if out is None or not out.inputs['Surface'].links: continue
        was = out.inputs['Surface'].links[0].from_socket; far = N(t, n.new('ShaderNodeCameraData').outputs['View Distance']); g = n.new('ShaderNodeNewGeometry'); q = n.new('ShaderNodeSeparateXYZ'); l.new(g.outputs['Position'], q.inputs[0]); low = (N(t, q.outputs[2]).max(-9.0) * -.045).exp().min(1.35)
        dt = n.new('ShaderNodeVectorMath'); dt.operation = 'DOT_PRODUCT'; l.new(g.outputs['Incoming'], dt.inputs[0]); dt.inputs[1].default_value = tuple(-S_); to = N(t, dt.outputs['Value']).max(0.0) ** 3
        f = (1 - (far * (-1 / reach)).exp()) * low * thick; f = (f * N(t, n.new('ShaderNodeLightPath').outputs['Is Camera Ray'])).min(.96)          # for the lens only: other rays do not need it
        mx = n.new('ShaderNodeMix'); mx.data_type = 'RGBA'; l.new(to.sock, mx.inputs[0]); mx.inputs[6].default_value = (*cool, 1); mx.inputs[7].default_value = (*warm, 1); em = n.new('ShaderNodeEmission'); l.new(mx.outputs[2], em.inputs[0]); em.inputs[1].default_value = bright
        ms = n.new('ShaderNodeMixShader'); l.new(f.sock, ms.inputs[0]); l.new(was, ms.inputs[1]); l.new(em.outputs[0], ms.inputs[2]); l.new(ms.outputs[0], out.inputs['Surface']); m.cycles.emission_sampling = 'NONE'          # or every surface counts as a lamp


def form(name, size, loc=(0, 0, 0), m=None, bev=0.0, rot=(0, 0, 0), full=None, n=14):
    """'full' says how boxy it is: 3 a pebble, 5 a cushion, 9 a machined block. Without it the wanted edge radius decides."""
    x, y, z = (s / 2 for s in size); p = full or max(4.0, min(12.0, .55 * min(size) / max(bev, .0008) + 2.5)); V, F, at = [], [], {}
    def v(c):
        k = tuple(round(q, 6) for q in c)
        if k not in at: r = (abs(c[0]) ** p + abs(c[1]) ** p + abs(c[2]) ** p) ** (1 / p); at[k] = len(V); V.append((c[0] / r * x, c[1] / r * y, c[2] / r * z))
        return at[k]
    g = [math.tan((2 * i / n - 1) * math.pi / 4) for i in range(n + 1)]          # more rows towards the edges, where the bend is
    for ax in range(3):
        for sg in (-1, 1):
            for i in range(n):
                for j in range(n):
                    q = []
                    for a, b in ((g[i], g[j]), (g[i + 1], g[j]), (g[i + 1], g[j + 1]), (g[i], g[j + 1])): c = [0, 0, 0]; c[ax] = sg; c[(ax + 1) % 3] = a; c[(ax + 2) % 3] = b; q.append(v(c))
                    F.append(tuple(q if sg > 0 else q[::-1]))
    o = mesh(name, V, F, m, 180); o.location = loc; o.rotation_euler = rot; return o

def skinned(name, rings, m, caps=True, closed=True):
    k = len(rings[0]); V = [tuple(p) for r in rings for p in r]; F = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(len(rings) - 1) for j in range(k if closed else k - 1)]
    if caps: F += [tuple(range(k - 1, -1, -1)), tuple(range((len(rings) - 1) * k, len(rings) * k))]
    return mesh(name, V, F, m, 40)

def rounded(cx, cy, hx, hy, p, k=72):
    """k points of a rectangle with round corners; p says how square: 2 is an oval, 10 nearly a box."""
    out = []
    for i in range(k): t = 2 * math.pi * (i + .5) / k; c, s = math.cos(t), math.sin(t); r = (abs(c) ** p + abs(s) ** p) ** (-1 / p); out.append((cx + hx * c * r, cy + hy * s * r))
    return out


def badge(name, loops, tall, place, line, enamel=None, up=.0030, base=.0016, bev=.00022):
    """loops: the outlines trace_mark.py found, one high, their middle at 0. tall: meters. place(u, v) gives the point of the surface u to the right and v above
    the middle, and the way it looks there: so the badge follows a hood or a cup. Gives the lines and, with an enamel material, the shield behind them."""
    b = min(bev, tall * .0030); L = [[(x * tall, y * tall) for x, y in P] for P in loops]; o = outline(name, L, up - base * .5, line, b, 2); o.data.offset = -b; o.rotation_euler = (0, 0, 0); bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); seen = {}
    def at(u, v): k = (round(u, 5), round(v, 5)); seen[k] = seen.get(k) or tuple(Vector(q) for q in place(u, v)); return seen[k]
    mid = (up + base * .5) / 2
    for q in me.vertices: P, n = at(q.co.x, q.co.y); q.co = P + n * (mid + q.co.z)
    me.materials.clear(); me.materials.append(line); lines = link(bpy.data.objects.new(name, me))
    if enamel is None: return lines, None
    size = lambda P: abs(sum(P[i][0] * P[(i + 1) % len(P)][1] - P[(i + 1) % len(P)][0] * P[i][1] for i in range(len(P)))); big = max(L, key=size); big = big[::2] if len(big) > 260 else big
    rings = [[(lambda P, n: P + n * z)(*at(x * s, y * s)) for x, y in big] for s, z in ((1.012, -.0012), (1.012, base * .7), (.997, base), (.93, base), (.80, base), (.62, base), (.42, base), (.22, base), (.02, base))]
    return lines, skinned(name + '-shield', rings, enamel, caps=False)
