#!/usr/bin/env python3
"""Lager engelske pin-bilder (1000x1500, 2:3) til Pinterest: samme oppsett som make_pins.py, men med engelsk tittel fra data/en.json.
Kjør:  python3 -I tools/make_pins_en.py [slug ...]   (uten argument: alle oppskrifter med engelsk tittel og bilde)
Resultat: src/pins-en/<bildenavn>.jpg"""
import json, re, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'src/pins-en'; OUT.mkdir(exist_ok=True)
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'
SMALL = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
W, H, BAND = 1000, 1500, 430
images = json.loads((ROOT / 'data/images.json').read_text(encoding='utf-8'))
en = json.loads((ROOT / 'data/en.json').read_text(encoding='utf-8'))
only = [a for a in sys.argv[1:] if not a.startswith('--')]
_BUILD = (ROOT / 'build.py').read_text(encoding='utf-8')
def fest_title(m, lang):
    """Menyens søkbare navn fra FEST_SEO (f.eks. «Nyttårsmeny»), ellers menyens egen tittel."""
    mm = re.search(r"'%s':\s*\{\s*'nb':\s*\('((?:[^'\\]|\\.)*)'.*?'en':\s*\('((?:[^'\\]|\\.)*)'" % re.escape(m['id']), _BUILD, re.S)
    if mm: return mm.group(1 if lang == 'nb' else 2).replace("\\'", "'").split(' – ')[0].strip()
    return m['title'][lang]
