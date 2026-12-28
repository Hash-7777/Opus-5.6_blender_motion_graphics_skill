#!/usr/bin/env python3
# Copyright (c) 2026 Seif Hashish. MIT License.
"""Draws the pills of the README as small SVG files:  python3 assets/pills.py"""
import os
from PIL import ImageFont
H = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pills'); os.makedirs(H, exist_ok=True)
FONT = next((p for p in ('/System/Library/Fonts/HelveticaNeue.ttc', '/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf', 'C:/Windows/Fonts/arial.ttf') if os.path.exists(p)), None)
INK, PAPER, GOLD, LINE = '#0e0f12', '#f3efe5', '#d9b45b', '#3a3d46'
ICON = dict(
    play='<path d="M8 5.5v13l10.5-6.5z" fill="currentColor"/>', down='<path d="M12 4v11M7 10.5l5 5l5-5M5 20h14"/>', book='<path d="M12 6.5C10 5 7 4.6 4 5v13c3-.4 6 0 8 1.500c2-1.500 5-1.900 8-1.500V5c-3-.4-6 0-8 1.500zM12 6.500v13"/>',
    star='<path d="M12 3.500l2.600 5.400l5.900.8l-4.300 4.100l1 5.900L12 16.900l-5.200 2.800l1-5.900L3.500 9.700l5.900-.8z"/>', eye='<path d="M2.500 12s3.600-6 9.500-6s9.500 6 9.500 6s-3.600 6-9.500 6s-9.500-6-9.500-6z"/><circle cx="12" cy="12" r="2.800"/>',
    voice='<path d="M4 10v4M8 7v10M12 4v16M16 7.500v9M20 10v4"/>', cube='<path d="M12 3l7.800 4.500v9L12 21l-7.800-4.500v-9zM4.200 7.500L12 12l7.800-4.500M12 12v9"/>', note='<path d="M9 18V5.500l10-2V16"/><circle cx="6.500" cy="18" r="2.500"/><circle cx="16.500" cy="16" r="2.500"/>',
    laptop='<path d="M5 5.500h14v10H5zM2.500 19h19"/>', key='<circle cx="8" cy="14.500" r="4"/><path d="M11 11.700L19.500 4M16 7.200l2.800 2.800"/>', spark='<path d="M12 3v18M3 12h18M5.800 5.800l12.400 12.400M18.200 5.800L5.800 18.200"/>', grid='<path d="M4 4h7v7H4zM13 4h7v7h-7zM4 13h7v7H4zM13 13h7v7h-7z"/>', lock='<path d="M5.500 11h13v9h-13zM8.500 11V8a3.500 3.500 0 0 1 7 0v3"/>')
# name: (text, icon or number, filled)
PILLS = dict(
    watch=('Watch the film', 'play', 1), start=('Get it', 'down', 0), guide=('First film in 5 minutes', 'book', 0), star=('Star it', 'star', 0),
    license=('MIT, free forever', 'key', 0),             how1=('Say your first sentence', 'book', 0), how2=('How the sketch works', 'eye', 0), how3=('What makes things look real', 'cube', 0), how4=('Read the posting guide', 'play', 0),     s1=('One true thing', 1, 0), s2=('Twelve ideas', 2, 0), s3=('Hook test', 3, 0), s4=('Three stills', 4, 0), s5=('You pick one', 5, 1), s6=('Voice', 6, 0), s7=('Score', 7, 0), s8=('Small film', 8, 0), s9=('A stranger objects', 9, 0), s10=('Full film', 10, 0), s11=('Posts', 11, 1))
size, tall = 15, 36
for name, (text, icon, filled) in PILLS.items():
    w = ImageFont.truetype(FONT, 200, index=10 if FONT.endswith('.ttc') else 0).getlength(text) * size / 200; lead = 15; body = lead + 18 + 9; W = round(body + w + 17)
    ink, mark, back, edge = (INK, INK, GOLD, GOLD) if filled else (PAPER, GOLD, INK, LINE)
    if isinstance(icon, int): left = f'<circle cx="{lead + 7}" cy="{tall / 2}" r="10.5" fill="none" stroke="{mark}" stroke-width="1.4"/><text x="{lead + 7}" y="{tall / 2 + 4}" font-size="11.5" text-anchor="middle" fill="{mark}">{icon}</text>'
    else: left = f'<svg x="{lead - 1}" y="{tall / 2 - 9}" width="18" height="18" viewBox="0 0 24 24" fill="none" color="{mark}" stroke="{mark}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{ICON[icon]}</svg>'
    open(f'{H}/{name}.svg', 'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{tall}" viewBox="0 0 {W} {tall}" role="img" aria-label="{text}"><!-- Copyright (c) 2026 Seif Hashish. MIT License. --><rect x=".75" y=".75" width="{W - 1.5}" height="{tall - 1.5}" rx="{(tall - 1.5) / 2}" fill="{back}" stroke="{edge}" stroke-width="1.5"/><g font-family="\'Helvetica Neue\', Helvetica, Arial, \'Segoe UI\', sans-serif" font-weight="500">{left}<text x="{body}" y="{tall / 2 + 5.2}" font-size="{size}" textLength="{w:.1f}" lengthAdjust="spacingAndGlyphs" fill="{ink}">{text}</text></g></svg>\n')
for i in range(1, 5):          # the numbers of the four acts
    open(f'{H}/n{i}.svg', 'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" width="40" height="40" viewBox="0 0 40 40" role="img" aria-label="{i}"><!-- Copyright (c) 2026 Seif Hashish. MIT License. --><circle cx="20" cy="20" r="19" fill="{GOLD}"/><text x="20" y="27.5" font-family="\'Helvetica Neue\', Helvetica, Arial, \'Segoe UI\', sans-serif" font-size="21" font-weight="700" text-anchor="middle" fill="{INK}">{i}</text></svg>')
print(len(PILLS), 'pills')
