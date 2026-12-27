#!/usr/bin/env python3
# Copyright (c) 2026 Seif Hashish. MIT License.
"""Is this computer ready to make a film? Looks, changes nothing, and says exactly what to install.

  python3 scripts/doctor.py            the list, and the command for whatever is missing
  python3 scripts/doctor.py --draw     also draws one small picture with Blender, to be sure (about ten seconds)
  python3 scripts/doctor.py --json     the same for a program

Exit code 0: films can be made. 1: something needed is missing. Voices are optional: a film can be words and music only.
Ask the person before installing anything: say what it is, who makes it and how big it is.
"""
import glob, json, os, platform, re, shutil, subprocess, sys, tempfile, time

HERE = os.path.dirname(os.path.abspath(__file__)); OS = {'Darwin': 'mac', 'Linux': 'linux', 'Windows': 'windows'}.get(platform.system(), 'linux')
HOW = {
    'ffmpeg': dict(mac='brew install ffmpeg', linux='sudo apt install ffmpeg', windows='winget install Gyan.FFmpeg'),
    'blender': dict(mac='brew install --cask blender        (or blender.org/download, about 1 GB on disk)', linux='sudo snap install blender --classic        (or blender.org/download)', windows='winget install BlenderFoundation.Blender        (or blender.org/download)'),
    'python': dict(mac='python3 -m pip install numpy scipy pillow', linux='python3 -m pip install numpy scipy pillow', windows='python -m pip install numpy scipy pillow'),
}


def run(cmd, **k):
    try: return subprocess.run(cmd, capture_output=True, text=True, timeout=90, **k)
    except (OSError, subprocess.TimeoutExpired): return None


def blender():
    spots = [os.environ.get('BLENDER'), shutil.which('blender'), '/Applications/Blender.app/Contents/MacOS/Blender', '/snap/bin/blender'] + sorted(glob.glob('C:/Program Files/Blender Foundation/Blender */blender.exe'), reverse=True)
    for p in spots:
        if p and os.path.exists(p): r = run([p, '--version']); m = r and re.search(r'Blender (\d+)\.(\d+)', r.stdout); return p, (int(m[1]), int(m[2])) if m else None
    return None, None


def memory():
    try:
        if OS == 'mac': return int(run(['sysctl', '-n', 'hw.memsize']).stdout) / 2 ** 30
        if OS == 'linux': return os.sysconf('SC_PAGE_SIZE') * os.sysconf('SC_PHYS_PAGES') / 2 ** 30
    except (AttributeError, ValueError): pass
    return None


def main():
    rows = []; add = lambda name, state, text, fix='': rows.append(dict(name=name, state=state, text=text, fix=fix))
    v = sys.version_info; add('Python', 'ok' if v >= (3, 9) else 'missing', f'{v.major}.{v.minor}', '' if v >= (3, 9) else 'Python 3.9 or newer: python.org')
    gone = [m for m, n in (('numpy', 'numpy'), ('scipy', 'scipy'), ('pillow', 'PIL')) if __import__('importlib.util').util.find_spec(n) is None]
    add('Python parts', 'missing' if gone else 'ok', 'missing ' + ', '.join(gone) if gone else 'numpy, scipy, pillow', HOW['python'][OS] if gone else '')
    ff = all(shutil.which(x) for x in ('ffmpeg', 'ffprobe')); add('ffmpeg', 'ok' if ff else 'missing', 'sound, joining, checking', '' if ff else HOW['ffmpeg'][OS])
    b, ver = blender(); good = bool(b and ver and ver >= (5, 0)); add('Blender', 'ok' if good else 'missing', f'{ver[0]}.{ver[1]} at {b}' if b and ver else 'not found', '' if good else HOW['blender'][OS] + ('        5.0 or newer is needed' if b else ''))
    sys.path.insert(0, os.path.join(HERE, '..', 'browser')); from shoot import find; w = find(); add('Browser', 'ok' if w else 'optional', 'for the quick draft and for shots made of lines' if w else 'none of the Chromium family found: no quick draft, use render_film.py glance', '' if w else 'any browser built on Chromium will do; or BROWSER=/path/to/it')
    free = shutil.disk_usage(os.getcwd()).free / 1e9; add('Disk', 'ok' if free > 10 else 'note', f'{free:.0f} GB free; a two-minute film needs 7 (1080p) to 17 GB (1440p) while it is drawn')
    m = memory(); m and add('Memory', 'ok' if m >= 7.5 else 'note', f'{m:.0f} GB' + ('' if m >= 12 else '; enough, one thing at a time: never a voice beside a render'))
    apple = OS == 'mac' and platform.machine() == 'arm64'; f, k, c = (os.environ.get(x, '') for x in ('FILM_VOICES_DIR', 'KOKORO_DIR', 'CHATTERBOX_DIR'))
    have = [n for n, d in (('ming and voxcpm (acting, cloning, new voices)', f), ('kokoro (quick narrator)', k), ('chatterbox (cloning on any computer)', c)) if d and os.path.isdir(d)]
    add('Voices', 'ok' if have else 'optional', ', '.join(have) or 'none yet: films can still be words and music', '' if have else 'references/voices.md, Setting it up' + (' (about 6 GB, once)' if apple else ' (kokoro 0.4 GB, chatterbox 5 GB)'))
    if '--draw' in sys.argv and good:
        with tempfile.TemporaryDirectory() as d:
            os.makedirs(d + '/scenes'); open(d + '/scenes/t.py', 'w').write("import os, sys; sys.path.insert(0, os.environ['KIT'])\nfrom bl_kit import *\nstart('t', 2); box('b', (.1, .1, .1), (0, 0, .05), mat('m', '#d08040', .3), .01); box('f', (2, 2, .01), (0, 0, 0), mat('f', '#888888', .6)); area((.4, -.3, .6), (0, 0, 0), .3, 12); sky(); camera((.3, -.5, .3), (0, 0, .05)); go('t')\n")
            t = time.time(); r = run([b, '-b', '--factory-startup', '--python', 'scenes/t.py', '--', 'stills', '1'], cwd=d, env=dict(os.environ, KIT=os.path.join(HERE, '..', 'blender'), FILM=d, RES='640x360')); ok = os.path.exists(d + '/stills/t-0001.png')
            add('A test picture', 'ok' if ok else 'missing', f'drawn in {time.time() - t:.0f} s, Blender\'s start included' if ok else 'could not be drawn', '' if ok else (r.stdout + r.stderr)[-400:] if r else 'Blender did not answer')
    bad = any(r['state'] == 'missing' for r in rows)
    if '--json' in sys.argv: print(json.dumps(dict(ready=not bad, system=OS, checks=rows), indent=1))
    else:
        for r in rows: print(f"{r['state']:9}{r['name']:16}{r['text']}" + (f"\n{'':25}-> {r['fix']}" if r['fix'] else ''))
        print('\nNot ready yet: the lines marked missing come first. Ask before installing.' if bad else '\nReady. Start with: python3 scripts/new_film.py my-film')
    sys.exit(bad)


if __name__ == '__main__': main()