made = 0
for slug, e in en.items():
    if only and slug not in only: continue
    n = images.get(slug)
    src = ROOT / f'src/img/{n}-1200.jpg' if n else None
    if not src or not src.exists() or not e.get('title'): continue
    dst = OUT / f'{n}.jpg'
    im = Image.open(src).convert('RGB')
    ph = H - BAND
    s = max(W / im.width, ph / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    l, t = (im.width - W) // 2, (im.height - ph) // 2
    canvas = Image.new('RGB', (W, H), (24, 32, 38))
    canvas.paste(im.crop((l, t, l + W, t + ph)), (0, 0))
    d = ImageDraw.Draw(canvas)
    title = re.sub(r'\s*\(.*?\)', '', e['title']).strip()
    main, _sep, sub = title.partition(' – ')
    maxw = W - 120
    def wrap(f):
        lines, cur = [], ''
        for w in main.split():
            t2 = (cur + ' ' + w).strip()
            if d.textlength(t2, font=f) <= maxw: cur = t2
            else: lines.append(cur); cur = w
        lines.append(cur); return lines
    size = 76
    while True:
        f = ImageFont.truetype(FONT, size); lines = wrap(f)
        if (len(lines) <= (2 if sub else 3) and all(d.textlength(x, font=f) <= maxw for x in lines)) or size <= 40: break
        size -= 4
    lh = size + 14
    y = ph + 50
    d.rectangle((60, ph + 30, 140, ph + 34), fill=(214, 150, 90))
    for ln in lines[:4]:
        d.text((60, y + 20), ln, font=f, fill=(250, 246, 240)); y += lh
    if sub:  # undertittel (etter « – ») i mindre skrift under hovedtittelen
        sf = ImageFont.truetype(SMALL, 34); sl, cur = [], ''
        for w in sub.split():
            t3 = (cur + ' ' + w).strip()
            if d.textlength(t3, font=sf) <= maxw: cur = t3
            else: sl.append(cur); cur = w
        sl.append(cur)
        for ln in sl[:2]:
            d.text((60, y + 28), ln, font=sf, fill=(235, 228, 218)); y += 44
    d.text((60, H - 70), 'oppskrift.sandvold.as', font=ImageFont.truetype(SMALL, 30), fill=(214, 150, 90))
    canvas.save(dst, 'JPEG', quality=84, optimize=True, progressive=True)
    made += 1
print('engelske pin-bilder laget:', made)

# --- Engelske festmeny-pins: 2x2-kollasj + tittel (src/pins-en/fest-<id>.jpg) ---
fest = json.loads((ROOT / 'data/fest.json').read_text(encoding='utf-8'))['menus']
made = 0
for m in fest:
    if only and ('fest-' + m['id']) not in only: continue
    dst = OUT / f'fest-{m["id"]}.jpg'
    names = [c['image'] for c in m['courses'] if c.get('image')]
    names = [n for n in names if (ROOT / f'src/img/{n}-640.jpg').exists()][:4]
    if len(names) < 4: continue
    ph = H - BAND
    canvas = Image.new('RGB', (W, H), (24, 32, 38))
    cw, ch = W // 2, ph // 2
    for i, n in enumerate(names):
        im = Image.open(ROOT / f'src/img/{n}-640.jpg').convert('RGB')
        s = max(cw / im.width, ch / im.height)
        im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
        l, t = (im.width - cw) // 2, (im.height - ch) // 2
        canvas.paste(im.crop((l, t, l + cw, t + ch)), ((i % 2) * cw, (i // 2) * ch))
    d = ImageDraw.Draw(canvas)
    d.rectangle((W // 2 - 2, 0, W // 2 + 2, ph), fill=(24, 32, 38)); d.rectangle((0, ph // 2 - 2, W, ph // 2 + 2), fill=(24, 32, 38))
    d.rectangle((60, ph + 30, 140, ph + 34), fill=(214, 150, 90))
    d.text((60, ph + 50), f'MENU · {len(m["courses"])} COURSES', font=ImageFont.truetype(SMALL, 30), fill=(214, 150, 90))
    title = fest_title(m, 'en'); size = 96
    while d.textlength(title, font=ImageFont.truetype(FONT, size)) > W - 120 and size > 40: size -= 4
    d.text((60, ph + 110), title, font=ImageFont.truetype(FONT, size), fill=(250, 246, 240))
    d.text((60, ph + 250), 'Recipes and wine style for every course', font=ImageFont.truetype(SMALL, 34), fill=(235, 228, 218))
    d.text((60, H - 70), 'oppskrift.sandvold.as', font=ImageFont.truetype(SMALL, 30), fill=(214, 150, 90))
    canvas.save(dst, 'JPEG', quality=84, optimize=True, progressive=True)
    made += 1
print('engelske festmeny-pins laget:', made)

# --- Pins til festrettene (egen oppskrift i fest.json): rettbilde + rettens navn (src/pins{-en}/<bildenavn>.jpg) ---
def _course_pin(n, title, dst):
    src = ROOT / f'src/img/{n}-1200.jpg'
    if not src.exists(): return False
    im = Image.open(src).convert('RGB')
    ph = H - BAND
    s = max(W / im.width, ph / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    l, t = (im.width - W) // 2, (im.height - ph) // 2
    canvas = Image.new('RGB', (W, H), (24, 32, 38))
    canvas.paste(im.crop((l, t, l + W, t + ph)), (0, 0))
    d = ImageDraw.Draw(canvas)
    maxw = W - 120
    size = 76
    while True:
        f = ImageFont.truetype(FONT, size)
        lines, cur = [], ''
        for w in title.split():
            t2 = (cur + ' ' + w).strip()
            if d.textlength(t2, font=f) <= maxw: cur = t2
            else: lines.append(cur); cur = w
        lines.append(cur)
        if (len(lines) <= 3 and all(d.textlength(x, font=f) <= maxw for x in lines)) or size <= 40: break
        size -= 4
    y = ph + 50
    d.rectangle((60, ph + 30, 140, ph + 34), fill=(214, 150, 90))
    for ln in lines[:4]:
        d.text((60, y + 20), ln, font=f, fill=(250, 246, 240)); y += size + 14
    d.text((60, H - 70), 'oppskrift.sandvold.as', font=ImageFont.truetype(SMALL, 30), fill=(214, 150, 90))
    canvas.save(dst, 'JPEG', quality=84, optimize=True, progressive=True)
    return True
made = 0
for m in fest:
    for c in m['courses']:
        n = c.get('image')
        if not (c.get('recipe') and n): continue
        dst = OUT / f'{n}.jpg'
        if dst.exists(): continue
        if _course_pin(n, re.sub(r'\s*\(.*?\)', '', c['name']['en']).strip(), dst): made += 1
print('festrett-pins laget:', made)
