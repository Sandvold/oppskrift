#!/usr/bin/env python3
"""Lager stående pin-bilder (1000x1500, 2:3) til Pinterest av hver oppskrifts bilde.
Kjør:  python3 -I tools/make_pins.py   (hopper over de som finnes; --force lager alle på nytt)
Resultat: src/pins/<bildenavn>.jpg. build.py bruker dem i feed.xml; mangler en, brukes vanlig bilde."""
import json, sys, textwrap
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'src/pins'; OUT.mkdir(exist_ok=True)
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'
SMALL = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
W, H, BAND = 1000, 1500, 430
recipes = json.loads((ROOT / 'data/recipes.json').read_text(encoding='utf-8'))
images = json.loads((ROOT / 'data/images.json').read_text(encoding='utf-8'))
force = '--force' in sys.argv
made = 0
for r in recipes:
    n = images.get(r['slug'])
    src = ROOT / f'src/img/{n}-1200.jpg' if n else None
    if not src or not src.exists(): continue
    dst = OUT / f'{n}.jpg'
    if dst.exists() and not force: continue
    im = Image.open(src).convert('RGB')
    ph = H - BAND
    s = max(W / im.width, ph / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    l, t = (im.width - W) // 2, (im.height - ph) // 2
    canvas = Image.new('RGB', (W, H), (24, 32, 38))
    canvas.paste(im.crop((l, t, l + W, t + ph)), (0, 0))
    d = ImageDraw.Draw(canvas)
    import re
    title = re.sub(r'\s*\(.*?\)', '', r['title']).strip()
    maxw = W - 120
    def wrap(f):
        lines, cur = [], ''
        for w in title.split():
            t = (cur + ' ' + w).strip()
            if d.textlength(t, font=f) <= maxw: cur = t
            else: lines.append(cur); cur = w
        lines.append(cur); return lines
    size = 76
    while True:
        f = ImageFont.truetype(FONT, size); lines = wrap(f)
        if (len(lines) <= 3 and all(d.textlength(l, font=f) <= maxw for l in lines)) or size <= 40: break
        size -= 4
    lh = size + 14
    y = ph + 50
    d.rectangle((60, ph + 30, 140, ph + 34), fill=(214, 150, 90))
    for ln in lines[:4]:
        d.text((60, y + 20), ln, font=f, fill=(250, 246, 240)); y += lh
    d.text((60, H - 70), 'oppskrift.sandvold.as', font=ImageFont.truetype(SMALL, 30), fill=(214, 150, 90))
    canvas.save(dst, 'JPEG', quality=84, optimize=True, progressive=True)
    made += 1
print('pin-bilder laget:', made)
