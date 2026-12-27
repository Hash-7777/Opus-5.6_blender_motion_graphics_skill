#!/usr/bin/env python3
# Copyright (c) 2026 Seif Hashish. MIT License.
"""Thumbnails: large words on a finished still, and the tests a small picture has to pass. Why and what: references/posting.md

  python3 thumb.py make still.png "GOT ONE." out/a.jpg [options]          prints what is wrong with it; exit code 1 then
  python3 thumb.py check out/a.jpg                                               the tests that need no words
  python3 thumb.py sheet out/a.jpg out/b.jpg out/c.jpg out/thumbs.jpg            each one large, in a list, as wide as a stamp, and in gray

  --at top-left|top|top-right|left|bottom-left|bottom      --size 146 (of 720)     --color '#ffba2e'     --under "VIDEO CREDITS" a small white second line
  --crop x,y,width   what part of the still, always 16:9    --pop 1.2   more color and contrast than the film (1 leaves it)    --font file.ttf    --wide 1920
"""
import argparse, os, sys
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageFont
FONTS = ('/System/Library/Fonts/Supplemental/DIN Condensed Bold.ttf', '/System/Library/Fonts/Supplemental/Impact.ttf', 'C:/Windows/Fonts/impact.ttf', 'C:/Windows/Fonts/ariblk.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf', '/usr/share/fonts/truetype/liberation/LiberationSansNarrow-Bold.ttf')
CLOCK = (.86, .86, 1.0, 1.0)          # where a site writes the running time, in shares of the picture

def ground(im, box, how=.55):
    """A quiet darkening behind the words, soft on every side."""
    w, h = im.size; x0, y0, x1, y1 = box; m = Image.new('L', im.size, 0); ImageDraw.Draw(m).ellipse((x0 - w * .12, y0 - h * .22, x1 + w * .12, y1 + h * .12), fill=int(255 * how)); return Image.composite(Image.new('RGB', im.size, (10, 12, 18)), im, m.filter(ImageFilter.GaussianBlur(h * .10)))
