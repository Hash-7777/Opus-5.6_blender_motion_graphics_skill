#!/usr/bin/env python3
# Copyright (c) 2026 Seif Hashish. MIT License.
"""Draws a whole film of Blender shots, joins it with its sound and looks for faults.

  cd <film folder>
  python3 <skill>/scripts/render_film.py draft [shots ...]   (named shots anew) every picture of the film, moving, in a minute or two: Blender hands
                                                             each scene over once, a hidden browser draws it (browser/). Light,
                                                             shadow, color, painted patterns and movement are true; fire, smoke,
                                                             relief and the lens's blur are missing. Judge the story, the cuts
                                                             and every movement here
  python3 <skill>/scripts/render_film.py glance              the whole film tiny, joined with its sound: every fourth
                                                             picture first, for the story and the rhythm, then every second
  python3 <skill>/scripts/render_film.py small [shots ...]   the whole film small: every other picture first, so the
                                                             movement can be judged at once, then the ones between
  python3 <skill>/scripts/render_film.py full                the whole film at full size
  python3 <skill>/scripts/render_film.py join draft|glance|small|full  pictures and sound/film.wav into out/<size>/film.mov
  python3 <skill>/scripts/render_film.py check draft|small|full  missing pictures, single faulty pictures, bad log lines
  python3 <skill>/scripts/render_film.py sheet small|full    two moments of every shot on a few pages, to look through;
                                                             with full also pieces of the edges at their true size
  python3 <skill>/scripts/render_film.py redraw full coin:41,42 mark:7      draws only these pictures again

It reads cut.json (scripts/film_clock.py writes it) and draws scenes/<shot>.py into frames/<size>/<shot>/.
Stop it with Ctrl-C and start it again at any time: a picture that is on the disk is never drawn twice.

Before the long part of a full render it draws the first, middle and last picture of every shot. They belong to
the film, so nothing is wasted, and they tell it three things: whether a shot runs out of memory for its shadows
(it then gets more and those pictures are drawn again), how long the film will take, and whether two
pictures side by side are really quicker here than one after the other. Tell the person the time it prints.
A shot can run out in its middle too, where those three do not see it: when all is drawn, the pictures whose log
says so, and only they, are drawn again with more.

  RES=2560x1440   another full size than cut.json's       SPP=8     samples a pixel, or 'auto' after scripts/plan_render.py
  LANES=1         one picture at a time; without it the script measures and chooses
  GPU_MAX=90      the graphics chip works at most nine tenths of the time and rests longer when a Mac says it is hot:
                  for a render through the night. The time grows with it
render.json, if there is one, sets single shots: {"glass": {"spp": 32}, "hall": {"pool": 1024}, "fire": {"engine": "cycles"}}
"*" sets all of them: {"*": {"engine": "cycles", "rays": "real"}, "blast": {"rays": "fire"}}. rays is a tested set for a film whose every picture is
ray traced on a small computer: real, water (many clear skins), fire, smoke, flat (clay, heat). Put quick() before go() in the scenes. references/realism.md
"engine": "browser" is for the shots made of lines (LOOK=lines or print in the scene): sharper there than in Blender, and twenty times quicker
look.txt, if there is one, is laid over the pictures when they are joined: its first line is an ffmpeg filter in full
color ({w} and {h} stand for the size), its second, if any, comes last (film grain belongs there)
"""
import glob, json, os, re, signal, subprocess, sys, threading, time
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from plan_render import find_blender, at_once
BAD = re.compile(r'^Traceback|^Error|Error: |Shadow buffer full', re.M); POOLS = 'frames/full/pools.json'; FULL = 'Shadow buffer full'; running = set(); lock = threading.Lock(); stop = threading.Event()

