#!/usr/bin/env python3
# Copyright (c) 2026 Seif Hashish. MIT License.
"""Does the finished film flash? More than three flashes a second over a quarter of the picture can hurt people with photosensitive epilepsy, and tire everybody else.

  python3 scripts/flicker.py film.mov             exit code 1 when it goes over the limit
  python3 scripts/flicker.py film.mov 12 18       only this stretch, in seconds: a minute saved while a shot is being mended

A light change is a tenth of full light, up or down, on a quarter of the picture, with the darker side under .8; two of them are one flash, so six a second
is the limit. It also names stretches of black and stretches in which nothing at all moves, and the hard cuts, to be held against what was meant.

Too many? Large dark things racing over white paper are the usual cause, not the cuts: open the shutter for the whole picture and dim the white to two
thirds while they fly. Fire, strobes and white flashes on every beat come next: one flash, then let it die away.
"""
import subprocess, sys
import numpy as np
W, H = 160, 90

def read(film, a=None, b=None):
    rate = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=avg_frame_rate', '-of', 'csv=p=0', film], capture_output=True, text=True, check=True).stdout.strip().strip(','); x, y = map(float, rate.split('/'))
    part = (['-ss', str(a)] if a else []) + (['-t', str(b - (a or 0))] if b else []); raw = subprocess.run(['ffmpeg', '-v', 'error', *part, '-i', film, '-vf', f'scale={W}:{H}:flags=area', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3), x / y

def changes(V):
    """The share of the picture that turned from getting lighter to getting darker, or back, at each picture."""
    lut = ((np.arange(256) / 255) ** 2.2).astype(np.float32); light = lambda f: lut[f] @ np.array([.2126, .7152, .0722], np.float32); ref = light(V[0]).copy(); way = np.zeros(ref.shape, int); out = np.zeros(len(V)); mean = np.zeros(len(V)); mean[0] = ref.mean()
    for i in range(1, len(V)):
        y = light(V[i]); mean[i] = y.mean(); d = y - ref; up, down = (d > .1) & (ref < .8), (d < -.1) & (y < .8); out[i] = ((up & (way != 1)) | (down & (way != -1))).mean(); way[up] = 1; way[down] = -1
        go = up | down | ((way == 1) & (y > ref)) | ((way == -1) & (y < ref)); ref[go] = y[go]
    return out, mean

def stretches(m, least): e = np.flatnonzero(np.diff(np.r_[0, m.astype(int), 0])); return [(int(a), int(b)) for a, b in zip(e[::2], e[1::2]) if b - a >= least]

def main(a):
    V, fps = read(a[0], *(float(x) for x in a[1:3])) if len(a) > 1 else read(a[0]); s0 = float(a[1]) if len(a) > 1 else 0; at = lambda i: f'{s0 + i / fps:.2f}'; t, light = changes(V); big = np.flatnonzero(t >= .25); one = int(round(fps))
    worst, where = max(((int(((big >= i) & (big < i + one)).sum()), int(i)) for i in big), default=(0, 0)); print(f"{'ok   ' if worst <= 6 else 'FAIL '} at most {worst} large light changes in one second (6 is the limit)" + (f', from {at(where)} s' if worst else ''))
    move = np.array([np.abs(V[i + 1].astype(np.int16) - V[i]).mean() / 255 for i in range(len(V) - 1)] or [1]); say = lambda L: ', '.join(f'{at(x)} to {at(y)}' for x, y in L) or 'none'
    print('      black:', say(stretches(light < .002, max(2, one // 8)))); print('      nothing moves:', say(stretches(move < .0004, max(3, one // 4)))); print('      hard cuts:', ' '.join(at(i + 1) for i in np.flatnonzero(move > .12)) or 'none'); return int(worst > 6)

if __name__ == '__main__': sys.exit(main(sys.argv[1:]) if len(sys.argv) > 1 else __doc__)
