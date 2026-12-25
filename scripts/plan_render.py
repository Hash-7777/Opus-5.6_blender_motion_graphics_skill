#!/usr/bin/env python3
# Copyright (c) 2026 Seif Hashish. MIT License.
"""Fits a film's render to the computer it is on, before the long render starts.

  cd <film folder>; python3 <skill>/scripts/plan_render.py lamp:120 courtyard:120 [--minutes 60] [--again]

Three frames of every shot are drawn lightly and twice as carefully and compared, so each shot gets the least
work whose picture looks the same. The result goes to out/fit.json, which bl_kit.py and
render_shot.sh read, and is printed as a table: samples, seconds a frame, minutes a shot, the whole
film, and the disk it needs. Shots already measured on this computer are not measured again unless
--again is given or their scene has changed.

--minutes N fits the render into N minutes. What is given up, in this order, and always said:
  1. the careful drawing of sparkling metal and water, down to 4 samples: they may flicker a little
  2. size, down to two thirds: the picture is drawn smaller and enlarged into the clip
If that is still not enough it says how long it really takes. It never drops a shot or a frame.

Works on macOS, Windows and Linux with Blender 5 and Python 3 alone. A computer whose graphics cannot
run the quick engine is found out here, and the shots are then measured with the ray engine instead.
"""
import argparse, glob, hashlib, json, os, platform, re, shutil, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))

def find_blender():
    tries = [os.environ.get('BLENDER'), shutil.which('blender'), '/Applications/Blender.app/Contents/MacOS/Blender', os.path.expanduser('~/Applications/Blender.app/Contents/MacOS/Blender')]
    tries += sorted(glob.glob('C:/Program Files/Blender Foundation/Blender */blender.exe'), reverse=True) + ['/snap/bin/blender', '/usr/bin/blender', '/var/lib/flatpak/exports/bin/org.blender.Blender']
    return next((t for t in tries if t and os.path.exists(t)), None)

def memory_gb():
    try:
        if platform.system() == 'Darwin': return int(subprocess.check_output(['sysctl', '-n', 'hw.memsize'])) / 2 ** 30
        if platform.system() == 'Windows':
            import ctypes
            class M(ctypes.Structure): _fields_ = [('n', ctypes.c_ulong), ('load', ctypes.c_ulong)] + [(k, ctypes.c_ulonglong) for k in 'abcdefg']
            m = M(); m.n = ctypes.sizeof(M); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)); return m.a / 2 ** 30
        return os.sysconf('SC_PAGE_SIZE') * os.sysconf('SC_PHYS_PAGES') / 2 ** 30
    except Exception: return 0

def at_once(engine):
    """How many frames may be drawn side by side here: two, where the graphics chip shares the computer's own memory and
    there is enough of it. Whether that is quicker is another matter: side_by_side() measures it. JOBS sets it by hand."""
    if os.environ.get('JOBS', 'auto') != 'auto': return int(os.environ['JOBS'])
    return 2 if engine == 'eevee' and platform.system() == 'Darwin' and platform.machine() == 'arm64' and memory_gb() >= 7.5 else 1