RAYS = dict(real=dict(SPP='11', NOISE='.11', VSTEP='5', VMAX='100'), water=dict(SPP='11', NOISE='.11', BOUNCES='10', THROUGH='8'), fire=dict(SPP='10', NOISE='.13', VSTEP='5', VMAX='100'), smoke=dict(SPP='10', NOISE='.14', VSTEP='6', VMAX='80'), flat=dict(SPP='14', NOISE='.05'))
def cut(): return json.load(open('cut.json'))
def shape(size):
    """The size of the pictures: what cut.json asks for (Clock(size='1080x1920') for a phone), or RES; small and glance keep its shape."""
    if size == 'full' or (size == 'glance' and 'RES' in os.environ): return os.environ.get('RES') or cut().get('size', '1920x1080')
    w, h = map(int, cut().get('size', '1920x1080').split('x')); k = {'small': 640, 'draft': 1280}.get(size, 480) / max(w, h); return f'{round(w * k / 2) * 2}x{round(h * k / 2) * 2}'
def have(size, name): return {int(f[:5]) for f in os.listdir(f'frames/{size}/{name}') if re.fullmatch(r'\d{5}\.png', f)} if os.path.isdir(f'frames/{size}/{name}') else set()
def total_have(size, shots, step=1): return sum(len(have(size, n) & set(range(1, f + 1, step))) for n, f in shots)
def settings(name):
    own = json.load(open('render.json')) if os.path.exists('render.json') else {}; own = {**own.get('*', {}), **own.get(name, {})}; found = json.load(open(POOLS)).get(name, 512) if os.path.exists(POOLS) else 512
    return {**own, 'pool': max(own.get('pool', 512), found)}
def more(pool): return next((p for p in (512, 1024, 1536, 2048) if p > pool), None)          # the sizes Blender knows
def give(name, pool): p = json.load(open(POOLS)) if os.path.exists(POOLS) else {}; p[name] = pool; json.dump(p, open(POOLS, 'w'))
def starved(text):
    """The pictures drawn while the memory for shadows was full: the warnings stand above the line of their picture."""
    out, hit = [], False
    for l in text.splitlines():
        m = re.match(r'SHOT .* frame (\d+):', l); hit = hit or FULL in l
        if m: out += [int(m.group(1))] * hit; hit = False
    return sorted(set(out))

def draw(size, name, first, last, step, tag=''):
    """One Blender for a row of pictures of one shot. Returns the text it printed."""
    if stop.is_set(): return ''
    own = settings(name)
    if size == 'draft' or own.get('engine') == 'browser': return hand(size, name, first, last, step, tag)
    d = f'frames/{size}/{name}'; os.makedirs(d, exist_ok=True); os.makedirs(f'frames/{size}/log', exist_ok=True); log = f'frames/{size}/log/{name}{tag}.log'
    env = dict(os.environ, KIT=os.path.join(HERE, '..', 'blender'), SKILL=os.path.join(HERE, '..'), ENGINE=str(own.get('engine', os.environ.get('ENGINE', 'eevee'))), RES=shape(size), POOL=str(own.get('pool', 512)), OUT=d); rays = RAYS.get(own.get('rays'), {}); env.update({k: os.environ.get(k, v) for k, v in rays.items()}); env['SPP'] = os.environ.get('SPP', '3') if size == 'glance' else str(own.get('spp', os.environ.get('SPP', rays.get('SPP', '8'))))
    cmd = [find_blender(), '-b', '--factory-startup', '--python', f'scenes/{name}.py', '--', 'frames', str(first), str(last), str(step)]
    with open(log, 'w') as f:
        p = subprocess.Popen(cmd if os.name == 'nt' else ['nice', '-n', '5'] + cmd, stdout=f, stderr=subprocess.STDOUT, env=env)
        with lock: running.add(p)
        p.wait()
        with lock: running.discard(p)
    return open(log, errors='replace').read()
