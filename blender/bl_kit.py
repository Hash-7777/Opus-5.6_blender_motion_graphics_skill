# Copyright (c) 2026 Seif Hashish. MIT License.
"""Blender kit for film shots: a lens, light, real materials and motion as pure functions of time.

A scene is one Python file that builds a place, moves a few things and ends with go('name'). Run it
from the film's own folder, which holds assets/ (the real screens and the product's mark):

  Blender -b --factory-startup --python scenes/x.py -- stills 1,60,100     quick looks, into stills/
  Blender -b --factory-startup --python scenes/x.py -- frames 1 105 3      every third frame, into frames/x/
  Blender -b --factory-startup --python scenes/x.py -- frames 1 105        the rest; frames on disk are kept

  Blender -b --factory-startup --python scenes/x.py -- fit 20,60,100       how little work a clean picture takes here

scripts/render_shot.sh does these in order for several shots. Settings from the environment:
RES=1920x1080  ENGINE=eevee (quick) or cycles (follows every ray)  DEVICE=cpu keeps cycles off the graphics chip
SPP=auto (samples a pixel: what 'fit' found for this shot on this computer, else 8, or 96 for cycles; or a number)
PACE=1 (1.3 plays every move 1.3 times quicker)  OUT=folder  and for cycles NOISE=0.02  BOUNCES=7  THROUGH=4 (skins of glass or water light may cross)
LOOK=lines, print, clay or heat: the same shot as something else (looks.py)
POOL=512 (megabytes for shadows in eevee: 1024, 1536, 2048; a log that says 'Shadow buffer full' needs the next one, or pictures
get stripes on their walls or light through them)

Everything is in meters. Build things at their true size: a lens only behaves on true sizes.
"""
import bpy, json, math, os, sys, time
from mathutils import Vector, Quaternion, Matrix

QUICK = os.environ.get('ENGINE', 'eevee') == 'eevee'          # the graphics chip draws the frame in one go: about ten times quicker, a third of the memory
GPU_MAX = min(100.0, max(20.0, float(os.environ.get('GPU_MAX', 100))))        # the share of the time the graphics chip may work, in a hundred
PACE = float(os.environ.get('PACE', 1))                      # 1.3 plays every move 1.3 times quicker
ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
FILM = os.environ.get('FILM', os.getcwd())
def fitted(name):
    """What scripts/plan_render.py settled for this shot on this computer: {'samples': 9, 'scale': 1.0, ...}, or nothing."""
    try: return json.load(open(os.path.join(FILM, 'out', 'fit.json')))['shots'].get(name, {})
    except (OSError, ValueError, KeyError): return {}
def samples(name, usual): v = os.environ.get('SPP', 'auto'); return int(v) if v != 'auto' else int(fitted(name).get('samples', usual))
def asset(n): return n if os.path.isabs(n) else os.path.join(FILM, 'assets', n)

