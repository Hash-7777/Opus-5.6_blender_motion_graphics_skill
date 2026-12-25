# Copyright (c) 2026 Seif Hashish. MIT License.
"""Finds the slow and the busy stretches of a film from its rendered frames, before the full render.

    python3 scripts/pace_review.py frames/ [--fps 60] [--window 1.5] [--tail 1.2] [--out pace.json]

Reads every sixth of a second of the film small, compares each sample with the one a fifth of a
second earlier, and counts the share of the frame that changed (a pixel counts when any channel
moves by more than 16 of 255). It prints the median change, how often almost nothing moves, the
quietest and busiest stretches of `--window` seconds and the frames to look at. `--tail` leaves out
the final hold of the end card, which is meant to be still.

The figures measure area, not meaning: a slow pan or a pulsing light inflates them, and a nearly
still frame can carry the most important change in the film. Watch each flagged stretch at full
speed beside the strongest one and decide whether the viewer has already understood the shot.
"""
import argparse
import glob
import json

import numpy as np
from PIL import Image

STEP, LOOK_BACK, THRESHOLD, WIDTH = 0.1, 0.2, 16, 192


def load(path):
    im = Image.open(path)
    im.draft('RGB', (WIDTH * 2, WIDTH * 2))
    im = im.convert('RGB')
    h = round(WIDTH * im.height / im.width)
    return np.asarray(im.resize((WIDTH, h), Image.BILINEAR), np.int16)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('frames')
    ap.add_argument('--fps', type=float, default=60.0)
    ap.add_argument('--window', type=float, default=1.5, help='length of a reported stretch, seconds')
    ap.add_argument('--tail', type=float, default=0.0, help='seconds of final hold to leave out')
    ap.add_argument('--out', help='write the measurements as JSON')
    a = ap.parse_args()

    files = sorted(glob.glob(a.frames.rstrip('/') + '/f*.jpg') + glob.glob(a.frames.rstrip('/') + '/f*.png'))
    if len(files) < 2:
        raise SystemExit('no frames named f*.jpg or f*.png in ' + a.frames)
    duration = len(files) / a.fps
    step, back = max(1, round(STEP * a.fps)), max(1, round(LOOK_BACK * a.fps))
    last = len(files) - 1 - round(a.tail * a.fps)
    cache, times, change = {}, [], []

    def frame(i):
        if i not in cache:
            cache[i] = load(files[i])
            for k in [k for k in cache if k < i - back]:
                del cache[k]
        return cache[i]

    for i in range(back, last + 1, step):
        moved = np.abs(frame(i) - frame(i - back)).max(axis=2) > THRESHOLD
        times.append(i / a.fps)
        change.append(float(moved.mean() * 100))
    c = np.array(change)
    per = max(1, round(a.window / STEP))
    means = np.convolve(c, np.ones(per) / per, mode='valid') if len(c) >= per else np.array([c.mean()])

    def stretches(order, n=3):
        picked = []
        for k in order:
            if all(abs(k - j) >= per for j in picked):
                picked.append(int(k))
            if len(picked) == n:
                break
        return [{'from_s': round(times[k], 2), 'to_s': round(times[min(k + per - 1, len(times) - 1)], 2),
                 'from_frame': round(times[k] * a.fps), 'mean_changed_pct': round(float(means[k]), 2)} for k in picked]

    report = {
        'frames': len(files), 'seconds': round(duration, 2), 'tail_left_out_s': a.tail,
        'median_changed_pct': round(float(np.median(c)), 2),
        'share_under_1pct': round(float((c < 1).mean() * 100), 1),
        'share_over_8pct': round(float((c >= 8).mean() * 100), 1),
        'quietest': stretches(np.argsort(means)),
        'busiest': stretches(np.argsort(means)[::-1], 1),
        'samples': [[round(t, 2), round(v, 2)] for t, v in zip(times, change)],
    }
    print(f"{report['frames']} frames, {report['seconds']} s, last {a.tail} s left out")
    print(f"median change {report['median_changed_pct']}% of the frame; "
          f"under 1% in {report['share_under_1pct']}% of samples, 8% or more in {report['share_over_8pct']}%")
    for s in report['quietest']:
        print(f"quiet   {s['from_s']:6.2f} to {s['to_s']:6.2f} s  (frame {s['from_frame']})  mean {s['mean_changed_pct']}%")
    for s in report['busiest']:
        print(f"busiest {s['from_s']:6.2f} to {s['to_s']:6.2f} s  (frame {s['from_frame']})  mean {s['mean_changed_pct']}%")
    print('Watch each quiet stretch beside the busiest at full speed. A rest that is meant stays.')
    if a.out:
        with open(a.out, 'w') as f:
            json.dump(report, f, indent=1)


if __name__ == '__main__':
    main()