def hand(size, name, first, last, step, tag=''):
    """The same for the browser: Blender hands the shot over, the browser draws what is missing of it."""
    import tempfile; sys.path.insert(0, os.path.join(HERE, '..', 'browser')); from shoot import shoot
    d = f'frames/{size}/{name}'; os.makedirs(f'frames/{size}/log', exist_ok=True); log = f'frames/{size}/log/{name}{tag}.log'; left = [f for f in range(first, last + 1, step) if f not in have(size, name)]; out = []
    if not left: return ''
    with tempfile.TemporaryDirectory(prefix='hand-') as t:
        p = subprocess.Popen([find_blender(), '-b', '--factory-startup', '--python', f'scenes/{name}.py', '--', 'frames', str(left[0]), str(left[-1]), str(step)], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors='replace', env=dict(os.environ, KIT=os.path.join(HERE, '..', 'blender'), SKILL=os.path.join(HERE, '..'), RES=shape(size), HANDOVER=t))
        with lock: running.add(p)
        out.append(p.communicate()[0])
        with lock: running.discard(p)
        if os.path.exists(f'{t}/scene.json') and not stop.is_set():
            w, h = shape(size).split('x'); look = (re.findall(r'^LOOK (\w+)', out[0], re.M) or ['draft'])[-1]
            def say(m): m = m.strip(); g = re.match(r'DREW (\d+) ([\d.]+)', m); out.append(f'SHOT {name} frame {g[1]}: {g[2]} s' if g else ('Error: ' if m.startswith(('!', 'page: ')) and 'rror' in m else '') + m)
            shoot(t, d, f'w={w}&h={h}&look={look}&frames=' + ','.join(map(str, left)), say=say)
    text = '\n'.join(out); open(log, 'w').write(text); return text
def took(text): t = [float(x) for x in re.findall(r'^SHOT .*: ([\d.]+) s', text, re.M)]; return t[1:] or t          # the first one also prepares the materials

def bar(done, whole, t0, before, note=''):
    made = done - before; left = '...'
    if made > 12: s = (whole - done) * (time.time() - t0) / made / 60; left = f'{int(s // 60)} h {int(s % 60)} min left'
    print(f"\r\033[K [{'#' * (done * 16 // max(1, whole)):16}] {done * 100 // max(1, whole)}%  {done}/{whole}  {left}{note}", end='', flush=True)

def work(size, jobs, shots, lanes, step=1):
    """Jobs in order, 'lanes' of them at a time, with one line that says how far it is."""
    todo = list(jobs); whole = sum(len(range(1, f + 1, step)) for _, f in shots); before = total_have(size, shots, step); t0 = time.time()
    def lane():
        while not stop.is_set():
            with lock:
                if not todo: return
                j = todo.pop(0)
            draw(size, *j)
    ts = [threading.Thread(target=lane, daemon=True) for _ in range(lanes)]; [t.start() for t in ts]
    while any(t.is_alive() for t in ts): bar(total_have(size, shots, step), whole, t0, before); time.sleep(3)
    bar(total_have(size, shots, step), whole, t0, before); print()

def faults(size):
    bad = []
    for log in sorted(glob.glob(f'frames/{size}/log/*.log')):
        text = open(log, errors='replace').read(); hit = BAD.search(text.replace(FULL, '').replace('Error: ,', '')); dry = starved(text)
        if dry: bad.append(f"{os.path.basename(log)[:-4]}: the memory for shadows was full in {len(dry)} pictures, {dry[0]} to {dry[-1]}: look for stripes or light on the walls; then a larger \"pool\" in render.json (2048 at most) or fewer lamps with shadows, and redraw them")
        if hit: bad.append(f'{os.path.basename(log)[:-4]}: {hit.group(0).strip()} (frames/{size}/log)')
    return bad