# ---------------------------------------------------------------- scene and render
def start(name, frames, fps=30, view='AgX - Medium High Contrast', exposure=0.0):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.edit.keyframe_new_interpolation_type = 'LINEAR'
    s = bpy.context.scene; s.name = name; s.frame_start, s.frame_end = 1, frames
    r = s.render; r.fps = fps; w, h = map(int, os.environ.get('RES', '1920x1080').split('x'))
    r.resolution_x, r.resolution_y = w, h; r.resolution_percentage = 100 if ARGS[:1] != ['frames'] else round(100 * fitted(name).get('scale', 1))
    if QUICK:
        r.engine = 'BLENDER_EEVEE'; e = s.eevee; e.taa_render_samples = samples(name, 8); e.use_raytracing = True; e.gi_cubemap_resolution = '512'; e.shadow_ray_count = 2; e.shadow_pool_size = os.environ.get('POOL', '512')
        e.ray_tracing_options.resolution_scale = '1'; e.ray_tracing_options.trace_max_roughness = 0.6; e.fast_gi_distance = 0; e.fast_gi_ray_count = 3
    else:
        r.engine = 'CYCLES'; p = bpy.context.preferences.addons['cycles'].preferences
        c = s.cycles; c.device = 'CPU'
        for kind in () if os.environ.get('DEVICE') == 'cpu' else ('METAL', 'OPTIX', 'CUDA', 'HIP', 'ONEAPI'):      # whichever graphics chip is here; none is fine too, only slower
            try: p.compute_device_type = kind; p.get_devices()
            except TypeError: continue
            if any(d.type == kind for d in p.devices):
                for d in p.devices: d.use = d.type == kind
                c.device = 'GPU'; break
        c.samples = samples(name, 96); c.use_adaptive_sampling = True
        c.adaptive_threshold = float(os.environ.get('NOISE', 0.02)); c.adaptive_min_samples = 12; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_use_gpu = c.device == 'GPU'; c.denoising_quality = 'BALANCED'; c.denoising_prefilter = os.environ.get('CLEAN', 'ACCURATE')
        c.max_bounces = int(os.environ.get('BOUNCES', 7)); c.diffuse_bounces = 3; c.glossy_bounces = 3; c.transmission_bounces = int(os.environ.get('THROUGH', 4))
        c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 10; c.blur_glossy = 0.6
        c.seed = 0; c.use_animated_seed = True
    r.use_persistent_data = False;        # keeping data between frames filled 8 GB and doubled the time
    r.use_motion_blur = True; r.motion_blur_shutter = 0.5
    s.view_settings.view_transform = 'AgX'; s.view_settings.look = view; s.view_settings.exposure = exposure
    r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGB'; r.image_settings.color_depth = '8'; r.dither_intensity = 1.0
    return s

