#!/usr/bin/env python3
# Copyright (c) 2026 Seif Hashish. MIT License.
"""Turns the drawn pictures into films with sound and into light loops for a page.

  python3 showcase/clips.py [clip ...]        showcase/<clip>.mp4 (1080p, with sound) and showcase/<clip>.webp (a loop)
  python3 showcase/clips.py banner            showcase/banner.webp alone, the wide loop for the top of the page
  python3 showcase/clips.py hero              showcase/hero.webp: all eight cut together on one beat
"""
import os, subprocess, sys, tempfile
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); FRAMES = os.environ.get('FRAMES', H); CLIPS = 'pins sand globe silk watch neon paper flat'.split()
GLOW = 'format=gbrp,split[a][b];[b]lutrgb=r=max(val-120\\,0)*1.6:g=max(val-120\\,0)*1.6:b=max(val-120\\,0)*1.6,gblur=sigma={s}[c];[a][c]blend=all_mode=screen:all_opacity=.55'          # what a bright tube does in wet air and in a lens
LOOK = dict(neon=GLOW)
FIRST = dict(pins=18)                        # a clip whose end meets its beginning may start anywhere: here with the eye about to open
OPEN = dict(pins=34, flat=62, paper=72, neon=100, silk=36, banner=84)          # where the silent loop starts: its first picture is what a page shows while it loads, so never an empty one
CRF = dict(pins=22, sand=22)                 # thousands of small moving things: a little less, so that the file stays light
SIZE = dict(pins=(640, 28), sand=(720, 60), paper=(720, 68), silk=(720, 66), globe=(720, 62), watch=(720, 62), neon=(720, 62), flat=(720, 70), banner=(1280, 84)); EVERY = dict(paper=2)          # width and quality of the loop; paper is moved on every second picture anyway


def pictures(clip, k=None):
    k = FIRST.get(clip, 0) if k is None else k; n = [f'{FRAMES}/{clip}/frames/{i % 150 + 1:05d}.png' for i in range(k, k + 150)]; gone = [p for p in n if not os.path.exists(p)]
    if gone: sys.exit(f'{clip}: {len(gone)} pictures are missing, first {gone[0]}')
    return n


def row(clip, files, folder):
    p = os.path.join(folder, clip + '.txt'); open(p, 'w').write(''.join(f"file '{f}'\nduration {1 / 30:.6f}\n" for f in files)); return ['-r', '30', '-f', 'concat', '-safe', '0', '-i', p]


def film(clip):
    with tempfile.TemporaryDirectory() as d:
        look = LOOK.get(clip, '').format(s=26); shift = FIRST.get(clip, 0) / 30; snd = f'[1:a]aloop=loop=1:size=240000,atrim={shift}:{shift + 5},asetpts=PTS-STARTPTS[s]'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', *row(clip, pictures(clip), d), '-i', f'{H}/{clip}/sound.wav', '-filter_complex', f"[0:v]{look + ',' if look else ''}format=yuv420p[v];{snd}", '-map', '[v]', '-map', '[s]', '-frames:v', '150', '-r', '30', '-c:v', 'libx264', '-preset', 'slow', '-crf', str(CRF.get(clip, 19)), '-maxrate', '16M', '-bufsize', '24M', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', f'{H}/{clip}.mp4'], check=True)


def loop(name, files, w, q, ms, look=''):
    out = []
    with tempfile.TemporaryDirectory() as d:
        subprocess.run(['ffmpeg', '-v', 'error', *row(name, files, d), '-vf', f"scale={w}:-2:flags=lanczos{',' + look if look else ''}", f'{d}/%04d.png'], check=True); names = sorted(f for f in os.listdir(d) if f.endswith('.png'))[:len(files)]
        out = [Image.open(f'{d}/{f}').convert('RGB') for f in names]; out[0].save(f'{H}/{name}.webp', save_all=True, append_images=out[1:], duration=ms, loop=0, quality=q, method=4, minimize_size=False)
    print(f'{name}.webp {os.path.getsize(f"{H}/{name}.webp") / 1e6:.1f} MB', flush=True)


def main():
    for c in sys.argv[1:] or CLIPS:
        if c == 'hero':          # sixteen pictures each: a beat at 112 to the minute, every cut on the strongest second of its clip
            best = dict(pins=36, sand=36, globe=74, silk=88, watch=62, neon=74, paper=60, flat=84); files = [f'{FRAMES}/{k}/frames/{i:05d}.png' for k in ('silk', 'globe', 'flat', 'watch', 'sand', 'neon', 'paper', 'pins') for i in range(best[k], best[k] + 20)]
            loop('hero', files, 960, 56, 33)
        else:
            step = EVERY.get(c, 1); w, q = SIZE[c]
            if c != 'banner': film(c)
            loop(c, pictures(c, OPEN.get(c, 0))[::step], w, q, 33 * step + (step > 1), LOOK.get(c, '').format(s=10))
            if c != 'banner': print(f'{c}.mp4 {os.path.getsize(f"{H}/{c}.mp4") / 1e6:.1f} MB', flush=True)


if __name__ == '__main__': main()