def glance():
    """Twice over the film: a few pictures a second at once, then as many again between them. After each the film is joined."""
    shots = [(s['name'], s['frames']) for s in cut()['shots']]; lanes = int(os.environ.get('LANES') or at_once('eevee'))
    for step, what in ((4, 'every fourth picture'), (2, 'every second picture')):
        print(what); lack = lambda: [(n, f) for n, f in sorted(shots, key=lambda s: -s[1]) if set(range(1, f + 1, step)) - have('glance', n)]
        work('glance', [(n, 1, f, step) for n, f in lack()], shots, lanes, step)
        if stop.is_set(): return
        if lack(): sys.exit(f'could not be drawn: {", ".join(n for n, _ in lack())} (frames/glance/log)')
        join('glance')

def draft(names):
    """One shot after the other: the hand-over is Blender's work, the drawing the browser's, and each fills the computer for a moment."""
    from importlib import import_module; sys.path.insert(0, os.path.join(HERE, '..', 'browser'))
    if not import_module('shoot').find(): sys.exit('the draft needs a browser of the Chromium family (or BROWSER=/path/to/it); without one: render_film.py glance')
    shots = [(s['name'], s['frames']) for s in cut()['shots'] if not names or s['name'] in names]
    if names: [os.remove(f'frames/draft/{n}/{k:05d}.png') for n, _ in shots for k in have('draft', n)]          # named shots are drawn anew: their scenes have changed
    work('draft', [(n, 1, f, 1) for n, f in shots if len(have('draft', n) & set(range(1, f + 1))) < f], shots, 1)
    lack = [n for n, f in shots if set(range(1, f + 1)) - have('draft', n)]
    if stop.is_set(): return
    if lack: sys.exit(f'could not be drawn: {", ".join(lack)} (frames/draft/log)')
    for n, _ in shots: [print(f'{n}: {m}') for m in re.findall(r'; ((?:not shown|stands still in the draft): .*)', open(f'frames/draft/log/{n}.log', errors='replace').read())] if os.path.exists(f'frames/draft/log/{n}.log') else None
    if not names: join('draft')

def small(names):
    shots = [(s['name'], s['frames']) for s in cut()['shots'] if not names or s['name'] in names]; order = sorted(shots, key=lambda s: -s[1]); lanes = int(os.environ.get('LANES') or at_once('eevee'))
    for first, what in ((1, 'every other picture'), (2, 'the ones between')):
        jobs = [(n, first, f, 2, f'-{first}') for n, f in order if set(range(first, f + 1, 2)) - have('small', n)]
        if jobs: print(what); work('small', jobs, shots, lanes)
        if stop.is_set(): return
        if first == 1: print('the movement can be judged now: render_film.py join small')
    check('small', names)