VISIBLE = 3.0                                                # how much false texture may change between a light and a twice as careful drawing, in steps of 255: set by eye on enlarged crops
def seen(a, b, k=24):
    """False texture an eye would find: grain, steps and stripes in one picture and not in the other. Soft shifts are
    left out, because nobody sees them. The worst hundredth of the patches decides."""
    import numpy as np
    def box(d, k): c = np.cumsum(np.cumsum(np.pad(d, ((k // 2 + 1, k // 2), (k // 2 + 1, k // 2)), 'edge'), 0, dtype='f8'), 1); return (c[k:, k:] - c[:-k, k:] - c[k:, :-k] + c[:-k, :-k]) / k / k
    d = (a - b).mean(2) * 255; d = box(d, 3) - box(d, 11); h, w = d.shape[0] // k * k, d.shape[1] // k * k
    return float(np.percentile(np.sqrt((d[:h, :w].reshape(h // k, k, w // k, k) ** 2).mean((1, 3))), 99))

def fit(name, before, frames, patience=60):
    """Draws a few frames lightly and then twice as carefully. Where the two look alike the light way is enough; where
    grain or jagged edges differ (sparkling metal, water) the shot gets the careful one. Also learns how long a frame
    takes on this computer; a slow one stops after 'patience' seconds with what it has. Prints one line of JSON for
    scripts/plan_render.py."""
    import numpy as np, tempfile
    s = bpy.context.scene; r = s.render; light, careful = (4, 8) if QUICK else (16, 48); cost, gaps, t0 = [], {}, time.time()
    def draw(f, n, folder):
        if QUICK: s.eevee.taa_render_samples = n
        else: s.cycles.samples = n
        t = time.time(); before and before(f); s.frame_set(f); r.filepath = os.path.join(folder, 'fit.png'); bpy.ops.render.render(write_still=True); took = time.time() - t
        im = bpy.data.images.load(r.filepath); a = np.empty(len(im.pixels), 'f4'); im.pixels.foreach_get(a); a = a.reshape(im.size[1], im.size[0], -1)[..., :3]; bpy.data.images.remove(im); return a, took
    with tempfile.TemporaryDirectory() as d:
        draw(frames[0], 1, d)                              # the first frame also prepares the materials: not counted
        for f in sorted(frames, key=lambda q: abs(q - sum(frames) / len(frames))):      # the middle one first
            if cost and time.time() - t0 > patience: break
            a, ta = draw(f, light, d); b, tb = draw(f, careful, d); cost.append((ta, tb)); gaps[f] = round(seen(a, b), 2)
    ta, tb = (sorted(c[i] for c in cost)[len(cost) // 2] for i in (0, 1)); each = max(0.0, (tb - ta) / (careful - light))
    print('FIT ' + json.dumps({'name': name, 'samples': careful if max(gaps.values()) > VISIBLE else light, 'fixed': round(max(0.0, ta - each * light), 3), 'each': round(each, 4), 'light': light, 'gaps': gaps, 'limit': VISIBLE, 'engine': 'eevee' if QUICK else 'cycles', 'size': [r.resolution_x, r.resolution_y]}), flush=True)

def go(name, before=None):
    """Render what the command line asked for, printing seconds a frame. 'frames a b step' takes every
    step-th frame first, so the motion can be judged before the rest is filled in."""
    s = bpy.context.scene; mode = ARGS[0] if ARGS else 'stills'
    if mode == 'fit': return fit(name, before, [int(x) for x in ARGS[1].split(',')])
    if os.environ.get('LOOK') and not os.environ.get('HANDOVER'): __import__('looks').look_as(os.environ['LOOK'])          # the same shot in lines, print, clay or heat
    out = os.environ.get('OUT', os.path.join(FILM, 'stills' if mode == 'stills' else 'frames/' + name)); os.makedirs(out, exist_ok=True)
    todo = [int(x) for x in ARGS[1].split(',')] if mode == 'stills' else range(int(ARGS[1]), int(ARGS[2]) + 1, int(ARGS[3]) if len(ARGS) > 3 else 1)
    if os.environ.get('HANDOVER'): return __import__('hand_over').hand(name, list(todo), before)          # the browser draws it: render_film.py draft
    plan = fitted(name) if os.environ.get('SPP', 'auto') == 'auto' else {}
    for f in todo:
        p = os.path.join(out, f'{name}-{f:04d}.png' if mode == 'stills' else f'{f:05d}.png')
        if mode == 'frames' and os.path.exists(p): continue
        if mode == 'frames' and plan.get('careful') is not None: s.eevee.taa_render_samples = s.cycles.samples = plan['samples'] if any(a <= f <= b for a, b in plan['careful']) else min(plan['light'], plan['samples'])
        t = time.time(); before and before(f); s.frame_set(f); s.render.filepath = p + '.part.png'; bpy.ops.render.render(write_still=True)
        os.replace(p + '.part.png', p); d = time.time() - t; say_first(); print(f'SHOT {name} frame {f}: {d:.1f} s', flush=True); rest(d)

def say_first():
    """Blender's own lines go out before ours: a warning in the log then stands above the picture it belongs to."""
    try: __import__('ctypes').CDLL(None).fflush(None)
    except Exception: pass          # elsewhere the warnings come in lumps, some pictures late

def rest(d):
    """With GPU_MAX=90 the chip rests a ninth of the time it has just worked; twice and four times as long when the Mac says it is hot."""
    if GPU_MAX >= 100: return
    hot = 0
    if sys.platform == 'darwin':
        try: hot = int(__import__('subprocess').run(['notifyutil', '-g', 'com.apple.system.thermalpressurelevel'], capture_output=True, text=True, timeout=5).stdout.split()[-1])
        except Exception: pass
    time.sleep(d * (100 / GPU_MAX - 1) * (1 if hot < 2 else 2 if hot == 2 else 4)); hot >= 2 and print(f'the computer is hot (level {hot}): a longer rest', flush=True)

# ---------------------------------------------------------------- time
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def lerp(a, b, t): return a + (b - a) * t
def sec(f): return f / PACE / bpy.context.scene.render.fps                    # real seconds, for physics.py: a fall keeps its true speed at any pace
def span(f, a, b): return clamp((f - a) / (b - a))
def ease(t): t = clamp(t); return t * t * t * (t * (6 * t - 15) + 10)          # starts and lands at rest
def land(t, k=4.0): t = clamp(t); return (1 - math.exp(-k * t) * (1 + k * t * (1 - t))) / (1 - math.exp(-k)) if t < 1 else 1.0
def mix(a, b, t): return Vector(a).lerp(Vector(b), t)

def bake(ob, path, fn, frames=None, index=-1):
    """Key a value on every frame from fn(frame): the same frame always draws the same picture."""
    s = bpy.context.scene
    for f in frames or range(s.frame_start - 1, s.frame_end + 2):
        v = fn(f * PACE); setattr(ob, path, v) if index < 0 else getattr(ob, path).__setitem__(index, v)
        ob.keyframe_insert(path, index=index, frame=f)

# ---------------------------------------------------------------- lens and light
def camera(pos, aim, lens=50, fstop=2.8, focus=None, roll=None):
    """pos, aim and focus are points or functions of the frame; lens and fstop too."""
    s = bpy.context.scene; d = bpy.data.cameras.new('cam'); c = bpy.data.objects.new('cam', d); s.collection.objects.link(c); s.camera = c
    c.rotation_mode = 'QUATERNION'; d.sensor_width = 36; d.dof.use_dof = True; d.dof.aperture_blades = 9; d.clip_start = 0.005; d.clip_end = 500
    F = lambda v: v if callable(v) else (lambda f: v)
    pos, aim, lens, fstop, focus = F(pos), F(aim), F(lens), F(fstop), F(focus or aim); last = None
    for f in range(s.frame_start - 1, s.frame_end + 2):
        g = f * PACE; p, a = Vector(pos(g)), Vector(aim(g)); q = (a - p).to_track_quat('-Z', 'Y')
        if roll: q = q @ Quaternion((0, 0, 1), roll(g))
        if last and last.dot(q) < 0: q.negate()
        last = q.copy(); c.location, c.rotation_quaternion = p, q; d.lens = lens(g); d.dof.aperture_fstop = fstop(g)
        ax = (a - p).normalized(); d.dof.focus_distance = max(0.02, (Vector(focus(g)) - p).dot(ax))
        for t, n in ((c, 'location'), (c, 'rotation_quaternion'), (d, 'lens'), (d.dof, 'aperture_fstop'), (d.dof, 'focus_distance')): t.keyframe_insert(n, frame=f)
    return c

def area(loc, aim, size, power, color=(1, 1, 1), size_y=None, spread=180, show=False):
    l = bpy.data.lights.new('area', 'AREA'); l.energy = power; l.color = color; l.size = size; l.spread = math.radians(spread)
    if size_y: l.shape = 'RECTANGLE'; l.size_y = size_y
    o = bpy.data.objects.new('area', l); bpy.context.scene.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(aim) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = show; return o

def probe(loc, reach, start_=0.05):
    """What a shiny thing here would see, behind the lens included. Only the quick engine needs telling."""
    if not QUICK: return None
    p = bpy.data.lightprobes.new('probe', 'SPHERE'); p.influence_distance = reach; p.clip_start = start_; p.clip_end = 60
    o = bpy.data.objects.new('probe', p); bpy.context.scene.collection.objects.link(o); o.location = loc; return o

def mirror(loc, w, d, near=0.05):
    """A true mirror picture over still water or a polished floor, for the quick engine."""
    if not QUICK: return None
    p = bpy.data.lightprobes.new('mirror', 'PLANE'); p.influence_distance = near; o = bpy.data.objects.new('mirror', p); bpy.context.scene.collection.objects.link(o); o.location = loc; o.scale = (w / 2, d / 2, 1); return o

def sky(kind='flat', color=(0.05, 0.06, 0.08), strength=1.0, hdri=None, turn=0.0):
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; n = w.node_tree.nodes; l = w.node_tree.links; bg = n['Background']
    bg.inputs[1].default_value = strength
    if hdri:
        e = n.new('ShaderNodeTexEnvironment'); p = os.path.join(bpy.utils.resource_path('LOCAL'), 'datafiles/studiolights/world', hdri)
        e.image = bpy.data.images.load(p if os.path.exists(p) else hdri); m = n.new('ShaderNodeMapping'); c = n.new('ShaderNodeTexCoord')
        m.inputs['Rotation'].default_value[2] = turn; l.new(c.outputs['Generated'], m.inputs[0]); l.new(m.outputs[0], e.inputs[0]); l.new(e.outputs[0], bg.inputs[0])
    else: bg.inputs[0].default_value = (*color, 1)
    return w

# ---------------------------------------------------------------- materials
def lin(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)

def mat(name, color='#888888', rough=0.5, metal=0.0, coat=0.0, sheen=0.0, spec=0.5, bump=(), tint=None, streak=0.0, sub=0.0, rough_var=0.0):
    """A principled surface that is never perfectly even. bump: (scale, height, detail) layers in meters;
    tint: (second color, scale, amount); streak: brushed grain; rough_var: wear in the shine."""
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; n, l = t.nodes, t.links; b = n['Principled BSDF']; I = b.inputs
    I['Base Color'].default_value = (*lin(color), 1); I['Roughness'].default_value = rough; I['Metallic'].default_value = metal
    I['Coat Weight'].default_value = coat; I['Coat Roughness'].default_value = 0.06; I['Sheen Weight'].default_value = sheen; I['Specular IOR Level'].default_value = spec
    if sub: I['Subsurface Weight'].default_value = sub; I['Subsurface Radius'].default_value = (0.01, 0.006, 0.004); I['Subsurface Scale'].default_value = 1
    c = n.new('ShaderNodeTexCoord'); co = c.outputs['Object']
    def noise(scale, detail=6, src=co):
        x = n.new('ShaderNodeTexNoise'); x.inputs['Scale'].default_value = scale; x.inputs['Detail'].default_value = detail; l.new(src, x.inputs['Vector']); return x.outputs[0]
    if tint:
        x = n.new('ShaderNodeMix'); x.data_type = 'RGBA'; r = n.new('ShaderNodeMapRange'); r.inputs[1].default_value = 0.35; r.inputs[2].default_value = 0.7; r.inputs[4].default_value = tint[2]
        l.new(noise(tint[1], 8), r.inputs[0]); l.new(r.outputs[0], x.inputs[0]); x.inputs[6].default_value = (*lin(color), 1); x.inputs[7].default_value = (*lin(tint[0]), 1); l.new(x.outputs[2], I['Base Color'])
    src = None
    if streak:
        mp = n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (4, 4, 900); l.new(co, mp.inputs[0]); src = noise(1, 2, mp.outputs[0])
    if rough_var or streak:
        r = n.new('ShaderNodeMapRange'); v = rough_var or streak; r.inputs[3].default_value = max(0.02, rough - v); r.inputs[4].default_value = rough + v; l.new(src or noise(14, 8), r.inputs[0]); l.new(r.outputs[0], I['Roughness'])
    prev = None
    for sc, h, d in bump:
        u = n.new('ShaderNodeBump'); u.inputs['Distance'].default_value = h; u.inputs['Strength'].default_value = 1; l.new(noise(sc, d), u.inputs['Height'])
        if prev: l.new(prev, u.inputs['Normal'])
        prev = u.outputs[0]
    if prev: l.new(prev, I['Normal'])
    return m

def china(name, color='#f4ead8', through=0.4, rough=0.22, lamp=None):
    """Thin china or opal glass: glazed outside, and it glows when a light stands behind it. The quick
    engine draws light passing through as grain, so there it shines by itself: lamp=(place of the light
    in the object's own space, reach in meters, brightness as a function of the frame, color)."""
    m = mat(name, color, rough, coat=0.0 if QUICK else 0.7, rough_var=0.04); n, l = m.node_tree.nodes, m.node_tree.links; o = n['Material Output']; b = n['Principled BSDF']
    if QUICK:
        if lamp:
            at, reach, bright, hue = lamp; c = n.new('ShaderNodeTexCoord'); d = n.new('ShaderNodeVectorMath'); d.operation = 'DISTANCE'; d.inputs[1].default_value = at; l.new(c.outputs['Object'], d.inputs[0])
            r = n.new('ShaderNodeMapRange'); r.interpolation_type = 'SMOOTHSTEP'; k = n.new('ShaderNodeMath'); k.operation = 'MULTIPLY'; l.new(d.outputs['Value'], r.inputs[0]); l.new(r.outputs[0], k.inputs[0]); l.new(k.outputs[0], b.inputs['Emission Strength'])
            for i, v in zip((1, 2, 3, 4), (0.0, reach, 1.0, 0.25)): r.inputs[i].default_value = v
            b.inputs['Emission Color'].default_value = (*lin(hue), 1); bake(k.inputs[1], 'default_value', bright)
        return m
    t = n.new('ShaderNodeBsdfTranslucent'); t.inputs[0].default_value = (*lin(color), 1); x = n.new('ShaderNodeMixShader'); x.inputs[0].default_value = through
    l.new(b.outputs[0], x.inputs[1]); l.new(t.outputs[0], x.inputs[2]); l.new(x.outputs[0], o.inputs[0]); return m

def glow(name, color, strength):
    m = bpy.data.materials.new(name); m.use_nodes = True; I = m.node_tree.nodes['Principled BSDF'].inputs
    I['Base Color'].default_value = (*lin(color), 1); I['Emission Color'].default_value = (*lin(color), 1); I['Emission Strength'].default_value = strength; I['Roughness'].default_value = 0.3; return m

def screen_mat(name, image, strength=1.0, take=None):
    """The app's own picture, lit from behind, under a thin sheet of glass. take=(frames, first film
    frame) plays a recording instead: image is then its first file, numbered like 0001.png."""
    m = bpy.data.materials.new(name); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; I = n['Principled BSDF'].inputs
    t = n.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(asset(image)); t.interpolation = 'Cubic'; l.new(t.outputs[0], I['Emission Color'])
    if take:
        t.image.source = 'SEQUENCE'; u = t.image_user; first = int(''.join(c for c in os.path.splitext(os.path.basename(image))[0] if c.isdigit()) or 1)
        u.frame_duration, u.frame_start = take; u.frame_offset = first - 1; u.use_auto_refresh = True
    I['Emission Strength'].default_value = strength; I['Base Color'].default_value = (0.002, 0.002, 0.002, 1); I['Roughness'].default_value = 0.12; I['Specular IOR Level'].default_value = 0.35; return m

# ---------------------------------------------------------------- things
def link(o, m=None, smooth=None):
    if o.name not in bpy.context.scene.collection.objects: bpy.context.scene.collection.objects.link(o)
    if m: o.data.materials.append(m)
    if smooth is not None and o.type == 'MESH':
        for p in o.data.polygons: p.use_smooth = True
        o.data.set_sharp_from_angle(angle=math.radians(smooth))
    return o

def mesh(name, verts, faces, m=None, smooth=None):
    d = bpy.data.meshes.new(name); d.from_pydata(verts, [], faces); d.update(); d.validate(); return link(bpy.data.objects.new(name, d), m, smooth)

def bevel(o, w, seg=4):
    b = o.modifiers.new('bevel', 'BEVEL'); b.width = w; b.segments = seg; b.limit_method = 'ANGLE'; b.angle_limit = math.radians(40); b.harden_normals = False
    if o.type == 'MESH':
        for p in o.data.polygons: p.use_smooth = True
    return o

def box(name, size, loc=(0, 0, 0), m=None, bev=0.0, rot=(0, 0, 0)):
    x, y, z = (s / 2 for s in size); v = [(a * x, b * y, c * z) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)]
    o = mesh(name, v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], m); o.location = loc; o.rotation_euler = rot
    return bevel(o, bev) if bev else o

def lathe(name, profile, m=None, seg=128, smooth=35, loc=(0, 0, 0)):
    """Turn (radius, height) points round the upright axis, as a potter or a metal spinner would."""
    v, f, k = [], [], len(profile)
    for i in range(seg):
        a = 2 * math.pi * i / seg; v += [(r * math.cos(a), r * math.sin(a), z) for r, z in profile]
        j = (i + 1) % seg; f += [(i * k + q, j * k + q, j * k + q + 1, i * k + q + 1) for q in range(k - 1)]
    o = mesh(name, v, f, m)
    import bmesh; b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-6); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(o.data); b.free()
    o.location = loc; return link(o, None, smooth)

def tube(name, pts, radius, m=None, turns=12):
    """A cable or a branch through points; 'turns' sides round it. Its U direction runs along it in meters."""
    P = [Vector(p) for p in pts]; line = []
    for i in range(len(P) - 1):
        a, b, c, d = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
        for q in range(10): t = q / 10; line.append(0.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    line.append(P[-1]); v, f, uv, run, side = [], [], [], 0.0, None; r = radius if callable(radius) else (lambda t: radius)
    for i, p in enumerate(line):
        d = (line[min(i + 1, len(line) - 1)] - line[max(i - 1, 0)]).normalized(); side = (side - d * side.dot(d)).normalized() if side else d.orthogonal().normalized(); up = d.cross(side); run += (p - line[i - 1]).length if i else 0
        for k in range(turns): a = 2 * math.pi * k / turns; v.append(p + (side * math.cos(a) + up * math.sin(a)) * r(i / (len(line) - 1))); uv.append((run, k / turns))
    for i in range(len(line) - 1):
        for k in range(turns): j = (k + 1) % turns; f.append((i * turns + k, i * turns + j, (i + 1) * turns + j, (i + 1) * turns + k))
    o = mesh(name, v, f, m, 60); L = o.data.uv_layers.new()
    for q, l in zip(o.data.polygons, range(len(f))):
        for n, li in enumerate(q.loop_indices): vi = o.data.loops[li].vertex_index; u, w = uv[vi]; L.data[li].uv = (u, 1.0 if n in (1, 2) and w == 0 else w)
    return o

def outline(name, loops, depth, m=None, bev=0.0, seg=3):
    """Flat outlines (with holes) pulled into solid shapes standing in the XZ plane, facing -Y."""
    c = bpy.data.curves.new(name, 'CURVE'); c.dimensions = '2D'; c.fill_mode = 'BOTH'; c.extrude = depth / 2; c.bevel_depth = bev; c.bevel_resolution = seg
    for pts in loops:
        s = c.splines.new('POLY'); s.points.add(len(pts) - 1); s.use_cyclic_u = True
        for q, (x, y) in zip(s.points, pts): q.co = (x, y, 0, 1)
    o = link(bpy.data.objects.new(name, c), m); o.rotation_euler = (math.pi / 2, 0, 0); return o

def round_rect(w, h, r, n=10):
    p = []
    for cx, cy, a0 in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
        p += [(cx + r * math.cos(math.radians(a0 + 90 * i / n)), cy + r * math.sin(math.radians(a0 + 90 * i / n))) for i in range(n + 1)]
    return p

def display(image, width, frame_mat, strength=1.0, thick=0.012, edge=0.012, take=None):
    """A thin display standing upright, its screen the app's real picture at its own shape."""
    im = bpy.data.images.load(asset(image)); h = width * im.size[1] / im.size[0]; e = bpy.data.objects.new('display', None); link(e)
    b = outline('body', [round_rect(width + 2 * edge, h + 2 * edge, 0.016)], thick - 0.004, frame_mat, 0.002); b.parent = e
    g = outline('bezel', [round_rect(width + 2 * edge - 0.004, h + 2 * edge - 0.004, 0.014)], 0.0004, mat('bezel', '#050505', 0.08)); g.parent = e; g.location.y = -thick / 2 - 0.0003
    s = mesh('screen', [(-width / 2, 0, -h / 2), (width / 2, 0, -h / 2), (width / 2, 0, h / 2), (-width / 2, 0, h / 2)], [(0, 1, 2, 3)], screen_mat('scr', image, strength, take))
    uv = s.data.uv_layers.new(); 
    for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))): uv.data[i].uv = c
    s.parent = e; s.location.y = -thick / 2 - 0.0009; return e, h

def words(text, size, m, font=None, depth=0.02, bev=0.002, align='CENTER'):
    """Lettering as a real object standing in the XZ plane, facing -Y: cut, cast or lit like any other."""
    c = bpy.data.curves.new('words', 'FONT'); c.body = text; c.size = size; c.extrude = depth / 2; c.bevel_depth = bev; c.bevel_resolution = 3; c.align_x = align; c.align_y = 'CENTER'
    if font: c.font = bpy.data.fonts.load(font)
    o = link(bpy.data.objects.new('words', c), m); o.rotation_euler = (math.pi / 2, 0, 0); return o

def mark(file): return json.load(open(asset(file)))

def tell(name, **values):
    """Writes what a scene worked out (when things strike, how hard) to sound/<name>.json, for the score to read."""
    d = os.path.join(FILM, 'sound'); os.makedirs(d, exist_ok=True); json.dump(values, open(os.path.join(d, name + '.json'), 'w'), indent=1)
