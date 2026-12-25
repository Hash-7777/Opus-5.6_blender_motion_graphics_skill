#!/usr/bin/env python3
# Copyright (c) 2026 Seif Hashish. MIT License.
"""Checks a finished film file the way a broadcaster would, before anyone else sees it.

  python3 scripts/master_check.py Film-V1.mov [--tail 3] [--silent]

Reads the whole file once: size and frame rate, sound present and as long as the picture, loudness
near -14 LUFS with true peaks at or under -1 dBTP, no black stretch, no picture frozen for over a
second before the end hold, no silent hole, and a first frame that is already a picture. Prints one
line a check and exits 1 if any fails. --silent is for a film meant to have no sound. Needs ffmpeg.
"""
import argparse, json, re, subprocess, sys

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument('film'); ap.add_argument('--tail', type=float, default=3.0, help='seconds of end hold that may stand still'); ap.add_argument('--silent', action='store_true')
a = ap.parse_args(); bad = 0
def say(ok, text):
    global bad; bad += not ok; print(('ok    ' if ok else 'FAIL  ') + text)
info = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', a.film], capture_output=True, text=True, check=True).stdout)
v = next(s for s in info['streams'] if s['codec_type'] == 'video'); s = next((s for s in info['streams'] if s['codec_type'] == 'audio'), None)
n, d = map(int, v['r_frame_rate'].split('/')); fps = n / d; T = float(info['format']['duration']); short = min(v['width'], v['height'])
say(short >= 1080, f'{v["width"]}x{v["height"]}, {fps:g} frames a second, {T:.1f} s, {int(info["format"]["bit_rate"]) / 1e6:.0f} Mbps')
graph = '[0:v]scale=480:-2,blackdetect=d=0.15:pix_th=0.06,freezedetect=n=0.0008:d=1.0,signalstats,metadata=print:key=lavfi.signalstats.YHIGH:file=-[v]'
cmd = ['ffmpeg', '-hide_banner', '-nostats', '-i', a.film, '-filter_complex', graph + ('' if a.silent or not s else ';[0:a]ebur128=peak=true:framelog=quiet,silencedetect=n=-55dB:d=1.2[a]'), '-map', '[v]'] + ([] if a.silent or not s else ['-map', '[a]']) + ['-f', 'null', '/dev/null']
r = subprocess.run(cmd, capture_output=True, text=True); log = r.stderr
if r.returncode: sys.exit('the file could not be read to the end:\n' + log[-600:])
first = float(re.search(r'YHIGH=([\d.]+)', r.stdout).group(1)); say(first > 40, f'first frame is a picture (bright parts at {first:.0f} of 255)')
black = [(float(x), float(y)) for x, y in re.findall(r'black_start:([\d.]+) black_end:([\d.]+)', log)]; black = [b for b in black if b[0] < T - a.tail]
say(not black, 'no black stretch' if not black else 'black at ' + ', '.join(f'{x:.1f} to {y:.1f} s' for x, y in black))
st = [float(x) for x in re.findall(r'freeze_start: ([\d.]+)', log)]; en = [float(x) for x in re.findall(r'freeze_end: ([\d.]+)', log)] + [T]
still = [(x, y) for x, y in zip(st, en) if min(y, T - a.tail) - x > 1.0]
say(not still, 'nothing stands still for over a second' if not still else 'still at ' + ', '.join(f'{x:.1f} to {y:.1f} s' for x, y in still))
if a.silent: say(s is None, 'no sound track, as asked')
elif not s: say(False, 'there is no sound')
else:
    say(abs(float(s.get('duration', T)) - float(v.get('duration', T))) < 0.35, 'sound and picture end together')
    i = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', log)[-1]); p = float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS', log)[-1])
    say(-15 <= i <= -13, f'loudness {i:.1f} LUFS (wanted -14, give or take one)'); say(p <= -0.9, f'true peak {p:.1f} dBTP (wanted -1 or lower)')
    h = [(float(x), float(y)) for x, y in re.findall(r'silence_start: ([\d.]+)[\s\S]*?silence_end: ([\d.]+)', log) if float(y) < T - a.tail]
    say(not h, 'no silent hole' if not h else 'silent at ' + ', '.join(f'{x:.1f} to {y:.1f} s' for x, y in h))
print('master: ' + ('ready' if not bad else f'{bad} to fix')); sys.exit(int(bool(bad)))
