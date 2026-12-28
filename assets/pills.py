#!/usr/bin/env python3
# Copyright (c) 2026 Seif Hashish. MIT License.
"""Draws the pills of the README, each for a light and a dark page:  python3 assets/pills.py

The four big ones carry a real picture of a film made with the skill, stored inside the SVG, so a page asks for one small file.
"""
import base64, glob, io, os
from PIL import Image, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); OUT = os.path.join(HERE, 'pills')
FAMILY = "-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans',Helvetica,Arial,sans-serif"          # the page's own letters
FONT = next((p for p in ('/System/Library/Fonts/SFNS.ttf', 'C:/Windows/Fonts/segoeui.ttf', '/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf', '/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf') if os.path.exists(p)), None)
MODES = dict(light=dict(ink='#1f2328', soft='#59636e', line='#d1d9e0', back='#ffffff', tint='#f6f8fa', solid='#1f2328', on='#ffffff'),
             dark=dict(ink='#f0f6fc', soft='#9198a1', line='#3d444d', back='#0d1117', tint='#151b23', solid='#f0f6fc', on='#0d1117'))
# name: (first line, second line, picture, its moment, left and top of a square cut out of it and its side, all as shares of the picture)
BIG = dict(watch=('Watch the film', '1:30, with sound', 'assets/v2/thumb.webp', 0, (.135, .50, .47)), get=('Get the skill', 'free, MIT', 'assets/v2/out.webp', 0, (.05, .22, .75)),
           guide=('Your first film', 'in 5 minutes', 'assets/v2/teaser.avif', 3, (.20, .12, .72)), star=('Star it', 'help others find it', 'showcase/pins.avif', 2, (.30, .22, .56)))
MORE = dict(how1='Say your first sentence', how2='How the sketch works', how3='What makes things look real', how4='Read the posting guide')
FACTS = dict(mem=('8 GB laptop', 'chip'), time=('drawn in under 12 hours', 'clock'), cost=('$0 in video credits', 'cube'), lic=('MIT license', 'key'))
ICONS = dict(arrow='<path d="M5 12h13.5M13 6.500l5.500 5.500l-5.500 5.500"/>', clock='<circle cx="12" cy="12" r="8"/><path d="M12 7.500V12l3 2"/>', key='<circle cx="8" cy="14.500" r="4"/><path d="M11 11.700L19 4M15.800 7l2.600 2.600"/>',
             chip='<path d="M7 7h10v10H7zM10 3.500V7M14 3.500V7M10 17v3.500M14 17v3.500M3.500 10H7M3.500 14H7M17 10h3.500M17 14h3.500"/>', cube='<path d="M12 3.500l7.400 4.250v8.500L12 20.500l-7.400-4.250v-8.500zM4.600 7.750L12 12l7.400-4.250M12 12v8.500"/>')


def width(words, size, weight):
    f = ImageFont.truetype(FONT, 200)
    try: f.set_variation_by_axes([weight if b'eight' in a['name'] else min(max(size, a['minimum']), a['maximum']) if b'ptical' in a['name'] else a['default'] for a in f.get_variation_axes()])
    except (OSError, NotImplementedError): pass          # a font without a dial for its weight
    return f.getlength(words) * size / 200


def text(x, y, words, size, weight, fill, more=''):
    w = width(words, size, weight); return f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{fill}"{more} textLength="{w:.1f}" lengthAdjust="spacingAndGlyphs">{words}</text>', w


def icon(name, x, y, size, color): return f'<svg x="{x}" y="{y}" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{ICONS[name]}</svg>'


def picture(path, moment, cut):
    im = Image.open(os.path.join(ROOT, path)); im.seek(moment); im = im.convert('RGB'); w, h = im.size; x, y, s = int(cut[0] * w), int(cut[1] * h), int(cut[2] * h)
    f = io.BytesIO(); im.crop((x, y, x + s, y + s)).resize((96, 96), Image.LANCZOS).save(f, 'JPEG', quality=82, optimize=True); return 'data:image/jpeg;base64,' + base64.b64encode(f.getvalue()).decode()


def write(name, mode, w, h, label, body): open(f'{OUT}/{name}-{mode}.svg', 'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{label}"><!-- Copyright (c) 2026 Seif Hashish. MIT License. --><g font-family="{FAMILY}">{body}</g></svg>\n')


def main():
    os.makedirs(OUT, exist_ok=True); [os.remove(p) for p in glob.glob(OUT + '/*.svg')]; pics = {k: picture(*v[2:]) for k, v in BIG.items()}
    for mode, c in MODES.items():
        for k, (one, two, *_) in BIG.items():
            first = k == 'watch'; ink, soft, back, edge = (c['on'], c['on'], c['solid'], c['solid']) if first else (c['ink'], c['soft'], c['tint'], c['line'])
            a, wa = text(60, 25, one, 15, 600, ink); b, wb = text(60, 42, two, 12.5, 400, soft, ' fill-opacity=".75"' if first else ''); w = round(60 + max(wa, wb) + 24)
            play = '<circle cx="28" cy="28" r="11" fill="#000" fill-opacity=".55"/><path d="M25 23v10l8-5z" fill="#fff"/>' if first else ''
            write(k, mode, w, 56, f'{one}, {two}', f'<rect x=".5" y=".5" width="{w - 1}" height="55" rx="27.5" fill="{back}" stroke="{edge}"/><clipPath id="p"><circle cx="28" cy="28" r="22"/></clipPath><image href="{pics[k]}" x="6" y="6" width="44" height="44" clip-path="url(#p)"/>{play}{a}{b}')
        for k, words in MORE.items(): t, wt = text(15, 20.8, words, 13.5, 500, c['ink']); w = round(wt + 48); write(k, mode, w, 32, words, f'<rect x=".5" y=".5" width="{w - 1}" height="31" rx="15.5" fill="{c["back"]}" stroke="{c["line"]}"/>{t}{icon("arrow", w - 28, 8.5, 15, c["soft"])}')
        for k, (words, i) in FACTS.items(): t, wt = text(24, 17.6, words, 13.5, 500, c['soft']); write(k, mode, round(wt + 28), 26, words, icon(i, 2, 5, 16, c['soft']) + t)
    print(len(os.listdir(OUT)), 'pills,', sum(os.path.getsize(p) for p in glob.glob(OUT + '/*.svg')) // 1000, 'KB')


if __name__ == '__main__': main()
