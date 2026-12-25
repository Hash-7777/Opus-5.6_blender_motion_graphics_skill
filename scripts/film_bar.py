#!/usr/bin/env python3
# Copyright (c) 2026 Seif Hashish. MIT License.
"""A loading bar for a full render that runs elsewhere (scripts/render_film.py full). It only looks: how much is drawn,
how long it still takes, when the film is ready, whether the disk is big enough, and whether a Mac is hot.

  cd <film folder>; python3 <skill>/scripts/film_bar.py            Ctrl-C closes the bar, never the render
  python3 <skill>/scripts/film_bar.py once                         the same, printed once

GPU_MAX is the one the render was started with. The time comes from what the pictures really take, rests included.
"""
import json, os, shutil, subprocess, sys, time
REST = 100 / float(os.environ.get('GPU_MAX', 100)); D = 'frames/full'
def pictures(n):
    try: return [(e.stat().st_mtime, e.stat().st_size) for e in os.scandir(f'{D}/{n}') if len(e.name) == 9 and e.name.endswith('.png')]
    except OSError: return []
def cost():
    try: return json.load(open(D + '/cost.json'))
    except (OSError, ValueError): return {}
def heat():
    if sys.platform != 'darwin': return None
    try: k = int(subprocess.run(['notifyutil', '-g', 'com.apple.system.thermalpressurelevel'], capture_output=True, text=True, timeout=5).stdout.split()[-1])
    except Exception: return None
    return ('normal', 'warm', 'hot, resting longer', 'very hot, resting longer')[min(k, 3)]
def look():
    shots = [(s['name'], s['frames']) for s in json.load(open('cut.json'))['shots']]; c = cost(); P = {n: pictures(n) for n, _ in shots}; whole = sum(f for _, f in shots); done = sum(min(f, len(P[n])) for n, f in shots); every = sorted((t, z, n) for n in P for t, z in P[n])
    mean = sorted(c.values())[len(c) // 2] if c else 6.0; left = sum(max(0, f - len(P[n])) * c.get(n, mean) for n, f in shots) * REST; first = len(shots) - len(c); pace = 1.0; last = every[-120:]
    if not first and len(last) > 30:          # what they really take now, against what was measured at the start; a long gap is a pause, not a pace
        real = [b[0] - a[0] for a, b in zip(last, last[1:])]; want = [c.get(b[2], mean) * REST for b in last[1:]]; keep = [(r, w) for r, w in zip(real, want) if r < 6 * w]
        if keep: pace = max(.6, min(3.0, sum(r for r, _ in keep) / sum(w for _, w in keep)))
    left = left * pace + first * 25 + 420; size = sum(z for _, z, _ in every) / max(1, len(every)); need = (whole - done) * size / 1e9 + 1.5; free = shutil.disk_usage('.').free / 1e9          # the joining and the checks take some minutes, the film itself some room
    return dict(whole=whole, done=done, left=left, first=first, need=need, free=free, now=every[-1][2] if every else '', idle=time.time() - every[-1][0] if every else 0)
def text(q):
    w = max(12, min(40, shutil.get_terminal_size((60, 20)).columns - 9)); part = q['done'] / q['whole']; n = int(part * w); left = int(q['left'] // 60); L = ['The full film', '', f"[{'#' * n}{'.' * (w - n)}] {part * 100:.0f}%", f"{q['done']} of {q['whole']} pictures", '']
    if os.path.exists(D + '.done'): return L[:2] + [f"[{'#' * w}] 100%", '', 'THE FILM IS READY']
    if q['done'] >= q['whole']: L += ['joining and checking', 'some minutes left']
    else: L += [f'time left: about {left // 60} h {left % 60:02d} min', 'ready at about ' + time.strftime('%H:%M', time.localtime(time.time() + q['left']))]
    L += ['', f"storage: {q['free']:.0f} GB free", f"still needed: {q['need']:.0f} GB, " + ('enough' if q['free'] > q['need'] + 3 else 'TIGHT')]; h = heat(); L += ['heat: ' + h] if h else []
    L += ['now drawing: ' + q['now'] + (f" (first look, {q['first']} shots to go)" if q['first'] else '')] if q['done'] < q['whole'] else []
    if q['idle'] > 600 and q['done'] < q['whole']: L += ['', f"no new picture for {int(q['idle'] // 60)} minutes"]
    return L
if __name__ == '__main__':
    if not os.path.exists('cut.json'): sys.exit(__doc__)
    if sys.argv[1:] == ['once']: print('\n'.join(text(look()))); sys.exit()
    try:
        while True:
            L = text(look()); print('\033[H\033[2J' + '\n'.join(' ' + l for l in L), flush=True)
            if 'READY' in L[-1]: break
            time.sleep(5)
    except KeyboardInterrupt: print('\nthe bar is closed; the render goes on')