def full():
    shots = [(s['name'], s['frames']) for s in cut()['shots']]; free = __import__('shutil').disk_usage('.').free / 1e9; w, h = map(int, shape('full').split('x')); need = sum(f for _, f in shots) * w * h * 1.15 / 1e9
    print(f'{sum(f for _, f in shots)} pictures, about {need:.0f} GB on the disk while it runs, {free:.0f} GB free')
    if free < need * (1 - total_have('full', shots) / sum(f for _, f in shots)) + 2: sys.exit('not enough room: free some first, or draw it shot by shot with CLIP=1 scripts/render_shot.sh')
    os.makedirs('frames/full', exist_ok=True); cost = {}
    try: cost = json.load(open('frames/full/cost.json'))
    except (OSError, ValueError): pass
    print('three pictures of every shot first')
    for i, (n, f) in enumerate(shots):
        if n in cost: continue
        pool = settings(n)['pool']
        while not stop.is_set():
            give(n, pool); step = max(1, (f - 1) // 2); new = set(range(1, f + 1, step)) - have('full', n); text = draw('full', n, 1, f, step, '-first')
            if stop.is_set(): return          # a picture cut off by a stop is not a fault
            if 'Traceback' in text or not new <= have('full', n): sys.exit(f'\n{n} could not be drawn: frames/full/log/{n}-first.log')
            if FULL not in text or not more(pool): break
            pool = more(pool); [os.remove(f'frames/full/{n}/{k:05d}.png') for k in new]          # light may have come through a wall in these
        if stop.is_set(): return
        t = took(text); cost[n] = round(sum(t) / len(t), 2) if t else 0; json.dump(cost, open('frames/full/cost.json', 'w'), indent=1); print(f'\r\033[K  {i + 1}/{len(shots)}  {n}: {cost[n]:.1f} s a picture' + (f', shadow memory {pool}' if pool > 512 else ''), end='', flush=True)
    print(); left = [(n, f - len(have('full', n))) for n, f in shots]; alone = sum(cost[n] * k for n, k in left) * 100 / float(os.environ.get('GPU_MAX', 100)); lanes = int(os.environ.get('LANES', 0)); gain = 1.0
    if not lanes:
        lanes = 1
        if at_once('eevee') > 1 and alone > 1200:          # worth a minute of measuring: two Blenders on the longest shots, two pictures each
            two = sorted((q for q in left if q[1] > 40), key=lambda q: -q[1] * cost[q[0]])[:2]; out = {}
            if len(two) == 2:
                def one(n): f = dict(shots)[n]; a = next(k for k in range(2, f) if not {k, k + 1, k + 2} & have('full', n)); t0 = time.time(); out[n] = took(draw('full', n, a, a + 2, 1, '-two'))
                ts = [threading.Thread(target=one, args=(n,)) for n, _ in two]; [t.start() for t in ts]; [t.join() for t in ts]
                if all(out.values()): each = sum(sum(v) / len(v) for v in out.values()) / 2; one_ = sum(cost[n] for n, _ in two) / 2; gain = each / 2 / one_; lanes = 2 if gain < .93 else 1; print(f'one alone {one_:.1f} s a picture, two side by side {each:.1f} s each: drawing {"two at a time" if lanes == 2 else "one at a time"}')
    if stop.is_set(): return
    print(f'about {alone * (gain if lanes > 1 else 1) / 3600:.1f} hours for {sum(k for _, k in left)} pictures', flush=True)
    work('full', [(n, 1, f, 1) for n, f in sorted(shots, key=lambda s: -s[1]) if len(have('full', n)) < f], shots, lanes)
    if not stop.is_set(): mend(shots)
    if not stop.is_set(): check('full')

def mend(shots):
    """Draws the pictures again that ran out of memory for their shadows, and nothing else."""
    for n, _ in shots:
        log = f'frames/full/log/{n}.log'; dry = starved(open(log, errors='replace').read()) if os.path.exists(log) else []
        while dry and more(settings(n)['pool']) and not stop.is_set():
            give(n, more(settings(n)['pool'])); print(f"{n}: the memory for shadows was full in {len(dry)} pictures; drawing them again with {settings(n)['pool']} MB", flush=True); [os.remove(p) for p in (f'frames/full/{n}/{k:05d}.png' for k in dry) if os.path.exists(p)]; dry = starved(draw('full', n, dry[0], dry[-1], 1))

def lone(size, name, frames):
    """Pictures unlike what stands before and after them while those two agree: one or two faulty pictures in a row, never a movement."""
    import numpy as np; from PIL import Image
    def gray(k):
        p = f'frames/{size}/{name}/{k:05d}.png'
        if not os.path.exists(p): return None, 0
        try: im = Image.open(p).convert('L')
        except (OSError, SyntaxError): return None, -1          # half a file
        y = np.asarray(im.resize((960, 540), Image.BOX) if im.width > 960 else im, np.float32); return np.asarray(im.resize((160, 90)), np.float32), float(np.percentile(np.abs(4 * y[1:-1, 1:-1] - y[:-2, 1:-1] - y[2:, 1:-1] - y[1:-1, :-2] - y[1:-1, 2:]), 60))
    with ThreadPoolExecutor(4) as many: A, G = zip(*many.map(gray, range(1, frames + 1)))
    out = {i + 1 for i, g in enumerate(G) if g < 0}
    for i, g in enumerate(G):          # grain the noise cleaner left in one picture and not in its neighbors
        near = [q for q in G[max(0, i - 3):i] + G[i + 1:i + 4] if q > 0]
        if len(near) > 2 and g > 2.2 * float(np.median(near)) + 1: out.add(i + 1)
    for w in (1, 2):
        for i in range(1, len(A) - w):
            a, b, c = A[i - 1], A[i], A[i + w]
            if a is None or b is None or c is None: continue
            far = min(np.abs(a - b).mean(), np.abs(b - c).mean())
            if far > 1.0 and far > 2.5 * np.abs(a - c).mean(): out.update(range(i + 1, i + 1 + w))
    return sorted(out)
def check(size, names=()):
    """Returns 0 when all is well, 1 when pictures are missing, 2 when all are there and some, or a log, want looking at."""
    shots = [(s['name'], s['frames']) for s in cut()['shots'] if not names or s['name'] in names]; bad = 0
    for n, f in shots:
        miss = sorted(set(range(1, f + 1)) - have(size, n)); odd = lone(size, n, f)
        if miss: bad = 1; print(f'{n}: pictures missing: {len(miss)}, the first is {miss[0]}')
        if odd: bad = bad or 2; print(f'{n}: look at {",".join(map(str, odd))}, unlike the pictures round them; if they are faulty: render_film.py redraw {size} {n}:{",".join(map(str, odd))}')
    for b in faults(size): bad = bad or 2; print('log  ' + b)          # every picture may still be there: drawing again would change nothing
    print(('every picture is there and none stands out', 'pictures are missing', 'every picture is there; look at what is named above')[bad]); return bad

def join(size):
    c = cut(); L, held = [], 0; os.makedirs(f'out/{size}', exist_ok=True)
    for s in c['shots']:
        got = have(size, s['name'])
        if not got: sys.exit(f"{s['name']} has no pictures yet")
        last = min(got)          # a picture not drawn yet is replaced by the one before it
        for k in range(1, s['frames'] + 1):
            if k in got: last = k
            else: held += 1
            L.append(os.path.abspath(f"frames/{size}/{s['name']}/{last:05d}.png").replace('\\', '/'))
    if held and size == 'full': sys.exit(f'pictures missing: {held}; draw them first')
    lst = f'out/{size}/list.txt'; open(lst, 'w', encoding='utf-8').write(''.join("file '%s'\nduration %.7f\n" % (p.replace("'", "'\\''"), 1 / c['fps']) for p in L)); out = f'out/{size}/film.mov'; sound = ['-i', 'sound/film.wav'] if os.path.exists('sound/film.wav') else []
    look = [x.strip() for x in open('look.txt', encoding='utf-8') if x.strip() and not x.startswith('#')] if os.path.exists('look.txt') else []; head = open(L[0], 'rb').read(24); wh = int.from_bytes(head[16:20], 'big'), int.from_bytes(head[20:24], 'big')
    look = [x.replace('{w}', str(wh[0])).replace('{h}', str(wh[1])) for x in look]; chain = ','.join((['format=gbrp', look[0]] if look else []) + ['scale=out_color_matrix=bt709:out_range=tv'] + (['format=yuv420p', look[1]] if len(look) > 1 else []))          # what the lens and the sensor would have done, once, on the finished pictures
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, *sound, '-map', '0:v', *(['-map', '1:a', '-c:a', 'aac', '-b:a', '256k', '-shortest'] if sound else []), '-r', str(c['fps']), '-frames:v', str(len(L)), '-c:v', 'libx264', '-preset', 'medium', '-crf', os.environ.get('CRF', '14' if size == 'full' else '16'), '-pix_fmt', 'yuv420p', '-tag:v', 'avc1', '-vf', chain, '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-movflags', '+faststart', out], check=True)
    print(f'{out}: {len(L)} pictures' + (f', {held} not drawn and held' if held else '') + ('' if sound else ', no sound yet (sound/film.wav)'))