def letters(im, text, xy, size, color, font, anchor):
    k = 2; S = Image.new('L', (im.width * k, im.height * k), 0); d = ImageDraw.Draw(S); f = ImageFont.truetype(font, round(size * k)); d.text((xy[0] * k, xy[1] * k), text, font=f, fill=255, anchor=anchor); b = [round(v / k) for v in d.textbbox((xy[0] * k, xy[1] * k), text, font=f, anchor=anchor)]
    m = S.resize(im.size, Image.LANCZOS); q = im.height / 720; odd = lambda v: max(3, int(v * q) // 2 * 2 + 1); dark = lambda im, m: Image.composite(Image.new('RGB', im.size, (10, 10, 13)), im, m)
    im = dark(im, ImageChops.offset(m.filter(ImageFilter.MaxFilter(odd(7))), round(4 * q), round(7 * q)).filter(ImageFilter.GaussianBlur(7 * q)).point(lambda v: min(255, int(v * 1.25)))); im = dark(im, m.filter(ImageFilter.MaxFilter(odd(5))))
    t = np.clip((np.arange(im.height) - b[1]) / max(1, b[3] - b[1]), 0, 1)[:, None]; c = np.array(color, float); G = (c * (1 - t) + c * np.array([1, .86, .62]) * t)[:, None].repeat(im.width, 1); return Image.composite(Image.fromarray(G.astype(np.uint8)), im, m), b
def light(rgb): v = np.asarray(rgb, float) / 255; v = np.where(v <= .04045, v / 12.92, ((v + .055) / 1.055) ** 2.4); return v @ np.array([.2126, .7152, .0722])

def test(im, path=None, words=None, boxes=(), color=None, bare=None):
    """bare: the picture before the words went on it, to measure what they stand on."""
    w, h = im.size; bad, good = [], []
    def rule(ok, yes, no): (good if ok else bad).append(yes if ok else no)
    rule(w >= 1280 and abs(w / h - 16 / 9) < .01, f'{w}x{h}', f'{w}x{h}: 16:9 and at least 1280 wide is wanted')
    if path: k = os.path.getsize(path) / 1e6; rule(k < 2, f'{k:.2f} MB', f'{k:.1f} MB: some places take 2 at most')
    if words:
        n = len(words.split()); rule(n <= 4, f'{n} words', f'{n} words: four at most, the title says the rest')
        for b, c in zip(boxes, color): tall = (b[3] - b[1]) / h; back = float(np.median(light(np.asarray(bare.crop(b))))); front = float(light(c)); r = (max(front, back) + .05) / (min(front, back) + .05); rule(r >= 3, f'words {tall:.0%} tall, {r:.1f} to 1 against what is behind them', f'words only {r:.1f} to 1 against what is behind them: 3 at least, darken the ground or move them'); rule(b[0] >= 0 and b[1] >= 0 and b[2] <= w and b[3] <= h, 'words inside', 'the words run out of the picture: smaller, or fewer'); rule(not (b[2] > CLOCK[0] * w and b[3] > CLOCK[1] * h), 'the corner of the running time is free', 'words where the site writes the running time')
        tall = max((b[3] - b[1]) / h for b in boxes); rule(tall >= .12, 'large enough for a phone', f'words {tall:.0%} of the height: 12 % at least')
    a = np.asarray(im.convert('L').resize((168, 94), Image.LANCZOS), float); rule(a.std() > 34, f'stands out as a stamp ({a.std():.0f})', f'flat as a stamp ({a.std():.0f}, 34 wanted): more light on the subject, less behind it'); return bad, good

def make(o):
    im = Image.open(o.still).convert('RGB'); w0, h0 = im.size
    if o.crop: x, y, w = (float(v) for v in o.crop.split(','))
    else: w = min(w0, h0 * 16 / 9); x, y = (w0 - w) / 2, (h0 - w * 9 / 16) / 2
    H = round(o.wide * 9 / 16); im = im.crop((round(x), round(y), round(x + w), round(y + w * 9 / 16))).resize((o.wide, H), Image.LANCZOS); p = o.pop - 1; im = ImageEnhance.Color(ImageEnhance.Contrast(ImageEnhance.Brightness(im).enhance(1 + p * .22)).enhance(1 + p * .6)).enhance(1 + p); im = im.filter(ImageFilter.UnsharpMask(1.6 * H / 720, 60, 2)) if p > 0 else im
    font = o.font or next((f for f in FONTS if os.path.exists(f)), None) or sys.exit('no bold narrow font found: give one with --font'); q = H / 720; s = o.size * q; side = 'l' if 'left' in o.at else 'r' if 'right' in o.at else 'm'; X = {'l': 42 * q, 'r': o.wide - 42 * q, 'm': o.wide / 2}[side]; second = s * .32 if o.under else 0; Y = H * .5 if o.at == 'left' else H - 34 * q - second * 1.15 if 'bottom' in o.at else 26 * q; up = 'm' if o.at == 'left' else 's' if 'bottom' in o.at else 't'; c = tuple(int(o.color.lstrip('#')[i:i + 2], 16) for i in (0, 2, 4)); d = ImageDraw.Draw(im); f = ImageFont.truetype(font, round(s)); im = ground(im, d.textbbox((X, Y), o.words, font=f, anchor=side + up)); bare = im.copy(); im, b = letters(im, o.words, (X, Y), s, c, font, side + up); boxes, colors = [b], [c]
    if o.under: im, b2 = letters(im, o.under, (X + (4 * q if side == 'l' else 0), b[3] + s * .06), second, (255, 255, 255), font, side + 't'); boxes.append(b2); colors.append((255, 255, 255))
    os.makedirs(os.path.dirname(o.out) or '.', exist_ok=True); im.save(o.out, quality=92, subsampling=0) if o.out.lower().endswith(('jpg', 'jpeg')) else im.save(o.out); return test(im, o.out, o.words, boxes, colors, bare)
def sheet(files, out):
    n = len(files); W, pad = 640, 24; S = Image.new('RGB', (n * (W + pad) + pad, 700), (24, 24, 27)); d = ImageDraw.Draw(S)
    for i, p in enumerate(files):
        im = Image.open(p).convert('RGB'); x = pad + i * (W + pad); S.paste(im.resize((W, 360), Image.LANCZOS), (x, pad)); d.rounded_rectangle((x + W - 62, pad + 326, x + W - 8, pad + 352), 5, fill=(0, 0, 0)); d.text((x + W - 52, pad + 332), '1:30', fill=(255, 255, 255)); y = pad + 384; S.paste(im.resize((320, 180), Image.LANCZOS), (x, y)); S.paste(im.resize((168, 94), Image.LANCZOS), (x + 344, y)); S.paste(im.convert('L').resize((168, 94), Image.LANCZOS).convert('RGB'), (x + 344, y + 110)); d.text((x, y + 196), os.path.basename(p), fill=(190, 190, 190))
    S.save(out, quality=92); print(out)

if __name__ == '__main__':
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); sub = a.add_subparsers(dest='do', required=True); m = sub.add_parser('make')
    for k in ('still', 'words', 'out'): m.add_argument(k)
    m.add_argument('--at', default='top-left', choices='top-left top top-right left bottom-left bottom'.split()); m.add_argument('--size', type=float, default=146); m.add_argument('--color', default='#ffba2e'); m.add_argument('--under'); m.add_argument('--crop'); m.add_argument('--pop', type=float, default=1.2); m.add_argument('--font'); m.add_argument('--wide', type=int, default=1280)
    c = sub.add_parser('check'); c.add_argument('picture'); t = sub.add_parser('sheet'); t.add_argument('files', nargs='+'); o = a.parse_args()
    if o.do == 'sheet': sheet(o.files[:-1], o.files[-1]); sys.exit(0)
    bad, good = make(o) if o.do == 'make' else test(Image.open(o.picture).convert('RGB'), o.picture); print('\n'.join(['  fine   ' + g for g in good] + ['  WRONG  ' + b for b in bad])); sys.exit(1 if bad else 0)
