#!/usr/bin/env python3
"""Lager stående pin-bilder (1000x1500, 2:3) til Pinterest av hver oppskrifts bilde.
Kjør:  python3 -I tools/make_pins.py   (hopper over de som finnes; --force lager alle på nytt)
Resultat: src/pins/<bildenavn>.jpg. build.py bruker dem i feed.xml; mangler en, brukes vanlig bilde."""
import json, re, sys, textwrap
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
_BUILD = (ROOT / 'build.py').read_text(encoding='utf-8')
def fest_title(m, lang):
    """Menyens søkbare navn fra FEST_SEO (f.eks. «Nyttårsmeny»), ellers menyens egen tittel."""
    mm = re.search(r"'%s':\s*\{\s*'nb':\s*\('((?:[^'\\]|\\.)*)'.*?'en':\s*\('((?:[^'\\]|\\.)*)'" % re.escape(m['id']), _BUILD, re.S)
    if mm: return mm.group(1 if lang == 'nb' else 2).replace("\\'", "'").split(' – ')[0].strip()
    return m['title'][lang]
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
    main, _sep, sub = title.partition(' – ')
    maxw = W - 120
    def wrap(f):
        lines, cur = [], ''
        for w in main.split():
            t = (cur + ' ' + w).strip()
            if d.textlength(t, font=f) <= maxw: cur = t
            else: lines.append(cur); cur = w
        lines.append(cur); return lines
    size = 76
    while True:
        f = ImageFont.truetype(FONT, size); lines = wrap(f)
        if (len(lines) <= (2 if sub else 3) and all(d.textlength(l, font=f) <= maxw for l in lines)) or size <= 40: break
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
print('pin-bilder laget:', made)

# --- Festmeny-pins: 2x2-kollasj av rettene + tittel (src/pins/fest-<id>.jpg) ---
fest = json.loads((ROOT / 'data/fest.json').read_text(encoding='utf-8'))['menus']
made = 0
for m in fest:
    dst = OUT / f'fest-{m["id"]}.jpg'
    if dst.exists() and not force: continue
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
    d.text((60, ph + 50), f'FESTMENY · {len(m["courses"])} RETTER', font=ImageFont.truetype(SMALL, 30), fill=(214, 150, 90))
    title = fest_title(m, 'nb'); size = 96
    while d.textlength(title, font=ImageFont.truetype(FONT, size)) > W - 120 and size > 40: size -= 4
    d.text((60, ph + 110), title, font=ImageFont.truetype(FONT, size), fill=(250, 246, 240))
    d.text((60, ph + 250), 'Oppskrifter og vintype til hver rett', font=ImageFont.truetype(SMALL, 34), fill=(235, 228, 218))
    d.text((60, H - 70), 'oppskrift.sandvold.as', font=ImageFont.truetype(SMALL, 30), fill=(214, 150, 90))
    canvas.save(dst, 'JPEG', quality=84, optimize=True, progressive=True)
    made += 1
print('festmeny-pins laget:', made)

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
        if _course_pin(n, re.sub(r'\s*\(.*?\)', '', c['name']['nb']).strip(), dst): made += 1
print('festrett-pins laget:', made)

# --- Pin-varianter (kø i data/pin-queue.json): variant «fakta» = helbilde + tittel + tid/porsjoner (src/pins/<bildenavn>-fakta.jpg) ---
qfile = ROOT / 'data/pin-queue.json'
made = 0
if qfile.exists():
    by_slug = {r['slug']: r for r in recipes}
    for q in json.loads(qfile.read_text(encoding='utf-8')):
        r = by_slug.get(q['slug']); n = images.get(q['slug'])
        if not r or not n or q.get('variant') != 'fakta': continue
        src = ROOT / f'src/img/{n}-1200.jpg'
        dst = OUT / f'{n}-fakta.jpg'
        if not src.exists() or (dst.exists() and not force): continue
        im = Image.open(src).convert('RGB')
        s = max(W / im.width, H / im.height)
        im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
        l, t = (im.width - W) // 2, (im.height - H) // 2
        canvas = im.crop((l, t, l + W, t + H))
        grad = Image.new('L', (1, H), 0)
        for y in range(H):
            a = 0 if y < H - 760 else min(235, int(235 * ((y - (H - 760)) / 560) ** 1.3))
            grad.putpixel((0, y), a)
        shade = Image.new('RGB', (W, H), (18, 24, 28))
        canvas = Image.composite(shade, canvas, grad.resize((W, H)))
        d = ImageDraw.Draw(canvas)
        main = re.sub(r'\s*\(.*?\)', '', r['title']).split(' – ')[0].strip()
        maxw = W - 120; size = 88
        while True:
            f = ImageFont.truetype(FONT, size); lines, cur = [], ''
            for w in main.split():
                t2 = (cur + ' ' + w).strip()
                if d.textlength(t2, font=f) <= maxw: cur = t2
                else: lines.append(cur); cur = w
            lines.append(cur)
            if (len(lines) <= 3 and all(d.textlength(x, font=f) <= maxw for x in lines)) or size <= 44: break
            size -= 4
        facts = ' · '.join(x for x in (r.get('time'), r.get('servings')) if x)
        y = H - 120 - (size + 14) * len(lines[:3]) - (70 if facts else 0)
        d.rectangle((60, y - 28, 140, y - 24), fill=(214, 150, 90))
        for ln in lines[:3]:
            d.text((60, y), ln, font=f, fill=(250, 246, 240)); y += size + 14
        if facts:
            d.text((60, y + 10), facts.upper(), font=ImageFont.truetype(SMALL, 34), fill=(214, 150, 90))
        d.text((60, H - 70), 'oppskrift.sandvold.as', font=ImageFont.truetype(SMALL, 30), fill=(235, 228, 218))
        canvas.save(dst, 'JPEG', quality=84, optimize=True, progressive=True)
        made += 1
print('pin-varianter laget:', made)