def sheet(size):
    """Pages for the eye. Fine faults (stripes, dots, broken edges) are lost in a small picture, so the full film also gives pieces as they are."""
    from PIL import Image, ImageDraw
    c = cut(); os.makedirs(f'out/{size}', exist_ok=True)
    def tile(j):
        s, q, side = j; k = min(sorted(have(size, s['name'])) or [0], key=lambda k: abs(k - max(1, s['frames'] * q))); t = s['start'] + k / c['fps']; m = Image.new('RGB', (480, 270), (60, 0, 0)); note = 'not drawn'
        if k:
            p = Image.open(f"frames/{size}/{s['name']}/{k:05d}.png").convert('RGB'); w, h = p.size; note = f'{k}  {int(t // 60)}:{t % 60:04.1f}' + ('' if side is None else ('  left', '  right')[side]); m = p.resize((480, 270), Image.BOX) if side is None else p.crop((side * (w - 480), (h - 270) // 2, side * (w - 480) + 480, (h + 270) // 2))
        ImageDraw.Draw(m).text((6, 4), f"{s['name']} {note}", fill=(255, 220, 0)); return m
    for what, jobs in (('sheet', [(s, q, None) for s in c['shots'] for q in (.22, .80)]), ('close', [(s, .5, side) for s in c['shots'] for side in (0, 1)] if size == 'full' else [])):
        with ThreadPoolExecutor(4) as many: M = list(many.map(tile, jobs))
        for i in range(0, len(M), 28):
            part = M[i:i + 28]; o = Image.new('RGB', (4 * 480, (len(part) + 3) // 4 * 270)); [o.paste(m, (n % 4 * 480, n // 4 * 270)) for n, m in enumerate(part)]; p = f'out/{size}/{what}-{i // 28 + 1}.png'; o.save(p); print(p)

def redraw(size, which):
    for w in which:
        n, ks = w.split(':')
        for k in map(int, ks.split(',')):
            p = f'frames/{size}/{n}/{k:05d}.png'; os.path.exists(p) and os.remove(p); text = draw(size, n, k, k, 1, '-again'); print(f'{n} {k}: ' + ('drawn' if os.path.exists(p) else 'FAILED') + (', shadow memory still full: raise "pool" in render.json' if FULL in text else ''))

def halt(*_):
    stop.set()
    with lock: [p.terminate() for p in running]          # only the Blenders this script started
def main():
    if len(sys.argv) < 2 or sys.argv[1] not in ('draft', 'glance', 'small', 'full', 'join', 'check', 'sheet', 'redraw'): sys.exit(__doc__)
    if not os.path.exists('cut.json'): sys.exit('no cut.json here: run cut.py first (scripts/film_clock.py)')
    verb, rest = sys.argv[1], sys.argv[2:]
    if verb == 'check': sys.exit(check(rest[0] if rest else 'small'))
    if verb == 'join': return join(rest[0] if rest else 'small')
    if verb == 'sheet': return sheet(rest[0] if rest else 'small')
    if not find_blender(): sys.exit('Blender was not found: install it from blender.org, or set BLENDER to the program')
    signal.signal(signal.SIGINT, halt); signal.signal(signal.SIGTERM, halt)
    awake = subprocess.Popen(['caffeinate', '-i', '-w', str(os.getpid())]) if sys.platform == 'darwin' else None          # the computer stays awake only as long as this runs
    if verb == 'redraw': redraw(rest[0], rest[1:])
    elif verb == 'glance': glance()
    elif verb == 'draft': draft(rest)
    elif verb == 'small': small(rest)
    else: full()
    if stop.is_set(): print('stopped; the same command goes on from here'); sys.exit(130)          # not a success: a script that calls this must stop too
    print('done')

if __name__ == '__main__': main()