def side_by_side(blender, shots, known):
    """Two Blenders at once on the two longest shots, three frames each, thrown away. Returns the time a frame takes
    that way, as a share of one alone. Under 1 only when one Blender leaves the graphics chip waiting; heavy scenes at
    full size fill it by themselves, and then two hold each other up and finish later."""
    two = sorted(shots, key=lambda s: -seconds(known[s[0]], known[s[0]]['samples'], 1) * s[1])[:2]; two = two if len(two) == 2 else two * 2; one = sum(seconds(known[k], known[k]['samples'], 1) for k, _ in two) / 2; got = []
    with tempfile.TemporaryDirectory() as d:
        ps = [subprocess.Popen([blender, '-b', '--factory-startup', '--python', f'scenes/{k}.py', '--', 'frames', str(max(1, n // 2)), str(max(1, n // 2) + 2), '1'], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, errors='replace', env=dict(os.environ, KIT=os.path.join(HERE, '..', 'blender'), ENGINE='eevee', SPP=str(known[k]['samples']), OUT=os.path.join(d, str(i)))) for i, (k, n) in enumerate(two)]
        for p in ps: t = [float(x) for x in re.findall(r'^SHOT .*: ([\d.]+) s', p.communicate()[0], re.M)][1:]; got.append(sum(t) / len(t) if t else 9e9)          # the first frame also prepares the materials
    return sum(got) / 2 / 2 / one if one else 1.0

def stamp(name):
    """Changes when the scene, the kit or the shared moments change."""
    h = hashlib.sha1()
    for p in [f'scenes/{name}.py', 'timing.json'] + sorted(glob.glob(os.path.join(HERE, '..', 'blender', '*.py'))):
        if os.path.exists(p): h.update(open(p, 'rb').read())
    return h.hexdigest()[:12]

def measure(blender, name, frames, engine):
    at = sorted({max(1, round(frames * k)) for k in (0.15, 0.5, 0.88)}); env = dict(os.environ, KIT=os.path.join(HERE, '..', 'blender'), ENGINE=engine)
    r = subprocess.run([blender, '-b', '--factory-startup', '--python', f'scenes/{name}.py', '--', 'fit', ','.join(map(str, at))], capture_output=True, text=True, env=env, errors='replace')
    line = next((l for l in r.stdout.splitlines() if l.startswith('FIT ')), None)
    if line: return json.loads(line[4:]), ''
    return None, '\n'.join([l for l in (r.stdout + r.stderr).splitlines() if 'rror' in l or 'nable' in l or 'nsupported' in l][-4:])

def seconds(f, samples, scale): return f['fixed'] * (0.5 + 0.5 * scale ** 2) + f['each'] * samples * scale ** 2      # the pixels are the work; about half of the rest is saving the picture

def careful(f, n):
    """The stretches of a shot that need the careful drawing: from the last frame that did not to the next one that does not."""
    pts = sorted((int(k), v > f['limit']) for k, v in f['gaps'].items()); out = []
    for i, (at, bad) in enumerate(pts):
        if bad: out.append([pts[i - 1][0] + 1 if i else 1, pts[i + 1][0] - 1 if i + 1 < len(pts) else n])
    return out

def minutes(f, n):
    hard = len({q for a, b in f['careful'] for q in range(a, b + 1)}) if f['samples'] > f['light'] else 0
    return (seconds(f, f['samples'], f['scale']) * hard + seconds(f, min(f['light'], f['samples']), f['scale']) * (n - hard)) / 60

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument('shots', nargs='+', help='name:frames'); ap.add_argument('--minutes', type=float); ap.add_argument('--again', action='store_true'); a = ap.parse_args()
    blender = find_blender()
    if not blender: sys.exit('Blender was not found: install it from blender.org, or set BLENDER to the program')
    shots = [(s.split(':')[0], int(s.split(':')[1])) for s in a.shots]; os.makedirs('out', exist_ok=True); path = 'out/fit.json'; size = os.environ.get('RES', '1920x1080'); here = f'{platform.node()} {platform.machine()}'
    try: old = json.load(open(path)); known = {} if a.again or old.get('computer') != here or old.get('size') != size else old['shots']
    except (OSError, ValueError, KeyError): known = {}
    begun = {k: known[k]['scale'] for k, _ in shots if k in known and glob.glob(f'frames/{k}/0*.png')}      # a shot already begun keeps its size
    done = [k for k, _ in shots if os.path.exists(f'clips/{k}.mov')]; shots = [q for q in shots if q[0] not in done]
    if done: print('finished already: ' + ', '.join(done))
    if not shots: return
    want = os.environ.get('ENGINE', 'eevee'); print(f'{platform.system()} {platform.machine()}, {os.cpu_count()} cores, {memory_gb():.0f} GB of memory, {shutil.disk_usage(".").free / 1e9:.0f} GB free', flush=True)
    for name, n in shots:
        if not os.path.exists(f'scenes/{name}.py'): sys.exit(f'no scenes/{name}.py here')
        mark = stamp(name); f = known.get(name)
        if f and f.get('stamp') == mark and f.get('engine') == want: continue
        print(f'measuring {name} ...', end=' ', flush=True); f, why = measure(blender, name, n, want)
        if not f and want == 'eevee': print('the quick engine does not run here, trying the ray engine ...', end=' ', flush=True); f, why2 = measure(blender, name, n, 'cycles'); want = 'cycles' if f else want; why += '\n' + why2
        if not f: sys.exit(f'\n{name} could not be drawn:\n{why}')
        f['stamp'], f['clean'], f['scale'] = mark, f['samples'], 1.0; known[name] = f; print(f"{f['clean']} samples", flush=True)
        json.dump({'computer': here, 'engine': want, 'size': size, 'jobs': 1, 'shots': known}, open(path, 'w'), indent=1)      # kept as it goes: stopping loses nothing
    jobs, gain = 1, 1.0
    def total(): return sum(minutes(known[k], n) for k, n in shots) * gain
    for k, n in shots: known[k].update(samples=known[k]['clean'], scale=begun.get(k, 1.0), careful=careful(known[k], n))
    if at_once(want) > 1:
        if os.environ.get('JOBS', 'auto') != 'auto': jobs = at_once(want)
        elif total() > 20:          # worth a minute of measuring
            print('two frames at once? ...', end=' ', flush=True); share = side_by_side(blender, shots, known); jobs, gain = (2, share) if share < .93 else (1, 1.0); print(f'{share:.0%} of the time of one alone: ' + ('two' if jobs > 1 else 'one at a time'))
    given = []; full = total()
    if a.minutes and total() > a.minutes:
        floor = 4 if want == 'eevee' else 16; need = max(known[k]['samples'] for k, _ in shots)
        while total() > a.minutes and need > floor:
            need -= 1
            for k, _ in shots: known[k]['samples'] = min(known[k]['samples'], need)
        given.append(f'at most {need} samples')
        for scale in (0.9, 0.8, 0.75, 2 / 3):
            if total() <= a.minutes: break
            for k, _ in shots: known[k]['scale'] = begun.get(k, round(scale, 3))
            if len(given) > 1: given.pop()
            given.append(f'drawn at {scale:.0%} of the size and enlarged')
    json.dump({'computer': here, 'engine': want, 'size': size, 'jobs': jobs, 'shots': known}, open(path, 'w'), indent=1)
    print(f'\n{"shot":14}{"frames":>7}{"samples":>9}{"size":>7}{"s a frame":>11}{"minutes":>9}')
    for k, n in shots: f = known[k]; m = minutes(f, n) * gain; how = f['samples'] if f['samples'] <= f['light'] or f['careful'] == [[1, n]] else f"{f['light']}-{f['samples']}"; print(f'{k:14}{n:7}{how:>9}{f["scale"]:7.0%}{m * 60 / n:11.1f}{m:9.1f}')
    w, h = known[shots[0][0]]['size']; print(f'{"whole film":14}{sum(n for _, n in shots):7}{"":27}{total():9.1f}'); print(f'disk: about {max(n for _, n in shots) * w * h * 1.6 / 1e9 + sum(n for _, n in shots) * 7.5e6 / 30 / 1e9:.1f} GB at the fullest, one shot at a time (CLIP=1)')
    if given: print('given up for time (clean would take %.3g minutes): %s' % (full, '; '.join(given)))
    if a.minutes and total() > a.minutes: print(f'this computer needs {total():.3g} minutes, not {a.minutes:.3g}: the render can be stopped and started again at any time, so let it run while the computer is free')
    if jobs > 1: print(f'{jobs} frames at once')
    if want == 'cycles': print('the ray engine is in use: render with ENGINE=cycles')

if __name__ == '__main__': main()
