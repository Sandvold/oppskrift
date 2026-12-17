#!/usr/bin/env python3
"""Bygger hele nettstedet til dist/ fra data/recipes.json.
Bruk:  python3 build.py            (produksjon, penke mappe-URL-er)
       python3 build.py --preview  (lenker til index.html, for forhåndsvisning uten webserver)"""
import json, re, shutil, sys, html, os, copy, hashlib, struct, datetime
from pathlib import Path
SITE = 'https://oppskrift.sandvold.as'
NAME = 'Oppskrift'
LANG = 'nb'; EXTRA = 0; LANGDIR = ''; CUR_PATH = ''
AUTHOR = 'Kristoffer Sandvold'
PREVIEW = '--preview' in sys.argv
DIRIDX = 'index.html' if PREVIEW else ''
ROOT = Path(__file__).parent
DIST = ROOT / ('dist-preview' if PREVIEW else 'dist')
E = html.escape
def t(nb, en): return en if LANG == 'en' else nb

CATS_NB = [
 ('fisk-sjomat', 'Fisk & sjømat', 'Fra sprøstekt laks, dorado og kveite til ishavsrøye med salsa verde og isgalt med gulrotpuré. Enkle, friske retter der råvaren spiller hovedrollen.'),
 ('asiatisk-thai', 'Asiatisk & Thai', 'Raske, aromatiske retter med lime, chili, fiskesaus og friske urter, fra thailandsk larb og omelett til bakt rødspette og sashimi med soya og ingefær.'),
 ('meksikansk-taco', 'Meksikansk & taco', 'Alt til et komplett tacobord: langtidskokt carnitas, grillet maissalat, syrlig kål og fersk pico de gallo.'),
 ('italiensk-pasta', 'Italiensk & pasta', 'Hjemmelaget pasta, fersk pizzasaus, sprø pizzabunn, reker i hvitløkssmør og klassisk kylling cacciatore.'),
 ('tilbehor-gront', 'Tilbehør & grønt', 'Kremede pureer og andre tilbehør som løfter hovedretten: enkle, smakfulle grønnsaker og sauser til kjøtt og fisk.'),
 ('fest-kjott', 'Kjøtt & festmat', 'Til de store middagene: saktegaret côte de bœuf og secreto, modne skinker og oster, og små, enkle retter som lar råvarene gjøre jobben.'),
 ('bakst-dessert', 'Bakst & dessert', 'Luftige pitabrød, sprø baguetter, saftige kanelboller med kremostglasur og mørk, konfektaktig brownie.'),
]
CATS_EN = [
 ('fisk-sjomat', 'Fish & seafood', 'From crispy salmon, dorado and halibut to Arctic char with salsa verde and grenadier with carrot purée. Simple, fresh dishes where the main ingredient takes center stage.'),
 ('asiatisk-thai', 'Asian & Thai', 'Quick, aromatic dishes with lime, chili, fish sauce and fresh herbs, from Thai larb and omelet to baked plaice and sashimi with soy and ginger.'),
 ('meksikansk-taco', 'Mexican & tacos', 'Everything for a complete taco table: slow-cooked carnitas, grilled corn salad, tangy cabbage and fresh pico de gallo.'),
 ('italiensk-pasta', 'Italian & pasta', 'Homemade pasta, fresh pizza sauce, crisp pizza dough, shrimp in garlic butter and classic chicken cacciatore.'),
 ('tilbehor-gront', 'Sides & vegetables', 'Creamy purées and other sides that lift the main course: simple, flavorful vegetables and sauces for meat and fish.'),
 ('fest-kjott', 'Meat & feast food', 'For the big dinners: slow-cooked côte de bœuf and secreto, aged hams and cheeses, and small, simple dishes that let the ingredients do the work.'),
 ('bakst-dessert', 'Baking & dessert', 'Fluffy pita bread, crisp baguettes, juicy cinnamon rolls with cream cheese frosting and a dark, fudgy brownie.'),
]
CATS = CATS_NB
CATMAP = {c[0]: c for c in CATS}
CUISINE_SLUG = {  # slug -> (nb, en), kun gyldige kjøkkenverdier for Schema.org recipeCuisine
    '2018/01/steinbit-med-varlk-og-chili': ('Asiatisk', 'Asian'), '2018/01/breiflabb-med-sitronvinaigrette': ('Asiatisk', 'Asian'),
    '2026/11/julekjeks-appelsin-sjokolade': ('Norsk', 'Norwegian'),
    '2026/11/skinkefat-san-daniele-iberico-bellota': ('Spansk', 'Spanish'), '2026/11/pinnekjott-patatas-bravas': ('Spansk', 'Spanish'),
    '2021/04/pitabrd': ('Gresk', 'Greek'),
    '2017/12/laks-med-rdbetesalsa': ('Nordisk', 'Nordic'), '2018/03/sei-med-paprika-og-spinat': ('Nordisk', 'Nordic'),
    '2018/04/isgalt-med-gulerotpure-og-sopp': ('Nordisk', 'Nordic'), '2026/11/cote-de-boeuf-brokkolini-sjalottlok': ('Fransk', 'French'),
    '2026/11/secreto-iberico-jordskokk-sopp-pare-druekompott': ('Europeisk', 'European'),
    '2026/11/ostefat-comte-parmigiano-ossau-iraty': ('Europeisk', 'European'),
    '2018/02/kveite-med-squashmix': ('Nordisk', 'Nordic'),
    '2021/04/brownied': ('Amerikansk', 'American'),
    '2021/04/kanelboller-fungerer-egentlig-for-alle': ('Skandinavisk', 'Scandinavian'),
    '2026/11/kveite-crudo-grapefrukt-pasjonsfrukt': ('Italiensk', 'Italian'),
}
def cuisine_of(tags, cats, slug=None):
    if slug in CUISINE_SLUG: return CUISINE_SLUG[slug][0 if LANG == 'nb' else 1]
    """Kjøkken ut fra tagger (ellers kategori). Tom streng hvis uklart, så vi ikke gjetter."""
    l = [x.lower() for x in tags]
    for keys, nb, en in [(['thai'], 'Thai', 'Thai'), (['asiatisk'], 'Asiatisk', 'Asian'), (['meksikansk', 'taco'], 'Meksikansk', 'Mexican'),
                         (['italiensk', 'pasta', 'pizza'], 'Italiensk', 'Italian'), (['fransk'], 'Fransk', 'French'), (['middelhavet', 'middelhav'], 'Middelhavet', 'Mediterranean')]:
        if any(k in l for k in keys): return nb if LANG == 'nb' else en
    return ''
def classify(tags):
    l = [t.lower() for t in tags]
    if any(t in l for t in ['thai', 'asiatisk']): return 'asiatisk-thai'
    if any(t in l for t in ['fisk', 'sei', 'isgalte', 'rødspette']): return 'fisk-sjomat'
    if any(t in l for t in ['meksikansk', 'taco']): return 'meksikansk-taco'
    if any(t in l for t in ['italiensk', 'pasta']): return 'italiensk-pasta'
    if any(t in l for t in ['puré', 'grønnsaker']): return 'tilbehor-gront'
    if any(t in l for t in ['festmat', 'kjøtt']): return 'fest-kjott'
    return 'bakst-dessert'
MULTI_RULES = [
 ('asiatisk-thai', ['thai', 'asiatisk']),
 ('fisk-sjomat', ['fisk', 'sei', 'isgalte', 'rødspette', 'reker']),
 ('meksikansk-taco', ['meksikansk', 'taco']),
 ('italiensk-pasta', ['italiensk', 'pasta', 'pizza']),
 ('tilbehor-gront', ['puré', 'grønnsaker', 'tilbehør', 'salat']),
 ('fest-kjott', ['festmat', 'kjøtt']),
 ('bakst-dessert', ['brød', 'boller', 'dessert', 'brownies', 'sjokoladekake', 'kanelboller', 'pita', 'baguette']),
]
EXTRA_CATS = {'2018/01/steinbit-med-varlk-og-chili': ['asiatisk-thai']}  # slug -> ekstra kategorier i bloggen
def classify_all(tags, slug):
    """Alle kategorier en oppskrift hører til i bloggen (hovedkategori først). Kokeboken bruker bare hovedkategorien."""
    l = [t.lower() for t in tags]
    out = [classify(tags)]
    for slug_, words in MULTI_RULES:
        if slug_ not in out and any(w in l for w in words): out.append(slug_)
    for e in EXTRA_CATS.get(slug, []):
        if e not in out: out.append(e)
    return out
CREDIT = {'laks-med': 'Foto: BBC', 'ishavsrye': 'Foto: Food Network'}

RAW = json.load(open(ROOT / 'data/recipes.json'))
EN = json.load(open(ROOT / 'data/en.json', encoding='utf-8'))
recipes = []; by_slug = {}; site_order = []; new_first = []; fest_recs = []; listing = []
def prep(lang):
    """Setter globale data (oppskrifter, SEO, kategorier) for valgt språk."""
    global LANG, EXTRA, LANGDIR, NAME, recipes, by_slug, site_order, new_first, fest_recs, listing, SEO, CATS, CATMAP
    LANG = lang; EXTRA = 1 if lang == 'en' else 0; LANGDIR = 'en/' if lang == 'en' else ''
    NAME = 'Recipes' if lang == 'en' else 'Oppskrift'
    CATS = CATS_EN if lang == 'en' else CATS_NB; CATMAP = {c[0]: c for c in CATS}
    SEO = copy.deepcopy(SEO_NB)
    recipes = copy.deepcopy(RAW)
    for r in recipes:
        r['tags_nb'] = list(r['tags'])
        r['cat'] = classify(r['tags']); r['cats'] = classify_all(r['tags'], r['slug'])
        if lang == 'en':
            e = EN[r['slug']]
            for k in ('title', 'time', 'servings', 'note', 'tags', 'groups', 'steps'): r[k] = e[k]
            if 'equipment' in e: r['equipment'] = e['equipment']
            SEO[r['slug']] = dict(e['seo'])
        m = re.match(r'^(.*?)\s*\((.*)\)\s*$', r['title'])
        r['h1'], r['sub'] = (m.group(1), m.group(2)[0].upper() + m.group(2)[1:]) if m else (r['title'], '')
        r['credit'] = next((v for k, v in CREDIT.items() if k in r['slug']), '')
        r['flat'] = [i for g in r['groups'] for i in g['items']]
        r['steps_text'] = [re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', x) for x in r['steps'] if isinstance(x, str)]
    by_slug = {r['slug']: r for r in recipes}
    # barn_only (data/barn.json: "only": true): oppskriften finnes bare i Barnekokebok. Ikke i feed/Pinterest, forside, kategorier, søk, kokebok eller sitemap.
    for r in recipes: r['barn_only'] = bool(BARN.get(r['slug'], {}).get('only'))
    _pub = [r for r in recipes if not r['barn_only']]
    site_order = sorted(_pub, key=lambda r: (r['published'], r['title']))
    new_first = sorted(reversed(_pub), key=lambda r: r['published'], reverse=True)  # nyeste først (ved lik dato: sist lagt til først)
    # Festretter med egen oppskrift (uten bloggduplikat) vises som kort på forsiden og i kategoriene, med lenke rett til Fest-siden
    fest_recs = []
    for _m in _fest_data()['menus']:
        for _c in _m['courses']:
            rc = _c.get('recipe')
            if not rc or _c.get('blog'): continue
            tg = _c.get('tags', ['festmat']); txt = rc['time']['nb']; mn = fest_minutes(txt)
            if '+' in txt or not mn: mn = max(mn, 120)
            fest_recs.append({'slug': f'fest-{_m["id"]}-{_c["id"]}', 'href': f'fest/{_m["id"]}/{_c["id"]}/', 'img_name': _c.get('image'), 'title': _c['name'][lang], 'h1': _c['name'][lang], 'sub': '',
                              'tags': tg + [t('festmeny', 'feast menu'), _m['title'][lang]], 'cat': classify(tg), 'cats': classify_all(tg, ''),
                              'flat': [x[lang] for g in rc['groups'] for x in g['items']], 'steps_text': [x[lang] for x in rc['steps']],
                              'minutes': mn, 'time': rc['time'][lang], 'published': _m.get('published', '2026-11-01'), 'is_fest': True})
    listing = sorted(new_first + fest_recs, key=lambda r: r['published'], reverse=True)

def prefix(depth): return '../' * depth
def aprefix(depth): return '../' * (depth + EXTRA)
FCANON = {}
FMEM = {}
LINKRE = re.compile(r'\[([^\]]+)\]\(([^)]+)\)')
def LK(s, depth):
    """Escape + [tekst](slug) -> lenke til annen oppskrift."""
    return LINKRE.sub(lambda m: f'<a href="{url(m.group(2) + ".html", depth)}">{m.group(1)}</a>', E(s))
def url(path, depth):
    """Relativ lenke til en sti på nettstedet. path er f.eks. '2021/04/carnitas.html' eller 'kategori/fisk-sjomat/' eller ''."""
    if path.endswith('/') or path == '': path = path + DIRIDX
    return (prefix(depth) + path) or ('./' if depth == 0 else prefix(depth))
def img_url(u, size):
    if not u: return ''
    return re.sub(r'/(s\d+|w\d+-h\d+)/([^/]+)$', r'/s%d/\2' % size, u) if 'googleusercontent' in u else u
LOCAL = json.loads((ROOT / 'data/images.json').read_text(encoding='utf-8'))
_DIM_CACHE = {}
def _jpg_size(path):
    """Leser (bredde, høyde) fra JPEG-header uten eksterne biblioteker."""
    k = str(path)
    if k in _DIM_CACHE: return _DIM_CACHE[k]
    w = h = 0
    try:
        data = Path(path).read_bytes()
        i = 2
        while i < len(data) - 9:
            if data[i] != 0xFF: break
            m = data[i + 1]
            if m in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
                h, w = struct.unpack('>HH', data[i + 5:i + 9]); break
            if m == 0xD9 or m == 0xDA: break
            seg = struct.unpack('>H', data[i + 2:i + 4])[0]
            i += 2 + seg
    except Exception:
        pass
    _DIM_CACHE[k] = (w, h)
    return (w, h)
def _av(n): return hashlib.md5((ROOT / 'src' / n).read_bytes()).hexdigest()[:6]
def fest_img(n, size, depth):
    v = hashlib.md5((ROOT / f'src/img/{n}-{size}.jpg').read_bytes()).hexdigest()[:6]
    return aprefix(depth) + f'img/{n}-{size}.jpg?v={v}'
def local_img(r, size, depth=None):
    n = LOCAL.get(r['slug'])
    if not n: return None
    v = hashlib.md5((ROOT / f'src/img/{n}-{size}.jpg').read_bytes()).hexdigest()[:6]  # bryter hurtigbuffer når bildet byttes
    return (SITE + '/' if depth is None else aprefix(depth)) + f'img/{n}-{size}.jpg?v={v}'
def img_attrs(name, size, depth, sizes='', eager=False, high=False):
    """Returnerer src, srcset/sizes, width/height og loading/fetchpriority for lokalt bilde i src/img/."""
    u = fest_img(name, size, depth)
    w, h = _jpg_size(ROOT / f'src/img/{name}-{size}.jpg')
    parts = [f'src="{E(u)}"']
    p640, p1200 = ROOT / f'src/img/{name}-640.jpg', ROOT / f'src/img/{name}-1200.jpg'
    if sizes and p640.exists() and p1200.exists():
        parts.append(f'srcset="{E(fest_img(name, 640, depth))} 640w, {E(fest_img(name, 1200, depth))} 1200w"')
        parts.append(f'sizes="{E(sizes)}"')
    if w and h: parts.append(f'width="{w}" height="{h}"')
    if high: parts.append('fetchpriority="high"')
    if not eager and not high: parts.append('loading="lazy"')
    parts.append('decoding="async"')
    return ' '.join(parts)
def _clip(s, limit=155):
    """Klipper meta description pent ved ordgrense til maks `limit` tegn."""
    s = ' '.join(s.split())
    if len(s) <= limit: return s
    cut = s[:limit - 1].rsplit(' ', 1)[0].rstrip('.,;:–-')
    return cut + '…'
def iso_dur(mn): h, m = divmod(mn, 60); return 'PT' + (f'{h}H' if h else '') + (f'{m}M' if m else ('' if h else '0M'))
def fav_svg(): return '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M21 8.25c0-2.485-2.099-4.5-4.688-4.5-1.935 0-3.597 1.126-4.312 2.733-.715-1.607-2.377-2.733-4.313-2.733C5.1 3.75 3 5.765 3 8.25c0 7.22 9 12 9 12s9-4.78 9-12z"/></svg>'
ICON_BOOK = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/><path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"/><path d="M9 7h6"/><path d="M9 11h4"/></svg>'
ICON_DICE = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><rect x="2" y="2" width="20" height="20" rx="5"/><circle cx="8.5" cy="8.5" r="1.4" fill="currentColor"/><circle cx="15.5" cy="15.5" r="1.4" fill="currentColor"/><circle cx="15.5" cy="8.5" r="1.4" fill="currentColor"/><circle cx="8.5" cy="15.5" r="1.4" fill="currentColor"/></svg>'
ICON_SHARE = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="18" cy="5" r="3"/><circle cx="6" cy="12" r="3"/><circle cx="18" cy="19" r="3"/><line x1="8.59" y1="13.51" x2="15.42" y2="17.49"/><line x1="15.41" y1="6.51" x2="8.59" y2="10.49"/></svg>'
ICON_STAR = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2.5l2.93 5.94 6.56.95-4.74 4.62 1.12 6.53L12 17.45l-5.87 3.09 1.12-6.53-4.74-4.62 6.56-.95L12 2.5z"/></svg>'

SEO_NB = json.loads((ROOT / 'data/seo.json').read_text(encoding='utf-8')); SEO = SEO_NB
CFG = json.loads((ROOT / 'data/site.json').read_text(encoding='utf-8'))
RATINGS = json.loads((ROOT / 'data/ratings.json').read_text(encoding='utf-8')) if (ROOT / 'data/ratings.json').exists() else {}
BARN = json.loads((ROOT / 'data/barn.json').read_text(encoding='utf-8')) if (ROOT / 'data/barn.json').exists() else {}
TODAY = __import__('datetime').date.today().isoformat()

def share_btn():
    return f'<button type="button" class="btn btn-outline share-btn" id="shareBtn">{ICON_SHARE}<span>{t("Del", "Share")}</span></button>'

def ad_slot(key, child=False):
    ad, slot = CFG.get('adsense', ''), CFG.get(key, '')
    if PREVIEW or not (ad and slot): return ''
    lbl = t('Annonse', 'Advertisement')
    tfat = ' data-tag-for-age-treatment="child"' if child else ''
    return (f'<aside class="ad-slot no-print" aria-label="{lbl}"><span class="ad-label">{lbl}</span>'
            f'<ins class="adsbygoogle" style="display:block" data-ad-client="{E(ad)}" data-ad-slot="{E(slot)}" data-ad-format="auto" data-full-width-responsive="true"{tfat}></ins>'
            f'<script>(adsbygoogle=window.adsbygoogle||[]).push({{}});</script></aside>')

def rating_box(slug):
    st = RATINGS.get(slug) or {}
    avg, cnt = st.get('avg', 0), st.get('count', 0)
    api, key = CFG.get('rating_api', ''), CFG.get('rating_key', '')
    stars = ''.join(f'<button type="button" class="star-btn" data-star="{i}" aria-label="{t(f"Gi {i} av 5 stjerner", f"Rate {i} out of 5 stars")}">{ICON_STAR}</button>' for i in range(1, 6))
    if cnt:
        avg_s = str(round(float(avg), 1)).replace('.', t(',', '.'))
        meta = t(f'{avg_s} / 5 ({cnt} {"stemme" if cnt == 1 else "stemmer"})', f'{avg_s} / 5 ({cnt} {"rating" if cnt == 1 else "ratings"})')
    else:
        meta = t('Bli den første til å vurdere oppskriften', 'Be the first to rate this recipe')
    api_attr = (f' data-api="{E(api)}"' if api else '') + (f' data-key="{E(key)}"' if key else '')
    return (f'<section class="rating-box no-print" data-rating-slug="{E(slug)}" data-avg="{avg}" data-count="{cnt}"{api_attr} aria-labelledby="rate-h">'
            f'<div class="rating-head"><h2 class="serif" id="rate-h">{t("Likte du oppskriften?", "Did you like this recipe?")}</h2>'
            f'<p class="rating-meta" id="ratingMeta">{meta}</p></div>'
            f'<div class="stars" role="group" aria-label="{t("Gi 1 til 5 stjerner", "Rate 1 to 5 stars")}">{stars}</div></section>')

def tracking(no_ads=False):
    ga, ad = CFG.get('ga_id', ''), '' if no_ads else CFG.get('adsense', '')
    if not (ga or ad): return ''
    out = ''
    if ga:
        out += '<script>try{if(localStorage.getItem("oppskrift_no_track")==="1")window["ga-disable-' + ga + '"]=true;}catch(e){}window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}</script>\n'
        out += '<script async src="https://www.googletagmanager.com/gtag/js?id=' + ga + '"></script>\n<script>gtag("js",new Date());gtag("config","' + ga + '");</script>\n'
    if ad: out += f'<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={ad}" crossorigin="anonymous"></script>\n'
    return out

def other_lang_url(depth):
    p = CUR_PATH
    if p.endswith('index.html'): p = p[:-10] + DIRIDX
    return ('../' * (depth + 1) + p) if LANG == 'en' else ('../' * depth + 'en/' + p)

def head(title, desc, path, depth, extra='', og_img=None, og_type='website', canon=None, noindex=False, no_track=False, abs_assets=False, no_ads=False):
    global CUR_PATH
    CUR_PATH = path
    def pub(L): return SITE + ('/en/' if L == 'en' else '/') + (path[:-10] if path.endswith('index.html') else path)
    own_canon = canon is None
    canon = canon or pub(LANG)
    p = prefix(depth); ap = '/' if abs_assets else aprefix(depth)
    img = og_img or ''
    alts = ''
    if own_canon and path != '404.html':
        alts = f'<link rel="alternate" hreflang="nb" href="{pub("nb")}">\n<link rel="alternate" hreflang="en" href="{pub("en")}">\n<link rel="alternate" hreflang="x-default" href="{pub("nb")}">\n'
    robots = ''
    if noindex:
        robots = '<meta name="robots" content="noindex">\n' if path in ('404.html', 'stats/index.html') else '<meta name="robots" content="noindex, follow">\n'
    s_attr = ''
    if not no_track and not PREVIEW and CFG.get('rating_api'):
        s_attr = f' data-api="{E(CFG["rating_api"])}"' + (f' data-key="{E(CFG.get("rating_key", ""))}"' if CFG.get('rating_key') else '')
    return f'''<!doctype html>
<html lang="{LANG}" data-root="{p or './'}"{s_attr}>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)}</title>
<meta name="description" content="{E(_clip(desc))}">
{robots}<link rel="canonical" href="{E(canon)}">
<link rel="alternate" type="application/rss+xml" title="{t('Oppskrifter','Recipes')}" href="{t('/feed.xml','/en/feed.xml')}">
<meta name="p:domain_verify" content="1b58911ae4f6f53c37198d80fcaada08"/>
{alts}<meta property="og:site_name" content="{NAME}">
<meta property="og:type" content="{og_type}">
<meta property="og:title" content="{E(title)}">
<meta property="og:description" content="{E(_clip(desc))}">
<meta property="og:url" content="{E(canon)}">
<meta property="og:locale" content="{t('nb_NO', 'en_US')}">
{f'<meta property="og:image" content="{E(img)}">' if img else ''}
<meta name="theme-color" content="#FAF8F5">
<link rel="icon" href="{ap}favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@0,9..144,400;0,9..144,600;0,9..144,700;0,9..144,800;1,9..144,400&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{ap}style.css?v={_av("style.css")}">
{extra}
{'' if no_track else tracking(no_ads=no_ads)}</head>'''

def header(depth, active='overview'):
    ao = ' aria-current="page"' if active == 'overview' else ''
    ak = ' aria-current="page"' if active == 'kokebok' else ''
    af = ' aria-current="page"' if active == 'fest' else ''
    ab = ' aria-current="page"' if active == 'barn' else ''
    other = other_lang_url(depth)
    if LANG == 'en': sw = f'<span class="lang-on" aria-current="true" lang="en">EN</span><a class="lang-off" href="{other}" data-lang="nb" hreflang="nb" lang="nb" title="Norsk">NO</a>'
    else: sw = f'<span class="lang-on" aria-current="true" lang="nb">NO</span><a class="lang-off" href="{other}" data-lang="en" hreflang="en" lang="en" title="English">EN</a>'
    return f'''<header class="site-header no-print">
  <div class="wrap bar">
    <a class="brand" href="{url('', depth)}"><span class="brand-mark">{ICON_BOOK}</span><span><span class="brand-name">{NAME}</span><span class="brand-sub">{t('Oppskrifter inspirert av alt mulig','Recipes inspired by all sorts')}</span></span></a>
    <nav class="tabs" aria-label="{t('Visning','View')}"><a class="tab" href="{url('', depth)}"{ao}>{t('Oversikt','Overview')}</a><a class="tab tab-book" href="{url('kokebok/', depth)}"{ak}>{t('Kokebok','Cookbook')}</a><a class="tab tab-fest" href="{url('fest/', depth)}"{af}>{t('Fest','Feast')}</a><a class="tab tab-barn" href="{url('barn/', depth)}"{ab}>{t('Barn','Kids')}</a></nav>
    <nav class="bar-actions" aria-label="{t('Hovedmeny','Main menu')}">
      <span class="lang" role="group" aria-label="Språk / Language">{sw}</span>
      <button type="button" class="btn btn-ghost" id="favNav" title="{t('Vis lagrede favoritter','Show saved favorites')}">{fav_svg()}<span class="hide-sm">{t('Favoritter','Favorites')}</span><span class="count" id="favCount">0</span></button>
      <button type="button" class="btn btn-primary" id="randomBtn" title="{t('Trekk en tilfeldig middag','Pick a random dinner')}">{ICON_DICE}<span class="hide-sm">{t('Tilfeldig middag','Random dinner')}</span></button>
    </nav>
  </div>
</header>'''

def footer(depth):
    cats = ''.join(f'<a href="{url("kategori/" + c[0] + "/", depth)}">{E(c[1])}</a>' for c in CATS)
    return f'''<footer class="site-footer no-print">
  <div class="wrap foot">
    <div><strong class="serif">{NAME}</strong><span>{t(' – oppskrifter inspirert av alt mulig, testet og prøvd ut til jeg liker dem. Av ', ' – recipes inspired by all sorts, tested and tweaked until I like them. By ')}{AUTHOR}.</span></div>
    <nav class="foot-links" aria-label="{t('Kategorier','Categories')}"><a href="{url('', depth)}">{t('Alle oppskrifter','All recipes')}</a><a href="{url('kokebok/', depth)}">{t('Kokeboken','The cookbook')}</a><a href="{url('barn/', depth)}">{t('Barnekokebok','Kids cookbook')}</a>{cats}<a href="{url('personvern/', depth)}">{t('Personvern','Privacy')}</a></nav>
  </div>
</footer>
<div id="toast" class="toast no-print" role="status" aria-live="polite"></div>'''

def index_json(depth):
    data = [{'t': r['title'], 'u': r['slug'] + '.html'} for r in site_order] + [{'t': r['title'], 'u': r['href'], 's': r['slug'], 'f': 1} for r in fest_recs]
    return '<script id="recipe-index" type="application/json">' + json.dumps(data, ensure_ascii=False) + '</script>'

def card(r, depth, eager=False, high=False):
    link = url(r['href'] if r.get('is_fest') else r['slug'] + '.html', depth)
    prev = ', '.join(r['flat'][:3]) + (' …' if len(r['flat']) > 3 else '')
    search = ' '.join([r['title'], ' '.join(r['tags']), ' '.join(CATMAP[x][1] for x in r['cats']), ' '.join(r['flat']), ' '.join(r['steps_text'])]).lower()
    loc = r.get('img_name') if r.get('is_fest') else LOCAL.get(r['slug'])
    if loc:
        im_tag = f'<img {img_attrs(loc, 640, depth, sizes="(max-width:640px) 100vw, 400px", eager=eager, high=high)} alt="{E(r["title"])}" onerror="this.parentNode.classList.add(&quot;noimg&quot;);this.remove()">'
    else:
        im = img_url(r['image'], 640)
        fl = ' fetchpriority="high"' if high else ('' if eager else ' loading="lazy"')
        im_tag = f'<img src="{E(im)}" alt="{E(r["title"])}"{fl} decoding="async" onerror="this.parentNode.classList.add(&quot;noimg&quot;);this.remove()">' if im else ''
    is_barn = '1' if r['slug'] in BARN else '0'
    return f'''<article class="card" data-slug="{E(r['slug'])}" data-cat="{r['cat']}" data-cats="{' '.join(r['cats'])}" data-min="{r['minutes']}" data-barn="{is_barn}" data-date="{r['published']}" data-ord="{listing.index(r)}" data-title="{E(r['title'].lower())}" data-search="{E(search)}">
  <div class="card-img img-box">{im_tag}<span class="card-cat">{E(CATMAP[r['cat']][1])}</span></div>
  <button type="button" class="fav" data-fav="{E(r['slug'])}" aria-pressed="false" aria-label="{t('Lagre','Save')} {E(r['title'])} {t('i favoritter','to favorites')}">{fav_svg()}</button>
  <div class="card-body">
    <div class="card-meta">⏱ {E(r['time'])} · {len(r['flat'])} {t('ingredienser','ingredients')}</div>
    <h3><a class="stretch" href="{link}">{E(r['h1'])}</a></h3>
    {f'<div class="card-sub">{E(r["sub"])}</div>' if r['sub'] else ''}
    <p>{E(prev)}</p>
  </div>
</article>'''

def page_index():
    depth = 0
    n = len(listing)
    pills = ('<button type="button" class="pill active" data-cat="all">' + t('Alle', 'All') + ' <span>%d</span></button>') % n + ''.join(
        f'<button type="button" class="pill" data-cat="{c[0]}">{E(c[1])} <span>{sum(1 for r in listing if c[0] in r["cats"])}</span></button>' for c in CATS)
    chapters = ''.join(f'''<a class="chapter" href="{url("kategori/" + c[0] + "/", depth)}"><span class="roman">{ROMAN[i]}</span><h3>{E(c[1])}</h3><p>{E(c[2])}</p><span class="more">{sum(1 for r in listing if c[0] in r["cats"])} {t('oppskrifter','recipes')} →</span></a>''' for i, c in enumerate(CATS))
    fmenus = ''.join(f'<a class="fh-card" href="{url("fest/" + m["id"] + "/", depth)}"><span class="fh-kick">{E(m["kicker"][LANG])}</span><h3 class="serif">{E(m["title"][LANG])}</h3><p>{E(_clip(m["intro"][LANG], 110))}</p><span class="more">{t("7 retter, vin & preppeliste →", "7 courses, wine & prep list →")}</span></a>' for m in _fest_data()['menus'])
    ld = {'@context': 'https://schema.org', '@type': 'WebSite', 'name': NAME, 'url': SITE + '/', 'inLanguage': LANG,
          'description': t('Oppskrifter inspirert av alt mulig, testet og prøvd ut sånn at jeg liker dem.', 'Recipes inspired by all sorts, tested and tweaked until I like them.'), 'author': {'@type': 'Person', 'name': AUTHOR, 'url': SITE + '/'}}
    h = head(t('Oppskrifter: fisk, taco, thai og pasta | Oppskrift', 'Recipes: fish, tacos, Thai and pasta | Recipes'), t('Hjemmelagde oppskrifter på fisk og sjømat, thai, taco, pasta, brød og dessert. Alle testet hjemme, med tid, mengder og steg-for-steg.', 'Homemade recipes for fish and seafood, Thai, tacos, pasta, bread and dessert. All tested at home, with times, quantities and step-by-step instructions.'), 'index.html', depth,
             f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>')
    return h + f'''
<body class="page-home">
<a class="skip" href="#oppskrifter">{t('Hopp til oppskriftene','Skip to the recipes')}</a>
{header(depth)}
<main>
<section class="hero">
  <div class="wrap">
    <span class="eyebrow">{t('Oversikt &amp; søk','Overview &amp; search')}</span>
    <h1 class="serif">{t('Hva skal vi lage i dag?','What are we cooking today?')}</h1>
    <p class="lead">{t(f'Søk på råvarer, filtrer på kjøkken eller tid, eller bla kapittel for kapittel. {n} oppskrifter, alle testet hjemme.', f'Search by ingredient, filter by cuisine or time, or browse chapter by chapter. {n} recipes, all tested at home.')}</p>
    <div class="controls no-print">
      <label class="search"><span class="sr">{t('Søk i oppskrifter','Search recipes')}</span>
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="11" cy="11" r="8"/><path d="M21 21l-4.35-4.35"/></svg>
        <input type="search" id="q" placeholder="{t('Søk i tittel, ingredienser (lime, svineknoke, steinbit) eller steg …','Search title, ingredients (lime, pork hock, wolffish) or steps …')}" autocomplete="off"></label>
      <div class="toggles">
        <button type="button" class="btn btn-outline" id="quick" aria-pressed="false">⚡ {t('Under 30 min','Under 30 min')}</button>
        <button type="button" class="btn btn-outline" id="onlyBarn" aria-pressed="false">👩‍🍳 {t('For barn','For kids')}</button>
        <button type="button" class="btn btn-outline" id="onlyFav" aria-pressed="false"><span class="heart">♥</span> {t('Kun favoritter','Favorites only')}</button>
        <label class="sr" for="sort">{t('Sorter','Sort')}</label>
        <select id="sort" class="select"><option value="default">{t('Nyeste først','Newest first')}</option><option value="oldest">{t('Eldste først','Oldest first')}</option><option value="alpha">{t('Alfabetisk (A–Å)','Alphabetical (A–Z)')}</option><option value="quickest">{t('Raskest først','Quickest first')}</option></select>
      </div>
    </div>
    <div class="pills no-print" id="pills" role="group" aria-label="{t('Kjøkken','Cuisine')}">{pills}</div>
  </div>
</section>
<section class="wrap results" id="oppskrifter">
  <div class="results-bar"><p id="counter" aria-live="polite">{t(f'Viser {n} av {n} oppskrifter', f'Showing {n} of {n} recipes')}</p><button type="button" class="link-btn" id="reset" hidden>{t('Nullstill alle filtre','Reset all filters')}</button></div>
  <div class="grid" id="grid">
{chr(10).join(card(r, depth, eager=(i < 3), high=(i == 0)) for i, r in enumerate(listing))}
  </div>
  <div class="empty" id="empty" hidden><h2 class="serif">{t('Ingen oppskrifter funnet','No recipes found')}</h2><p>{t('Prøv å fjerne et filter eller søke på en annen ingrediens.','Try removing a filter or searching for a different ingredient.')}</p><button type="button" class="btn btn-primary" id="empty-reset">{t(f'Vis alle {n} oppskrifter', f'Show all {n} recipes')}</button></div>
  <p class="intro-bottom">{t('Her finner du norske hverdagsoppskrifter på fisk og sjømat, thai og asiatisk mat, taco og meksikansk, pasta og italiensk, samt hjemmebakt brød og dessert. Hver oppskrift har tilberedningstid, mengder du kan skalere og en fremgangsmåte du kan krysse av underveis.','Here you will find everyday recipes for fish and seafood, Thai and Asian food, tacos and Mexican, pasta and Italian, plus homemade bread and dessert. Every recipe has a cooking time, quantities you can scale and a method you can tick off as you go.')}</p>
  {ad_slot('ad_slot_home')}
</section>
<section class="fest-home-sec">
  <div class="wrap">
    <div class="fh-head"><div><span class="eyebrow">{t('Fest & middagsselskap','Feast & dinner parties')}</span><h2 class="serif">{t('Ferdige festmenyer med vin og preppeliste','Complete dinner party menus with wine & prep lists')}</h2><p class="lead">{t("Planlegger du nyttårsaften, bursdag, 17. mai eller middagsselskap? Her er ferdige 7-retters menyer der det meste lages dagen før.","Planning New Year's Eve or a dinner party? Complete seven-course menus where most of the work is done the day before.")}</p></div><a class="btn btn-outline" href="{url('fest/', depth)}">{t('Se alle festmenyer →','See all feast menus →')}</a></div>
    <div class="fh-grid">{fmenus}</div>
  </div>
</section>
<section class="chapters-sec">
  <div class="wrap"><h2 class="serif">{t('Bla i kapitler','Browse by chapter')}</h2><div class="chapters">{chapters}</div></div>
</section>
</main>
{footer(depth)}
{index_json(depth)}
<script src="{aprefix(depth)}app.js?v={_av("app.js")}" defer></script>
</body></html>'''

def page_category(c):
    depth = 2; slug, name, intro = c
    items = [r for r in listing if slug in r['cats']]
    ld = {'@context': 'https://schema.org', '@type': 'CollectionPage', 'name': name + ' – ' + NAME, 'url': f'{SITE}/{LANGDIR}kategori/{slug}/',
          'hasPart': [{'@type': 'Recipe', 'name': r['title'], 'url': f"{SITE}/{LANGDIR}{r['href'] if r.get('is_fest') else r['slug'] + '.html'}"} for r in items]}
    h = head(f"{name} – {t('oppskrifter','recipes')} | {NAME}", f"{intro} {len(items)} {t('oppskrifter','recipes')}.", f'kategori/{slug}/index.html', depth,
             f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>')
    return h + f'''
<body class="page-cat">
{header(depth)}
<main class="wrap results">
  <nav class="crumbs" aria-label="{t('Brødsmulesti','Breadcrumbs')}"><a href="{url('', depth)}">{t('Oppskrifter','Recipes')}</a><span>/</span><span>{E(name)}</span></nav>
  <h1 class="serif">{E(name)}</h1>
  <p class="lead">{E(intro)}</p>
  <div class="grid">{chr(10).join(card(r, depth, eager=(i < 3), high=(i == 0)) for i, r in enumerate(items))}</div>
  {ad_slot('ad_slot_home')}
</main>
{footer(depth)}
{index_json(depth)}
<script src="{aprefix(depth)}app.js?v={_av("app.js")}" defer></script>
</body></html>'''

def page_recipe(r):
    path = r['slug'] + '.html'; depth = r['slug'].count('/')
    cat = CATMAP[r['cat']]
    same = [x for x in site_order if x['cat'] == r['cat']]
    i = same.index(r); prv = same[i - 1] if i > 0 else None; nxt = same[i + 1] if i < len(same) - 1 else None
    rt = {t.lower() for t in r['tags']}
    def _score(x):
        return 2 * len(rt & {t.lower() for t in x['tags']}) + (1 if x['cat'] == r['cat'] else 0)
    related = sorted([x for x in site_order if x is not r], key=lambda x: -_score(x))[:3]
    big = local_img(r, 1200, depth) or img_url(r['image'], 1000)
    bigabs = local_img(r, 1200) or big
    seo = SEO[r['slug']]; desc = seo['d']
    if seo.get('y') and not r['servings']: r['servings'] = seo['y']
    ld = {'@context': 'https://schema.org', '@type': 'Recipe', 'name': r['title'], 'datePublished': r['published'], 'inLanguage': LANG,
          'author': {'@type': 'Person', 'name': AUTHOR, 'url': SITE + '/'}, 'description': desc, 'totalTime': iso_dur(r['minutes']), 'recipeCategory': CATMAP[r['cat']][1],
          'keywords': ', '.join(r['tags']), 'recipeIngredient': r['flat'],
          'recipeInstructions': [{'@type': 'HowToStep', 'name': t(f'Steg {i}', f'Step {i}'), 'text': s, 'url': f'{SITE}/{LANGDIR}{r["slug"]}.html#steg-{i}'} for i, s in enumerate(r['steps_text'], 1)]}
    _cu = cuisine_of(r['tags_nb'], r['cats'], r['slug'])
    if _cu: ld['recipeCuisine'] = _cu
    if bigabs: ld['image'] = [bigabs]
    if r['servings']: ld['recipeYield'] = r['servings']
    _rt = RATINGS.get(r['slug'])
    if _rt and _rt.get('count', 0) >= 1:
        ld['aggregateRating'] = {'@type': 'AggregateRating', 'ratingValue': round(float(_rt['avg']), 1), 'ratingCount': int(_rt['count']), 'bestRating': 5, 'worstRating': 1}
    if r['slug'] in BARN:
        ld['tool'] = [{'@type': 'HowToTool', 'name': x} for x in BARN[r['slug']]['tools'][LANG]]
    bc = {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': 1, 'name': t('Oppskrifter', 'Recipes'), 'item': SITE + '/' + LANGDIR},
        {'@type': 'ListItem', 'position': 2, 'name': cat[1], 'item': f'{SITE}/{LANGDIR}kategori/{cat[0]}/'},
        {'@type': 'ListItem', 'position': 3, 'name': r['h1']}]}
    h = head(f"{seo['t']} | {NAME}", desc, path, depth, f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>\n<script type="application/ld+json">{json.dumps(bc, ensure_ascii=False)}</script>', og_img=bigabs, og_type='article', canon=(f"{SITE}/{LANGDIR}{FCANON[r['slug']]}" if r['slug'] in FCANON else None))
    groups = ''
    for g in r['groups']:
        groups += (f'<h3 class="ing-group">{E(g["name"])}</h3>' if g['name'] else '') + '<ul class="ing-list">' + ''.join(
            f'<li><label><input type="checkbox" class="ing-cb"><span class="ing-text" data-orig="{E(x)}">{E(x)}</span></label></li>' for x in g['items']) + '</ul>' + (f'<p class="ing-note">{E(g["note"])}</p>' if g.get('note') else '')
    steps = ''; n = 0
    for s in r['steps']:
        if isinstance(s, dict): steps += f'<li class="step-head" role="presentation"><h3>{E(s["heading"])}</h3></li>'
        else: n += 1; steps += f'<li class="step" id="steg-{n}" tabindex="0" role="checkbox" aria-checked="false"><span class="num">{n}</span><p>{LK(s, depth)}</p></li>'
    chips = f'<span class="chip">⏱ {E(r["time"])}</span>' + (f'<span class="chip">{E(r["servings"])}</span>' if r['servings'] else '')
    tags = ''.join(f'<span class="tag">#{E(t)}</span>' for t in r['tags'])
    nav = ''
    if prv: nav += f'<a class="pn" href="{url(prv["slug"] + ".html", depth)}"><small>{t("← Forrige i kapittelet","← Previous in the chapter")}</small><span class="serif">{E(prv["h1"])}</span></a>'
    else: nav += '<span></span>'
    if nxt: nav += f'<a class="pn right" href="{url(nxt["slug"] + ".html", depth)}"><small>{t("Neste i kapittelet →","Next in the chapter →")}</small><span class="serif">{E(nxt["h1"])}</span></a>'
    loc = LOCAL.get(r['slug'])
    if loc:
        hero_img = f'<img {img_attrs(loc, 1200, depth, sizes="(max-width:900px) 100vw, 560px", eager=True, high=True)} alt="{E(r["title"])}" onerror="this.parentNode.classList.add(&quot;noimg&quot;);this.remove()">'
    else:
        hero_img = f'<img src="{E(big)}" alt="{E(r["title"])}" fetchpriority="high" decoding="async" onerror="this.parentNode.classList.add(&quot;noimg&quot;);this.remove()">' if big else ''
    equip_items = r.get('equipment') or []
    has_sponsored = any(item.get('sponsored', True) for item in equip_items)
    aff_href = url('personvern/', depth) + t('#annonselenker', '#affiliate-links')
    aff_top = f'<p class="aff-note">{t("Inneholder annonselenker.", "Contains affiliate links.")} <a href="{aff_href}">{t("Les mer", "Learn more")}</a></p>' if has_sponsored else ''
    equip_html = ''
    if equip_items:
        lis = ''
        for item in equip_items:
            rel = 'sponsored noopener noreferrer' if item.get('sponsored', True) else 'noopener noreferrer'
            note = f'<span>{E(item["note"])}</span>' if item.get('note') else ''
            lis += f'<li><a href="{E(item["url"])}" rel="{rel}" target="_blank">{E(item["name"])}</a>{note}</li>'
        equip_disc = f'<p class="aff-note">{t("Lenkene under er merket som annonselenker.", "Links below are marked as affiliate links.")}</p>' if has_sponsored else ''
        equip_html = f'<section class="equip-card no-print" aria-labelledby="equip-h"><h2 class="serif" id="equip-h">{t("Utstyr jeg bruker", "Equipment I use")}</h2>{equip_disc}<ul class="equip-list">{lis}</ul></section>'
    _fm = FMEM.get(r['slug'], [])
    fest_banner = ''
    if _fm:
        mid, mtitle, _ = _fm[0]
        fest_banner = f'<p class="fest-banner no-print">{t("Del av festmeny:", "Part of a feast menu:")} <a href="{url("fest/" + mid + "/", depth)}"><strong>{E(mtitle)}</strong> – {t("se alle rettene, vinmeny og preppeliste →", "see all courses, wine pairings & prep list →")}</a></p>'
    return h + f'''
<body class="page-recipe" data-slug="{E(r['slug'])}">
{header(depth)}
<main class="wrap recipe">
  <nav class="crumbs no-print" aria-label="{t('Brødsmulesti','Breadcrumbs')}"><a href="{url('', depth)}">{t('Oppskrifter','Recipes')}</a><span>/</span><a href="{url('kategori/' + cat[0] + '/', depth)}">{E(cat[1])}</a><span>/</span><span>{E(r['h1'])}</span></nav>
  <article>
  <div class="r-top">
    <figure class="r-img img-box">{hero_img}{f'<figcaption>{E(r["credit"])}</figcaption>' if r['credit'] and r['slug'] not in LOCAL else ''}</figure>
    <div class="r-head">
      <a class="cat-pill" href="{url('kategori/' + cat[0] + '/', depth)}">{E(cat[1])}</a>
      <h1 class="serif">{E(r['h1'])}</h1>
      {f'<p class="r-sub">{E(r["sub"])}</p>' if r['sub'] else ''}
      <div class="chips">{chips}</div>
      {aff_top}
      {fest_banner}
      {f'<p class="r-note">{LK(r["note"], depth)}</p>' if r['note'] else ''}
      <div class="tags">{tags}</div>
      <div class="r-actions no-print">
        <button type="button" class="btn btn-outline" id="cook" aria-pressed="false">☀ {t('Kokkemodus','Cook mode')}</button>
        {f'<a class="btn btn-barn" href="{url("barn/" + r["slug"] + ".html", depth)}">👩‍🍳 {t("Barnevisning","Kids mode")}</a>' if r['slug'] in BARN else ''}
        <button type="button" class="btn btn-outline fav-btn" data-fav="{E(r['slug'])}" aria-pressed="false">{fav_svg()}<span class="fav-label">{t('Lagre','Save')}</span></button>
        {share_btn()}
        <a class="btn btn-outline" href="{url('kokebok/' + r['slug'] + '.html', depth)}">{t('Åpne i kokeboken','Open in the cookbook')}</a>
        <button type="button" class="btn btn-outline" id="print">{t('Skriv ut','Print')}</button>
      </div>
    </div>
  </div>
  {ad_slot('ad_slot_top')}
  <div class="r-cols">
    <section class="ing-card" aria-labelledby="ing-h">
      <div class="ing-head"><h2 class="serif" id="ing-h">{t('Ingredienser','Ingredients')}</h2><span class="small">{len(r['flat'])} {t('stk','items')}</span></div>
      <div class="scale no-print" role="group" aria-label="{t('Skaler mengder','Scale quantities')}"><span>{t('Skaler:','Scale:')}</span>
        <button type="button" data-mult="0.5" aria-pressed="false">{t('0,5x','0.5x')}</button><button type="button" data-mult="1" aria-pressed="true">1x</button><button type="button" data-mult="1.5" aria-pressed="false">1,5x</button><button type="button" data-mult="2" aria-pressed="false">2x</button></div>
      {groups}
      <button type="button" class="btn btn-soft block no-print" id="copyList">{t('Kopier handleliste','Copy shopping list')}</button>
    </section>
    <section class="steps-card" aria-labelledby="steps-h">
      <div class="ing-head"><h2 class="serif" id="steps-h">{t('Fremgangsmåte','Method')}</h2><span class="small no-print">{t('Trykk på et steg for å krysse det av','Tap a step to tick it off')}</span></div>
      <ol class="steps">{steps}</ol>
    </section>
  </div>
  {equip_html}
  {rating_box(r['slug'])}
  {ad_slot('ad_slot_bottom')}
  </article>
  <nav class="pn-row no-print" aria-label="{t('Flere oppskrifter','More recipes')}">{nav}</nav>
  <section class="more no-print"><h2 class="serif">{t('Beslektede oppskrifter','Related recipes')}</h2><div class="grid">{chr(10).join(card(x, depth) for x in related)}</div></section>
</main>
{footer(depth)}
{index_json(depth)}
<script src="{aprefix(depth)}app.js?v={_av("app.js")}" defer></script>
</body></html>'''


ROMAN = ['I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X']
NUMW_NB = ['', 'ett', 'to', 'tre', 'fire', 'fem', 'seks', 'sju', 'åtte', 'ni', 'ti']
NUMW_EN = ['', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten']
FEATURED = '2021/04/carnitas'
# Kapittel i kokeboken kan avvike fra bloggens kategori for enkeltoppskrifter
KB_OVERRIDE = {'2018/04/rdspette-med-ingefr-og-soya': 'fisk-sjomat', '2026/11/havabbor-sashimi-soya-ingefaer-lime': 'fisk-sjomat'}
def kbcat(r): return KB_OVERRIDE.get(r['slug'], r['cat'])
def chap_of(r):
    return [c[0] for c in CATS].index(kbcat(r))

def page_kokebok():
    depth = 1
    feat = by_slug.get(FEATURED) or site_order[0]
    fd = SEO[feat['slug']]['d']
    fimg = local_img(feat, 1200, depth) or img_url(feat['image'], 1000)
    NUMW = NUMW_EN if LANG == 'en' else NUMW_NB
    jump = ''.join(f'<a href="#kapittel-{ROMAN[i]}">{t("Kapittel","Chapter")} {ROMAN[i]}: {E(c[1])}</a>' for i, c in enumerate(CATS))
    chaps = ''
    for i, c in enumerate(CATS):
        items = [r for r in site_order if kbcat(r) == c[0]]
        cards = ''
        for k, r in enumerate(items, 1):
            loc = LOCAL.get(r['slug'])
            if loc:
                kb_im = f'<img {img_attrs(loc, 640, depth, sizes="(max-width:640px) 100vw, 320px")} alt="{E(r["title"])}" onerror="this.parentNode.classList.add(&quot;noimg&quot;);this.remove()">'
            else:
                im = img_url(r['image'], 640)
                kb_im = f'<img src="{E(im)}" alt="{E(r["title"])}" loading="lazy" decoding="async" onerror="this.parentNode.classList.add(&quot;noimg&quot;);this.remove()">' if im else ''
            first = r['steps_text'][0] if r['steps_text'] else ''
            cards += f'''<article class="kb-card"><div class="kb-thumb img-box">{kb_im}</div>
  <div class="kb-card-body"><div class="kb-nr">{t('Nr.','No.')} {ROMAN[i]}.{k} · ⏱ {E(r['time'])}</div><h3><a class="stretch" href="{url('kokebok/' + r['slug'] + '.html', depth)}">{E(r['h1'])}</a></h3><p>{E(first)}</p><span class="kb-more">{len(r['flat'])} {t('ingredienser','ingredients')} · {t('Åpne bokoppslag →','Open book spread →')}</span></div></article>'''
        chaps += f'''<section id="kapittel-{ROMAN[i]}" class="kb-chapter"><div class="kb-chap-head"><div><span class="kb-eyebrow">{t('Kapittel','Chapter')} {ROMAN[i]}</span><h2 class="serif">{E(c[1])}</h2><p>{E(c[2])}</p></div><span class="kb-count">{len(items)} {t('oppskrifter','recipes')}</span></div><div class="kb-grid">{cards}</div></section>'''
    n = len(site_order)
    years = sorted({r['published'][:4] for r in site_order})
    kb_ld = {'@context': 'https://schema.org', '@type': 'ItemList', 'name': t('Kokeboken', 'The cookbook'), 'numberOfItems': n, 'itemListElement': [{'@type': 'ListItem', 'position': i, 'name': r['h1'], 'url': f"{SITE}/{LANGDIR}{r['slug']}.html"} for i, r in enumerate(site_order, 1)]}
    floc = LOCAL.get(feat['slug'])
    fimg_tag = f'<img {img_attrs(floc, 1200, depth, sizes="(max-width:900px) 100vw, 560px", eager=True, high=True)} alt="{E(feat["title"])}">' if floc else (f'<img src="{E(fimg)}" alt="{E(feat["title"])}" fetchpriority="high" decoding="async">' if fimg else '')
    h = head(t(f'Kokeboken – {n} oppskrifter i {NUMW[len(CATS)]} kapitler | ', f'The cookbook – {n} recipes in {NUMW[len(CATS)]} chapters | ') + NAME,
             t(f'Kokeboken samler {n} hjemmetestede oppskrifter i {NUMW[len(CATS)]} kapitler. Les dem som bokoppslag med ingredienser og fremgangsmåte side om side.',
               f'The cookbook collects {n} home-tested recipes in {NUMW[len(CATS)]} chapters. Read them as book spreads with ingredients and method side by side.'),
             'kokebok/index.html', depth, extra='<script type="application/ld+json">' + json.dumps(kb_ld, ensure_ascii=False) + '</script>')
    return h + f'''
<body class="kb kb-index">
{header(depth, 'kokebok')}
<main>
<div class="kb-mast"><div class="wrap">
  <div class="kb-strip"><span class="kb-strong">{n} {t('utvalgte oppskrifter · Samlet utgave','selected recipes · Collected edition')}</span><span>{NAME} – {t('kokebok','cookbook')}</span><span>{years[0]} – {years[-1]}</span></div>
  <div class="kb-title"><h1 class="serif">{t('Kokeboken','The cookbook')}</h1><p class="serif">{t(f'En kuratert samling av hverdagsfavoritter, langtidskokte klassikere og hjemmebakst, ordnet i {NUMW[len(CATS)]} kapitler.', f'A curated collection of everyday favorites, slow-cooked classics and home baking, arranged in {NUMW[len(CATS)]} chapters.')}</p></div>
  <nav class="kb-jump" aria-label="{t('Kapitler','Chapters')}">{jump}</nav>
</div></div>
<div class="wrap kb-main">
  <section class="kb-hero">
    <a class="kb-hero-img img-box" href="{url('kokebok/' + feat['slug'] + '.html', depth)}" aria-label="{E(feat['h1'])}">{fimg_tag}</a>
    <div class="kb-hero-text"><span class="kb-badge">{t('Ukens utvalgte oppskrift','Featured recipe')}</span>
      <h2 class="serif"><a href="{url('kokebok/' + feat['slug'] + '.html', depth)}">{E(feat['h1'])}</a></h2>
      <p>{E(fd)}</p>
      <div class="kb-hero-meta"><span>⏱ {E(feat['time'])}</span><span>{E(feat['servings']) if feat['servings'] else ''}</span><span>{len(feat['flat'])} {t('ingredienser','ingredients')}</span></div>
      <a class="btn btn-dark" href="{url('kokebok/' + feat['slug'] + '.html', depth)}">{t('Les oppskrift i bokvisning →','Read the recipe as a book spread →')}</a></div>
  </section>
  {chaps}
</div>
</main>
{footer(depth)}
{index_json(depth)}
<script src="{aprefix(depth)}app.js?v={_av("app.js")}" defer></script>
</body></html>'''

def page_book(r):
    depth = r['slug'].count('/') + 1
    path = 'kokebok/' + r['slug'] + '.html'
    ci = chap_of(r); cat = CATS[ci]
    same = [x for x in site_order if kbcat(x) == kbcat(r)]
    pos = same.index(r)
    prv = same[pos - 1] if pos > 0 else None; nxt = same[pos + 1] if pos < len(same) - 1 else None
    big = local_img(r, 1200, depth) or img_url(r['image'], 1000)
    seo = SEO[r['slug']]
    groups = ''
    for g in r['groups']:
        groups += (f'<h3 class="ing-group">{E(g["name"])}</h3>' if g['name'] else '') + '<ul class="ing-list">' + ''.join(
            f'<li><label><input type="checkbox" class="ing-cb"><span class="ing-text" data-orig="{E(x)}">{E(x)}</span></label></li>' for x in g['items']) + '</ul>' + (f'<p class="ing-note">{E(g["note"])}</p>' if g.get('note') else '')
    steps = ''; n = 0
    for s_ in r['steps']:
        if isinstance(s_, dict): steps += f'<h3 class="bk-sub">{E(s_["heading"])}</h3>'
        else:
            n += 1
            steps += f'<p class="bk-first">{LK(s_, depth)}</p>' if n == 1 else f'<div class="bk-step"><span class="bk-n serif">{n}.</span><p>{LK(s_, depth)}</p></div>'
    tags = ''.join(f'<span class="tag">#{E(t)}</span>' for t in r['tags'])
    pn = ''
    pn += f'<a class="pn" href="{url("kokebok/" + prv["slug"] + ".html", depth)}"><small>{t("← Forrige i kapittelet","← Previous in the chapter")}</small><span class="serif">{E(prv["h1"])}</span></a>' if prv else '<span></span>'
    pn += f'<a class="pn right" href="{url("kokebok/" + nxt["slug"] + ".html", depth)}"><small>{t("Neste i kapittelet →","Next in the chapter →")}</small><span class="serif">{E(nxt["h1"])}</span></a>' if nxt else ''
    h = head(f"{r['h1']} | {NAME}", seo['d'], path, depth, og_img=(local_img(r, 1200) or big), og_type='article', canon=(f"{SITE}/{LANGDIR}{FCANON[r['slug']]}" if r['slug'] in FCANON else f"{SITE}/{LANGDIR}{r['slug']}.html"), noindex=True)
    loc = LOCAL.get(r['slug'])
    bk_img = f'<img {img_attrs(loc, 1200, depth, sizes="(max-width:900px) 100vw, 480px", eager=True, high=True)} alt="{E(r["title"])}" onerror="this.parentNode.classList.add(&quot;noimg&quot;);this.remove()">' if loc else (f'<img src="{E(big)}" alt="{E(r["title"])}" fetchpriority="high" decoding="async" onerror="this.parentNode.classList.add(&quot;noimg&quot;);this.remove()">' if big else '')
    return h + f'''
<body class="kb kb-book" data-slug="{E(r['slug'])}">
{header(depth, 'kokebok')}
<main class="wrap kb-main">
  <div class="kb-top no-print">
    <a class="btn btn-soft" href="{url('kokebok/', depth)}">{t('← Tilbake til innholdsfortegnelsen','← Back to the table of contents')}</a>
    <div class="kb-top-r"><span class="kb-eyebrow hide-sm">{t('Kapittel','Chapter')} {ROMAN[ci]}: {E(cat[1])}</span>
      <button type="button" class="btn btn-outline fav-btn" data-fav="{E(r['slug'])}" aria-pressed="false">{fav_svg()}<span class="fav-label">{t('Lagre','Save')}</span></button>
      {share_btn()}
      <button type="button" class="btn btn-outline" id="print">{t('Skriv ut','Print')}</button></div>
  </div>
  <article class="kb-spread">
    <div class="kb-left">
      <figure class="kb-fig img-box">{bk_img}</figure>
      <div class="kb-meta"><span class="kb-cat">{E(cat[1])}</span><span>⏱ {E(r['time'])}</span>{f"<span>· {E(r['servings'])}</span>" if r['servings'] else ''}</div>
      <div class="ing-head"><h2 class="serif">{t('Ingredienser','Ingredients')}</h2><span class="small">{len(r['flat'])} {t('stk','items')}</span></div>
      <div class="scale no-print" role="group" aria-label="{t('Skaler mengder','Scale quantities')}"><span>{t('Skaler:','Scale:')}</span>
        <button type="button" data-mult="0.5" aria-pressed="false">{t('0,5x','0.5x')}</button><button type="button" data-mult="1" aria-pressed="true">1x</button><button type="button" data-mult="1.5" aria-pressed="false">1,5x</button><button type="button" data-mult="2" aria-pressed="false">2x</button></div>
      {groups}
      <button type="button" class="btn btn-soft block no-print" id="copyList">{t('Kopier handleliste','Copy shopping list')}</button>
    </div>
    <div class="kb-right">
      <div class="kb-eyebrow kb-terra">{t('Kapittel','Chapter')} {ROMAN[ci]} · {t('Oppskrift','Recipe')} {pos + 1} {t('av','of')} {len(same)}</div>
      <h1 class="serif">{E(r['h1'])}</h1>
      {f'<p class="r-sub">{E(r["sub"])}</p>' if r['sub'] else ''}
      <div class="tags kb-tags">{tags}</div>
      <h2 class="serif kb-h2">{t('Fremgangsmåte','Method')}</h2>
      <div class="bk-steps">{steps}</div>
      <p class="kb-link no-print"><a href="{url(r['slug'] + '.html', depth)}">{t('Se oppskriften i vanlig visning (med kokkemodus)','See the recipe in the regular view (with cook mode)')}</a></p>
      <nav class="pn-row no-print" aria-label="{t('Flere oppskrifter','More recipes')}">{pn}</nav>
    </div>
  </article>
  {rating_box(r['slug'])}
</main>
{footer(depth)}
{index_json(depth)}
<script src="{aprefix(depth)}app.js?v={_av("app.js")}" defer></script>
</body></html>'''

FEST_FONT = '<link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;700&display=swap" rel="stylesheet">\n'
FEST_FONT_HAV = '<link href="https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@0,400;0,500;1,400;1,500&display=swap" rel="stylesheet">\n'
FEST_FONT_VAR = '<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,400;0,500;1,400;1,500&display=swap" rel="stylesheet">\n'
def _fest_font(th): return {'modern': FEST_FONT, 'var': FEST_FONT_VAR, 'hav': FEST_FONT_HAV}.get(th, '')
def _fest_data(): return json.loads((ROOT / 'data/fest.json').read_text(encoding='utf-8'))

def _recipe_html(rc):
    L = LANG
    gs = ''
    for g in rc['groups']:
        nm = g['name'][L]
        gs += (f'<h4>{E(nm)}</h4>' if nm else '') + '<ul>' + ''.join(f'<li>{E(i[L])}</li>' for i in g['items']) + '</ul>'
    st = ''.join(f'<li>{E(x[L])}</li>' for x in rc['steps'])
    return f'''<p class="fest-rec-note">{E(rc['note'][L])}</p><div class="fest-rec-cols"><div><h3 class="serif">{t('Ingredienser', 'Ingredients')}</h3>{gs}</div><div><h3 class="serif">{t('Fremgangsmåte', 'Method')}</h3><ol>{st}</ol></div></div>'''


FEST_SEO = {
    'elegant-tapas': {
        'nb': ('Tapasmeny til selskap – 7 retter med vin', 'Komplett 7-retters tapasmeny til middagsselskap og nyttårsaften: sashimi, crudo, dorade, secreto, côte de bœuf, vinmeny og preppeliste.'),
        'en': ('Tapas dinner party menu – 7 courses with wine', 'Complete seven-course tapas dinner party menu with recipes, wine pairings for every course and a make-ahead prep list.'),
    },
    'hav-og-storfe': {
        'nb': ('Høstmeny – 7 retter med vin og preppeliste', '7-retters høstmeny og festmeny til middagsselskap: sjømat og storfe med oppskrifter, vinmeny og preppeliste du kan lage dagen før.'),
        'en': ('Autumn feast menu – 7 courses with wine', 'Seven-course autumn dinner party menu with seafood and beef: recipes, wine pairings and a make-ahead prep list.'),
    },
    'moderne-kjokken': {
        'nb': ('Gourmetmeny – 7 retter du lager på forhånd', 'Moderne 7-retters festmeny til middagsselskap: oppskrifter, vinmeny og detaljert preppeliste så du kan sitte ved bordet med gjestene.'),
        'en': ('Modern tasting menu – 7 courses with wine', 'Modern seven-course tasting menu for dinner parties with recipes, wine pairings and a make-ahead prep list.'),
    },
    'nyttar': {
        'nb': ('Nyttårsmeny – 5 retter med vin og preppeliste', 'Nyttårsmeny med fem retter: gravd ørret på chips, stekte kamskjell, soppconsommé, helstekt ytrefilet og pannacotta, med vintype til hver rett og preppeliste.'),
        'en': ('New Year\'s Eve menu – 5 courses with wine', 'Five-course New Year\'s Eve menu: cured trout on chips, seared scallops, mushroom consommé, whole roast beef tenderloin and panna cotta, with wine styles and a make-ahead prep list.'),
    },
    'var': {
        'nb': ('Vårmeny – 7 retter med vin og preppeliste', 'Frisk 7-retters vårmeny til 17. mai og vårens middagsselskaper: oppskrifter, vinmeny til hver rett og preppeliste for dagen før.'),
        'en': ('Spring dinner party menu – 7 courses with wine', 'Fresh seven-course spring dinner party menu with recipes, wine pairings for each dish and a make-ahead prep list.'),
    },
}

def _fest_course_title(name):
    """Tittel for festrett: legger til «oppskrift og vin» bare hvis hele <title> holder seg under ca. 60 tegn."""
    opts = ([f'{name} – oppskrift og vin', f'{name} – oppskrift'] if LANG == 'nb' else [f'{name} – recipe & wine', f'{name} – recipe']) + [name]
    for o in opts:
        if len(o) + 3 + len(NAME) <= 60: return o
    return name

def fest_membership():
    """slug (bloggoppskrift) -> liste av (menu_id, menu_title, course_id) for intern lenking."""
    out = {}
    for _m in _fest_data()['menus']:
        for _c in _m['courses']:
            slugs = list(_c.get('blog', [])) + [l['slug'] for l in _c.get('links', [])]
            for _s in slugs:
                out.setdefault(_s, []).append((_m['id'], _m['title'][LANG], _c['id']))
    # Jordskokkpuré inngår som tilbehør i secreto-iberico i Elegant tapas
    for _m in _fest_data()['menus']:
        if _m['id'] == 'elegant-tapas':
            out.setdefault('2026/11/jordskokkpure', []).append((_m['id'], _m['title'][LANG], 'secreto'))
    return out

def fest_canon():
    """slug (bloggoppskrift) -> sti til tilsvarende Fest-side, så bloggsiden peker til Fest som kanonisk."""
    out = {}
    for _m in _fest_data()['menus']:
        for _c in _m['courses']:
            for _s in _c.get('blog', []): out.setdefault(_s, f'fest/{_m["id"]}/{_c["id"]}/')
    return out
def fest_abs(n, size):
    v = hashlib.md5((ROOT / f'src/img/{n}-{size}.jpg').read_bytes()).hexdigest()[:6]
    return f'{SITE}/img/{n}-{size}.jpg?v={v}'
def fest_minutes(txt):
    """Grov tolkning av norsk tidstekst («1 time 30 minutter», «3 t 45 min», «2–2½ t»); deler etter «+» ignoreres. Ved intervall brukes øvre grense."""
    txt = txt.split('+')[0].replace('½', '.5'); mn = 0
    mh = re.search(r'(\d+(?:\.\d+)?)(?:\s*[–-]\s*(\d+(?:\.\d+)?))?\s*(?:timer|time|t)\b', txt); mm = re.search(r'(\d+)\s*(?:minutter|min)\b', txt)
    if mh: mn += round(float(mh.group(2) or mh.group(1)) * 60)
    if mm: mn += int(mm.group(1))
    return mn
def fest_short(names, limit=150):
    out = ''
    for n in names:
        nxt = (out + ', ' if out else '') + n
        if len(nxt) > limit: break
        out = nxt
    return out

def page_fest():
    """Oversikt over festmenyene: klikkbare kort."""
    depth = 1
    F = _fest_data()
    cards = ''
    for m in F['menus']:
        ims = []
        for c in m['courses']:
            nm = c.get('image')
            if not nm:
                for l in c['links']:
                    r = by_slug.get(l['slug'])
                    if r and LOCAL.get(r['slug']): nm = LOCAL[r['slug']]; break
            ims.append(nm)
        cells = ''.join(f'<span class="fc-cell{" fc-big" if k == 0 else ""}">' + (f'<img {img_attrs(nm, 640, depth)} alt="">' if nm else '') + '</span>' for k, nm in enumerate(ims[:7]))
        small = len(ims) <= 5  # 5 retter: stor + 2x2 små, ingen tomme ruter
        if not small: cells += '<span class="fc-cell"></span>' * max(0, 7 - len(ims[:7]))
        cover = f'<span class="fest-cover"><span class="serif">{" · ".join(ROMAN[:len(ims)])}</span></span>' if not any(ims) else f'<span class="fest-collage{" fc-n5" if small else ""}">{cells}</span>'
        cards += f'<a class="fest-card th-{m.get("theme","tapas")}-card" href="{url("fest/" + m["id"] + "/", depth)}">{cover}<span class="fest-card-body"><span class="fest-kicker-d">{E(m["kicker"][LANG])}</span><span class="fest-card-t serif">{E(m["title"][LANG])}</span></span></a>'
    ld = {'@context': 'https://schema.org', '@type': 'CollectionPage', 'name': t('Festmenyer', 'Feast menus'), 'url': f'{SITE}/{LANGDIR}fest/',
          'hasPart': [{'@type': 'ItemList', 'name': m['title'][LANG], 'url': f'{SITE}/{LANGDIR}fest/{m["id"]}/'} for m in F['menus']]}
    h = head(t('Festmeny til middagsselskap – 5- og 7-retters med vin | ', 'Dinner party menus – 5- and 7-course menus with wine | ') + NAME,
             t('Ferdige festmenyer til nyttårsaften, 17. mai og middagsselskap: oppskrifter, vinmeny og preppeliste for dagen før.', 'Complete dinner party menus for New Year\'s Eve, celebrations and spring: recipes, wine pairings and make-ahead prep lists.'),
             'fest/index.html', depth, extra='<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + '</script>\n' + FEST_FONT + FEST_FONT_VAR + FEST_FONT_HAV)
    return h + f'''
<body class="kb">
{header(depth, 'fest')}
<main>
  <div class="fest-hero fest-hero-s"><div class="wrap"><span class="fest-kicker">{t('Fest', 'Feast')}</span><h1 class="serif">{t('Ulike festmenyer', 'Different feast menus')}</h1><span class="fest-orn" aria-hidden="true"></span><p>{t('Komplette festmenyer med fem til syv retter til middagsselskap. Hver rett har oppskrift og forslag til vintype, og du kan skalere mengdene og bruke kokkemodus mens du lager maten. Menyene kan gjennomføres mens du selv sitter til bords, for det meste gjøres i forkant, og hver meny har en preppeliste.', 'Complete five- to seven-course feast menus for dinner parties. Every dish has a recipe and a suggested wine style, and you can scale the quantities and use cook mode while you cook. The menus can be run while you are seated at the table yourself: most of the work is done ahead, and every menu has a prep list.')}</p></div></div>
  <div class="wrap fest-wrap fest-wide"><div class="fest-cards">{cards}</div></div>
</main>
{footer(depth)}
{index_json(depth)}
<script src="{aprefix(depth)}app.js?v={_av("app.js")}" defer></script>
</body></html>'''

def page_fest_menu(m):
    depth = 2
    th = m.get('theme', 'tapas')
    items = ''
    for i, c in enumerate(m['courses'], 1):
        rs = [by_slug[l['slug']] for l in c['links'] if l['slug'] in by_slug]
        nm = c.get('image') or next((LOCAL[r['slug']] for r in rs if LOCAL.get(r['slug'])), None)
        own = f'fest/{m["id"]}/{c["id"]}/' if c.get('recipe') else None
        target = url(own, depth) if own else (url(rs[0]['slug'] + '.html', depth) if rs else None)
        pic = f'<a class="fest-pic img-box" href="{target}" tabindex="-1" aria-hidden="true"><img {img_attrs(nm, 1200, depth, sizes="(max-width:900px) 100vw, 520px", eager=(i == 1), high=(i == 1))} alt=""></a>' if nm and target else ''
        lk = ''.join(f'<a href="{url(l["slug"] + ".html", depth)}">{E(l["label"][LANG])}</a>' for l in c['links'] if l['slug'] in by_slug)
        if own: lk = f'<a href="{url(own, depth)}">{t("Oppskrift", "Recipe")}</a>'
        wine = f'<p class="fest-wine"><span>{t("Vin", "Wine")}</span>{E(c["wine"][LANG])}</p>' if c.get('wine') else ''
        nr = ROMAN[i-1] if th == 'tapas' else f'{i:02d}'
        items += f'<li class="fest-course{" has-pic" if pic else ""}">{pic}<div class="fest-txt"><span class="fest-nr serif">{nr}</span><span class="fest-eye">{E(c["eyebrow"][LANG])}</span><h3 class="serif">{E(c["name"][LANG])}</h3><p>{E(c["desc"][LANG])}</p>{wine}<div class="fest-links">{lk}</div></div></li>'
    dt = m['date'][LANG]
    n_c = len(m['courses'])
    jump_links = [f'<a href="#meny">{t(f"Meny ({n_c} retter)", f"Menu ({n_c} courses)")}</a>']
    # Flaskeforslag vises bare i 6 måneder etter bottles_checked (pris/årgang/lager går ut på dato)
    try: show_bottles = (datetime.date.today() - datetime.date.fromisoformat(m.get('bottles_checked', '1970-01-01'))).days <= 183
    except ValueError: show_bottles = False
    bottle_note = ''
    if show_bottles:
        _d = datetime.date.fromisoformat(m['bottles_checked'])
        _mn = ['januar','februar','mars','april','mai','juni','juli','august','september','oktober','november','desember'][_d.month-1]
        _me = ['January','February','March','April','May','June','July','August','September','October','November','December'][_d.month-1]
        bottle_note = f' {t(f"Flaskeforslag fra Vinmonopolet, sjekket {_mn} {_d.year}. Pris og lager kan ha endret seg.", f"Bottle suggestions from Vinmonopolet, checked {_me} {_d.year}. Price and availability may have changed.")}'
    wines = [(ROMAN[i-1] if th == 'tapas' else f'{i:02d}', c['name'][LANG], c['wine'][LANG] + (f' · {t("Flaskeforslag", "Bottle suggestion")}: {c["bottle"]}' if show_bottles and c.get('bottle') else ''), f'fest/{m["id"]}/{c["id"]}/' if c.get('recipe') else None) for i, c in enumerate(m['courses'], 1) if c.get('wine')]
    wine_sec = ''
    if wines:
        jump_links.append(f'<a href="#vinmeny">{t("Vinmeny", "Wine pairings")}</a>')
        wrows = ''
        for nr, nm, w, u_ in wines:
            lbl = f'<a href="{url(u_, depth)}">{E(nm)}</a>' if u_ else E(nm)
            wrows += f'<li><span class="fw-nr serif">{nr}</span><div><strong>{lbl}</strong><p>{E(w)}</p></div></li>'
        wine_sec = f'<section id="vinmeny" class="fest-subsec"><h2 class="serif">{t("Vinmeny til kvelden", "Wine pairings for the evening")}</h2><p class="prep-sub">{t("Samlet oversikt over vintypene til alle rettene.", "Complete overview of wine styles for all the courses.")}{bottle_note}</p><ol class="fest-wine-list">{wrows}</ol></section>'
    prep = ''
    if m.get('prep'):
        jump_links.append(f'<a href="#preppeliste">{t("Preppeliste (lag på forhånd)", "Prep list (make ahead)")}</a>')
        secs = [('days', t('Dagen før / flere dager før', 'The day before / several days ahead'), t('Kan lages i god tid.', 'Can be made well in advance.')),
                ('before', t('Før middag', 'Before dinner'), t('Alt som kan gjøres før gjestene kommer: kutting, marinader, saktestekt og lignende.', 'Everything that can be done before the guests arrive: cutting, marinades, slow-cooking and the like.')),
                ('during', t('Under middagen', 'During dinner'), t('Det som gjøres siste liten, rett som servert.', 'What is done at the last minute, course by course.'))]
        body = ''.join(f'<h3 class="serif prep-h">{h}</h3><p class="prep-sub">{sub}</p><ul class="prep-list">' + ''.join(f'<li><label><input type="checkbox" class="ing-cb"><span><strong>{E(x["c"][LANG])}.</strong> {E(x[LANG])}</span></label></li>' for x in m['prep'][k]) + '</ul>' for k, h, sub in secs)
        prep = f'<section id="preppeliste" class="fest-subsec"><h2 class="serif">{t("Preppeliste – forbered på forhånd", "Prep list – make ahead")}</h2><p class="prep-sub">{t("Kryss av underveis. Det meste gjøres dagen før og før gjestene kommer.", "Tick off as you go. Most of the work is done the day before and before guests arrive.")}</p>{body}</section>'
    jump = f'<nav class="fest-jump no-print" aria-label="{t("Hopp i menyen", "Jump in menu")}">' + ''.join(jump_links) + '</nav>'
    sec = f'''<section class="fest-menu">
  <div class="fest-hero"><div class="wrap"><span class="fest-kicker">{E(m["kicker"][LANG])}{(" · " + E(dt)) if dt else ""}</span><h1 class="serif">{E(m["title"][LANG])}</h1><span class="fest-orn" aria-hidden="true"></span><p>{E(m["intro"][LANG])}</p><p class="fest-note">{t("Menyer du kan gjennomføre mens du selv sitter til bords. Det meste gjøres i forkant.", "Menus you can pull off while you are seated at the table yourself. Most of it is done ahead.")}</p></div></div>
  <div class="wrap fest-wrap">{jump}<div id="meny"><ol class="fest-list">{items}</ol></div>{wine_sec}{prep}<p class="fest-end serif">{t("Velbekomme", "Bon appétit")}</p><p class="fest-back"><a href="{url('fest/', depth)}">← {t('Alle menyer', 'All menus')}</a></p></div>
</section>'''
    names = [c['name'][LANG] for c in m['courses']]
    il = []
    for i, c in enumerate(m['courses'], 1):
        if c.get('recipe'): u_ = f'{SITE}/{LANGDIR}fest/{m["id"]}/{c["id"]}/'
        else:
            rs_ = [by_slug[l['slug']] for l in c['links'] if l['slug'] in by_slug]; u_ = f'{SITE}/{LANGDIR}{rs_[0]["slug"]}.html' if rs_ else None
        il.append({'@type': 'ListItem', 'position': i, 'name': c['name'][LANG], **({'url': u_} if u_ else {})})
    ld = {'@context': 'https://schema.org', '@type': 'ItemList', 'name': t(f'{m["title"][LANG]}: {len(m["courses"])}-retters festmeny', f'{m["title"][LANG]}: {len(m["courses"])}-course feast menu'), 'description': m['intro'][LANG], 'numberOfItems': len(il), 'itemListElement': il}
    bc = {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': 1, 'name': t('Fest', 'Feast'), 'item': f'{SITE}/{LANGDIR}fest/'},
        {'@type': 'ListItem', 'position': 2, 'name': m['title'][LANG]}]}
    mimg = next((fest_abs(c['image'], 1200) for c in m['courses'] if c.get('image')), None)
    fseo = FEST_SEO.get(m['id'], {}).get(LANG)
    mt = (fseo[0] + ' | ' + NAME) if fseo else (t(f'{m["title"][LANG]} – {len(m["courses"])}-retters festmeny | ', f'{m["title"][LANG]} – {len(m["courses"])}-course feast menu | ') + NAME)
    md = fseo[1] if fseo else (t(f'{len(m["courses"])}-retters festmeny: ', f'{len(m["courses"])}-course feast menu: ') + fest_short(names, 95) + t('. Oppskrifter og vin til hver rett.', '. Recipes and wine for each dish.'))
    h = head(mt, md,
             f'fest/{m["id"]}/index.html', depth, extra='<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + '</script>\n<script type="application/ld+json">' + json.dumps(bc, ensure_ascii=False) + '</script>\n' + _fest_font(th), og_img=mimg)
    return h + f'''
<body class="kb th-{th}">
{header(depth, 'fest')}
<main>{sec}</main>
{footer(depth)}
{index_json(depth)}
<script src="{aprefix(depth)}app.js?v={_av("app.js")}" defer></script>
</body></html>'''

def page_fest_course(m, c):
    depth = 3
    th = m.get('theme', 'tapas')
    rc = c['recipe']; L_ = LANG
    im_tag = f'<img {img_attrs(c["image"], 1200, depth, sizes="(max-width:900px) 100vw, 560px", eager=True, high=True)} alt="{E(c["name"][L_])}">' if c.get('image') else ''
    groups = ''; flat = 0
    for g in rc['groups']:
        nm = g['name'][L_]
        groups += (f'<h3 class="ing-group">{E(nm)}</h3>' if nm else '') + '<ul class="ing-list">' + ''.join(
            f'<li><label><input type="checkbox" class="ing-cb"><span class="ing-text" data-orig="{E(x[L_])}">{E(x[L_])}</span></label></li>' for x in g['items']) + '</ul>'
        flat += len(g['items'])
    steps = ''.join(f'<li class="step" id="steg-{n}" tabindex="0" role="checkbox" aria-checked="false"><span class="num">{n}</span><p>{E(x[L_])}</p></li>' for n, x in enumerate(rc['steps'], 1))
    wine = f'<p class="fest-wine fest-wine-c"><span>{t("Vin", "Wine")}</span>{E(c["wine"][L_])}</p>' if c.get('wine') else ''
    mins = fest_minutes(rc['time']['nb'])
    ld = {'@context': 'https://schema.org', '@type': 'Recipe', 'name': c['name'][L_], 'datePublished': m.get('published', '2026-11-01'), 'inLanguage': LANG, 'author': {'@type': 'Person', 'name': AUTHOR, 'url': SITE + '/'}, 'description': c['desc'][L_],
          'recipeCategory': t('Festmeny', 'Feast menu') + ' – ' + c['eyebrow'][L_], 'keywords': ', '.join([t('festmeny', 'feast menu'), t('7-retters meny', 'seven-course menu'), m['title'][L_]]),
          'recipeYield': rc['serves'][L_], 'recipeIngredient': [x[L_] for g in rc['groups'] for x in g['items']],
          'recipeCuisine': t('Moderne europeisk', 'Modern European'),
          'recipeInstructions': [{'@type': 'HowToStep', 'name': t(f'Steg {i}', f'Step {i}'), 'text': x[L_], 'url': f'{SITE}/{LANGDIR}fest/{m["id"]}/{c["id"]}/#steg-{i}'} for i, x in enumerate(rc['steps'], 1)]}
    if mins: ld['totalTime'] = iso_dur(mins)
    if c.get('image'): ld['image'] = [fest_abs(c['image'], 1200)]
    fslug = f'fest/{m["id"]}/{c["id"]}'
    _frt = RATINGS.get(fslug)
    if _frt and _frt.get('count', 0) >= 1:
        ld['aggregateRating'] = {'@type': 'AggregateRating', 'ratingValue': round(float(_frt['avg']), 1), 'ratingCount': int(_frt['count']), 'bestRating': 5, 'worstRating': 1}
    bc = {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': 1, 'name': t('Fest', 'Feast'), 'item': f'{SITE}/{LANGDIR}fest/'},
        {'@type': 'ListItem', 'position': 2, 'name': m['title'][L_], 'item': f'{SITE}/{LANGDIR}fest/{m["id"]}/'},
        {'@type': 'ListItem', 'position': 3, 'name': c['name'][L_]}]}
    wdesc = (' ' + t('Vin: ', 'Wine: ') + c['wine'][L_] + '.') if c.get('wine') else ''
    h = head(_fest_course_title(c['name'][L_]) + ' | ' + NAME,
             c['desc'][L_] + wdesc,
             f'fest/{m["id"]}/{c["id"]}/index.html', depth, extra='<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + '</script>\n<script type="application/ld+json">' + json.dumps(bc, ensure_ascii=False) + '</script>\n' + _fest_font(th), og_img=(fest_abs(c['image'], 1200) if c.get('image') else None), og_type='article')
    return h + f'''
<body class="page-recipe th-{th}" data-slug="fest-{E(m['id'])}-{E(c['id'])}">
{header(depth, 'fest')}
<main class="wrap recipe">
  <nav class="crumbs no-print" aria-label="{t('Brødsmulesti','Breadcrumbs')}"><a href="{url('fest/', depth)}">{t('Fest', 'Feast')}</a><span>/</span><a href="{url('fest/' + m['id'] + '/', depth)}">{E(m['title'][L_])}</a></nav>
  <article>
  <div class="r-top">
    <figure class="r-img img-box">{im_tag}</figure>
    <div class="r-head">
      <span class="cat-pill">{E(c['eyebrow'][L_])}</span>
      <h1 class="serif">{E(c['name'][L_])}</h1>
      <div class="chips"><span class="chip">⏱ {E(rc['time'][L_])}</span><span class="chip">{E(rc['serves'][L_])}</span></div>
      <p class="r-note">{E(rc['note'][L_])}</p>
      {wine}
      <div class="r-actions no-print">
        <button type="button" class="btn btn-outline" id="cook" aria-pressed="false">☀ {t('Kokkemodus','Cook mode')}</button>
        {share_btn()}
        <button type="button" class="btn btn-outline" id="print">{t('Skriv ut','Print')}</button>
      </div>
    </div>
  </div>
  {ad_slot('ad_slot_top')}
  <div class="r-cols">
    <section class="ing-card" aria-labelledby="ing-h">
      <div class="ing-head"><h2 class="serif" id="ing-h">{t('Ingredienser','Ingredients')}</h2><span class="small">{flat} {t('stk','items')}</span></div>
      <div class="scale no-print" role="group" aria-label="{t('Skaler mengder','Scale quantities')}"><span>{t('Skaler:','Scale:')}</span>
        <button type="button" data-mult="0.5" aria-pressed="false">{t('0,5x','0.5x')}</button><button type="button" data-mult="1" aria-pressed="true">1x</button><button type="button" data-mult="1.5" aria-pressed="false">{t('1,5x','1.5x')}</button><button type="button" data-mult="2" aria-pressed="false">2x</button></div>
      {groups}
      <button type="button" class="btn btn-soft block no-print" id="copyList">{t('Kopier handleliste','Copy shopping list')}</button>
    </section>
    <section class="steps-card" aria-labelledby="steps-h">
      <div class="ing-head"><h2 class="serif" id="steps-h">{t('Fremgangsmåte','Method')}</h2><span class="small no-print">{t('Trykk på et steg for å krysse det av','Tap a step to tick it off')}</span></div>
      <ol class="steps">{steps}</ol>
    </section>
  </div>
  {rating_box(fslug)}
  <p class="fest-back-course no-print"><a href="{url('fest/' + m['id'] + '/', depth)}">← {t(f'Tilbake til hele menyen «{m["title"][L_]}» (vinmeny og preppeliste)', f'Back to the full «{m["title"][L_]}» menu (wine pairings & prep list)')}</a></p>
  {ad_slot('ad_slot_bottom')}
  </article>
</main>
{footer(depth)}
{index_json(depth)}
<script src="{aprefix(depth)}app.js?v={_av("app.js")}" defer></script>
</body></html>'''

BARN_HELP = {
    'ovn': ('♨️', 'Stekeovn', 'Oven'),
    'plate': ('🔥', 'Kokeplate', 'Stovetop'),
    'kniv': ('🔪', 'Skarp kniv', 'Sharp knife'),
    'maskin': ('⚡', 'Kjøkkenmaskin', 'Mixer / blender'),
    'voksen': ('🤝', 'Be en voksen om hjelp', 'Ask an adult for help'),
}
BARN_LEVEL = {
    'lett': ('Enkel', 'Easy'),
    'middels': ('Litt øvelse', 'A bit of practice'),
}
TOOL_IMGS = [
    ('24_kjokkenmaskin.png', ('kjøkkenmaskin', 'stand mixer', 'håndmikser', 'hand mixer')),
    ('25_stavmikser.png', ('stavmikser', 'immersion blender', 'blender')),
    ('23_dorslag.png', ('dørslag', 'colander')),
    ('22_sil.png', ('sil', 'sieve')),
    ('21_rivjern.png', ('rivjern', 'grater')),
    ('19_skjarebrett.png', ('skjærebrett', 'cutting board')),
    ('20_kniv.png', ('kniv', 'knife', 'pizzahjul', 'pizza cutter')),
    ('18_kjevle.png', ('kjevle', 'rolling pin')),
    ('13_vekt.png', ('vekt', 'scale')),
    ('11_malebeger.png', ('målebeger', 'measuring cup', 'measuring jug')),
    ('16_sleiv.png', ('sleiv', 'wooden spoon')),
    ('12_maleskjeer.png', ('måleskje', 'teskje', 'spiseskje', 'measuring spoon', 'teaspoon', 'tablespoon', 'spoons')),
    ('14_visp.png', ('visp', 'whisk', 'gaffel', 'fork')),
    ('15_slikkepott.png', ('slikkepott', 'smørkniv', 'spatula', 'butter knife')),
    ('17_stekespade.png', ('stekespade', 'turner')),
    ('03_ildfast-form.png', ('ildfast form', 'baking pan', 'baking dish')),
    ('04_stekebrett.png', ('stekebrett', 'baking sheet', 'baguetteform', 'pizzastein')),
    ('05_bakepapir.png', ('bakepapir', 'parchment', 'plastfolie', 'plastic wrap')),
    ('06_rist.png', ('rist', 'cooling rack')),
    ('07_tallerken.png', ('tallerken', 'plate')),
    ('10_stekepanne.png', ('stekepanne', 'frying pan')),
    ('09_kjele-stor.png', ('stor kjele', 'large pot')),
    ('08_kjele-liten.png', ('kjele', 'saucepan', 'pot')),
    ('02_liten-bolle.png', ('liten bolle', 'small bowl')),
    ('01_bakebolle.png', ('bakebolle', 'bolle', 'mixing bowl', 'large bowl')),
    ('26_grytekluter.png', ('gryteklut', 'oven mitt')),
    ('27_kjokkenhandkle.png', ('kjøkkenhåndkle', 'kitchen towel', 'towel')),
]
_TOOL_V = {}
def _tool_img(txt, depth):
    low = txt.lower()
    for fn, keys in TOOL_IMGS:
        if any(k in low for k in keys):
            p = ROOT / 'src/img/utstyr' / fn
            if not p.exists(): return ''
            v = _TOOL_V.setdefault(fn, hashlib.md5(p.read_bytes()).hexdigest()[:6])
            return f'<img class="barn-tool-img" src="{aprefix(depth)}img/utstyr/{fn}?v={v}" alt="" width="48" height="48" loading="lazy" decoding="async">'
    return ''

def _barn_badges(help_list):
    out = ''
    for k in help_list:
        if k not in BARN_HELP: continue
        ico, nb, en = BARN_HELP[k]
        lbl = en if LANG == 'en' else nb
        cls = ' barn-badge-warn' if k == 'voksen' else ''
        out += f'<span class="barn-badge{cls}">{ico} {E(lbl)}</span>'
    return out

BARN_ABOUT = {'nb': '''<section class="wrap barn-about">
  <h2 class="serif">Slik lager barn mat trygt og gøy</h2>
  <p>Her finner du enkle oppskrifter barn kan lage selv, eller sammen med en voksen. Hver oppskrift har en utstyrsliste du kan krysse av før du starter, tydelige merker for stekeovn, kokeplate og skarp kniv, og en steg-for-steg-visning med nedtellingstimer. Da kan barna følge ett steg om gangen uten å miste tråden.</p>
  <p>Vil dere bake med barn, er <a href="@@KB@@">kanelboller</a>, <a href="@@BR@@">brownies</a> og <a href="@@PB@@">pitabrød</a> gode steder å begynne. Skal dere lage mat sammen med barn, er <a href="@@PD@@">pizzadeig</a> og thai-omelett enkle og lærerike.</p>
  @@MS@@
  <h3>Vanlige spørsmål</h3>
  <h4>Hva kan vi bake med barn til jul?</h4>
  <p>Start med <a href="@@JK@@">julekjeks med appelsin og sjokolade</a>. Deigen er enkel å jobbe med, og barna kan stå for å kjevle, stikke ut og pynte. Kanelboller og brownies er også fine julebakst-prosjekter for hele familien.</p>
  <h4>Hvordan finner jeg enkle oppskrifter barn kan lage selv?</h4>
  <p>Bruk filtrene «Uten stekeovn», «Uten kokeplate» og «Uten skarp kniv», og velg «Enkel» som vanskelighetsgrad. Da får du oppskrifter som passer kjøkkenet og alderen deres.</p>
  <h4>Hvordan fungerer steg-for-steg-visningen?</h4>
  <p>Trykk «Start steg-for-steg» på en oppskrift. Du får ett stort steg om gangen med tips og en timer der det trengs, og skjermen holdes våken mens du lager mat.</p>
  <h4>Trenger barna hjelp av en voksen?</h4>
  <p>Merket «Be en voksen om hjelp» viser hvilke oppskrifter som trenger det, for eksempel når det brukes ovn, kokeplate eller skarp kniv.</p>
</section>''', 'en': '''<section class="wrap barn-about">
  <h2 class="serif">How kids can cook safely and have fun</h2>
  <p>Here you will find simple recipes kids can make themselves, or together with an adult. Every recipe has an equipment checklist to tick off before you start, clear labels for oven, stovetop and sharp knife, and a step-by-step mode with countdown timers, so kids can follow one step at a time without losing their place.</p>
  <p>If you want to bake with kids, <a href="@@KB@@">cinnamon rolls</a>, <a href="@@BR@@">brownies</a> and <a href="@@PB@@">pita bread</a> are good places to start. For cooking together, <a href="@@PD@@">pizza dough</a> and a Thai omelette are simple and instructive.</p>
  @@MS@@
  <h3>Frequently asked questions</h3>
  <h4>What can we bake with kids for Christmas?</h4>
  <p>Start with <a href="@@JK@@">orange and chocolate Christmas cookies</a>. The dough is easy to work with, and kids can roll, cut out and decorate. Cinnamon rolls and brownies are also good Christmas baking projects for the whole family.</p>
  <h4>How do I find easy recipes kids can make themselves?</h4>
  <p>Use the filters "No oven", "No stove" and "No sharp knife", and choose "Easy" as the difficulty. That gives you recipes that fit your kitchen and their age.</p>
  <h4>How does the step-by-step mode work?</h4>
  <p>Press "Start step-by-step" on a recipe. You get one big step at a time with tips and a timer where needed, and the screen stays awake while you cook.</p>
  <h4>Do kids need help from an adult?</h4>
  <p>The "Ask an adult for help" label shows which recipes need it, for example when using the oven, stovetop or a sharp knife.</p>
</section>'''}

def page_barn():
    depth = 1
    ABOUT_HTML = BARN_ABOUT[LANG]
    # Nøktern merknad mens MatStart.no stenger (31.12.2026); vises bare til og med 31.3.2027. Ingen tilknytning til MatStart.
    _ms = ''
    if datetime.date.today() <= datetime.date(2027, 3, 31):
        _ms = t('<p>MatStart.no stenger 31. desember 2026. Savner du oppskrifter barn kan lage selv? Her er en gratis samling du kan bruke. Ønsker du en bestemt oppskrift for barn? Send en e-post til <a href="mailto:sandvold40@gmail.com">meg</a>, så skal jeg forsøke å lage den og legge den ut.</p>',
                '<p>MatStart.no closes on 31 December 2026. Looking for recipes kids can make themselves? This is a free collection you can use. Want a specific recipe for kids? Send <a href="mailto:sandvold40@gmail.com">me</a> an email and I will try to make it and publish it.</p>')
    ABOUT_HTML = ABOUT_HTML.replace('@@MS@@', _ms)
    for _k, _sl in (('JK', '2026/11/julekjeks-appelsin-sjokolade'), ('KB', '2021/04/kanelboller-fungerer-egentlig-for-alle'), ('BR', '2021/04/brownied'), ('PD', '2018/08/pizzadeig'), ('PB', '2021/04/pitabrd')):
        ABOUT_HTML = ABOUT_HTML.replace('@@' + _k + '@@', url('barn/' + _sl + '.html', depth))
    items = sorted([r for r in reversed(recipes) if r['slug'] in BARN], key=lambda r: r['published'], reverse=True)
    n = len(items)
    cards = ''
    for i, r in enumerate(items):
        b = BARN[r['slug']]
        loc = LOCAL.get(r['slug'])
        if loc:
            im_tag = f'<img {img_attrs(loc, 640, depth, sizes="(max-width:640px) 100vw, 400px", eager=(i < 3), high=(i == 0))} alt="{E(r["title"])}">'
        else:
            im_tag = ''
        lv_nb, lv_en = BARN_LEVEL.get(b['level'], ('Enkel', 'Easy'))
        lv_txt = lv_en if LANG == 'en' else lv_nb
        helps = ' '.join(b.get('help', []))
        tools_n = len(b['tools'][LANG])
        steps_n = len(b['steps'])
        search = ' '.join([r['title'], b['intro'][LANG], ' '.join(b['tools'][LANG]), ' '.join(r['flat'])]).lower()
        cards += f'''<article class="card barn-card" data-level="{b['level']}" data-help="{helps}" data-min="{r['minutes']}" data-search="{E(search)}">
  <div class="card-img img-box">{im_tag}<span class="card-cat barn-cat">{E(lv_txt)}</span></div>
  <div class="card-body">
    <div class="card-meta">⏱ {E(r['time'])} · {tools_n} {t('utstyr','tools')} · {steps_n} {t('steg','steps')}</div>
    <h3><a class="stretch" href="{url('barn/' + r['slug'] + '.html', depth)}">{E(r['h1'])}</a></h3>
    <p>{E(b['intro'][LANG])}</p>
    <div class="barn-badges">{_barn_badges(b.get('help', []))}</div>
  </div>
</article>'''
    ld = {'@context': 'https://schema.org', '@type': 'CollectionPage', 'name': t('Barnekokebok', "Kids' cookbook"), 'url': f'{SITE}/{LANGDIR}barn/',
          'mainEntity': {'@type': 'ItemList', 'numberOfItems': n, 'itemListElement': [
              {'@type': 'ListItem', 'position': i, 'name': r['h1'], 'url': f'{SITE}/{LANGDIR}barn/' + r['slug'] + '.html'} for i, r in enumerate(items, 1)]}}
    h = head(t('Bake og lage mat med barn – enkle oppskrifter | ', 'Baking and cooking with kids – easy recipes | ') + NAME,
             (t('Alternativ til MatStart, som legges ned: enkle oppskrifter for å bake og lage mat med barn. Med utstyrsliste, sikkerhetstips og steg-for-steg med timer.',
                'An alternative to MatStart, which is closing: easy recipes for baking and cooking with kids, with equipment lists, safety tips and step-by-step timers.')
               if datetime.date.today() <= datetime.date(2027, 3, 31) else
               t('Enkle oppskrifter for å bake og lage mat med barn: julebaking, pizza og brød. Med utstyrsliste, sikkerhetstips og steg-for-steg-visning med timer.',
                 'Easy recipes for baking and cooking with kids: Christmas baking, pizza and bread. With equipment lists, safety tips and a step-by-step mode with timers.')),
             'barn/index.html', depth, extra='<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + '</script>')
    return h + f'''
<body class="page-barn">
{header(depth, 'barn')}
<main>
<section class="barn-hero">
  <div class="wrap">
    <span class="eyebrow barn-eye">👩‍🍳 {t("Barnekokebok · Steg for steg","Kids' cookbook · Step by step")}</span>
    <h1 class="serif">{t('Mat barn kan lage selv','Recipes kids can make')}</h1>
    <p class="lead">{t('Hver oppskrift viser alt utstyret du trenger før du starter, tydelige sikkerhetstips og en egen steg-for-steg-visning med nedtellingstimer.', 'Every recipe lists all the equipment you need before starting, clear safety tips and a one-step-at-a-time mode with built-in timers.')}</p>
    <div class="controls no-print">
      <label class="search"><span class="sr">{t('Søk i barnekokeboken','Search kids recipes')}</span>
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="11" cy="11" r="8"/><path d="M21 21l-4.35-4.35"/></svg>
        <input type="search" id="bq" placeholder="{t('Søk på boller, pizza, brownies, omelett …','Search cinnamon rolls, pizza, brownies, omelet …')}" autocomplete="off"></label>
      <div class="toggles">
        <button type="button" class="btn btn-outline" data-bfilt="no-ovn" aria-pressed="false">{t('Uten stekeovn','No oven')}</button>
        <button type="button" class="btn btn-outline" data-bfilt="no-plate" aria-pressed="false">{t('Uten kokeplate','No stove')}</button>
        <button type="button" class="btn btn-outline" data-bfilt="no-kniv" aria-pressed="false">{t('Uten skarp kniv','No sharp knife')}</button>
        <button type="button" class="btn btn-outline" data-bfilt="quick" aria-pressed="false">⚡ {t('Under 30 min','Under 30 min')}</button>
      </div>
    </div>
    <div class="pills no-print" id="bPills" role="group" aria-label="{t('Vanskelighetsgrad','Difficulty')}">
      <button type="button" class="pill active" data-blv="all">{t('Alle','All')} <span>{n}</span></button>
      <button type="button" class="pill" data-blv="lett">{t('Enkel','Easy')} <span>{sum(1 for r in items if BARN[r['slug']]['level'] == 'lett')}</span></button>
      <button type="button" class="pill" data-blv="middels">{t('Litt øvelse','A bit of practice')} <span>{sum(1 for r in items if BARN[r['slug']]['level'] == 'middels')}</span></button>
    </div>
  </div>
</section>
<section class="wrap results">
  <div class="results-bar"><p id="bCounter" aria-live="polite">{t(f'Viser {n} av {n} barneoppskrifter', f'Showing {n} of {n} kids recipes')}</p><button type="button" class="link-btn" id="bReset" hidden>{t('Nullstill filtre','Reset filters')}</button></div>
  <div class="grid" id="barnGrid">{cards}</div>
  <div class="empty" id="bEmpty" hidden><h2 class="serif">{t('Ingen oppskrifter passer filteret','No recipes match that filter')}</h2><p>{t('Prøv å fjerne et filter.','Try removing a filter.')}</p><button type="button" class="btn btn-primary" id="bEmptyReset">{t('Vis alle','Show all')}</button></div>
</section>
{ad_slot('ad_slot_bottom', child=True)}
{ABOUT_HTML}
</main>
{footer(depth)}
{index_json(depth)}
<script src="{aprefix(depth)}app.js?v={_av("app.js")}" defer></script>
</body></html>'''

def page_barn_recipe(r):
    b = BARN[r['slug']]
    depth = r['slug'].count('/') + 1
    path = 'barn/' + r['slug'] + '.html'
    loc = LOCAL.get(r['slug'])
    big = local_img(r, 1200, depth) or img_url(r['image'], 1000)
    bigabs = local_img(r, 1200) or big
    hero_img = f'<img {img_attrs(loc, 1200, depth, sizes="(max-width:900px) 100vw, 520px", eager=True, high=True)} alt="{E(r["title"])}">' if loc else (f'<img src="{E(big)}" alt="{E(r["title"])}" fetchpriority="high" decoding="async">' if big else '')
    lv_nb, lv_en = BARN_LEVEL.get(b['level'], ('Enkel', 'Easy'))
    lv_txt = lv_en if LANG == 'en' else lv_nb
    tools_li = ''.join(f'<li><label><input type="checkbox" class="ing-cb">{_tool_img(x, depth)}<span>{E(x)}</span></label></li>' for x in b['tools'][LANG])
    groups = ''
    for g in r['groups']:
        groups += (f'<h3 class="ing-group">{E(g["name"])}</h3>' if g['name'] else '') + '<ul class="ing-list">' + ''.join(
            f'<li><label><input type="checkbox" class="ing-cb"><span class="ing-text" data-orig="{E(x)}">{E(x)}</span></label></li>' for x in g['items']) + '</ul>'
    steps_li = ''
    steps_data = []
    for idx, st in enumerate(b['steps'], 1):
        txt = st[LANG]
        tip = st.get('tip', {}).get(LANG, '') if isinstance(st.get('tip'), dict) else ''
        tm = st.get('timer', 0)
        im_name = st.get('img', '')
        im_u = ''
        im_html = ''
        if im_name:
            imp = ROOT / f'src/img/barn/{im_name}.jpg'
            if imp.exists():
                iv = hashlib.md5(imp.read_bytes()).hexdigest()[:6]
                iw, ih = _jpg_size(imp)
                im_u = aprefix(depth) + f'img/barn/{im_name}.jpg?v={iv}'
                dim = f' width="{iw}" height="{ih}"' if iw and ih else ''
                im_html = f'<img class="barn-step-img" src="{E(im_u)}" alt=""{dim} loading="lazy" decoding="async">'
        steps_data.append({'n': idx, 'text': LINKRE.sub(r'\1', txt), 'tip': tip, 'timer': tm, 'img': im_u})
        tip_html = f'<div class="barn-tip">💡 {E(tip)}</div>' if tip else ''
        tm_html = f'<button type="button" class="btn btn-soft barn-timer-btn" data-timer-min="{tm}">⏱ {t(f"Start timer ({tm} min)", f"Start timer ({tm} min)")}</button>' if tm else ''
        steps_li += f'<li class="step barn-step" id="steg-{idx}" tabindex="0"><span class="num">{idx}</span><div class="barn-step-body">{im_html}<p>{LK(txt, depth)}</p>{tip_html}{tm_html}</div></li>'
    only = r['barn_only']
    rld = ''
    if True:  # alle barnesider er indekserbare med egen Recipe JSON-LD (egne barnetekster og steg)
        rec = {'@context': 'https://schema.org', '@type': 'Recipe', 'name': r['h1'], 'description': b['intro'][LANG], 'inLanguage': LANG,
               'author': {'@type': 'Person', 'name': AUTHOR}, 'datePublished': r['published'],
               'recipeIngredient': r['flat'], 'tool': [{'@type': 'HowToTool', 'name': x} for x in b['tools'][LANG]],
               'recipeInstructions': [dict({'@type': 'HowToStep', 'position': i, 'name': t(f'Steg {i}', f'Step {i}'), 'text': LINKRE.sub(r'\1', st[LANG]), 'url': f'{SITE}/{LANGDIR}barn/{r["slug"]}.html#steg-{i}'},
                                          **({'image': f'{SITE}/img/barn/{st["img"]}.jpg'} if st.get('img') and (ROOT / f'src/img/barn/{st["img"]}.jpg').exists() else {})) for i, st in enumerate(b['steps'], 1)]}
        _cu = cuisine_of(r['tags_nb'], r['cats'], r['slug'])
        if _cu: rec['recipeCuisine'] = _cu
        rec['recipeCategory'] = CATMAP[r['cat']][1]
        rec['keywords'] = ', '.join(list(r['tags']) + [t('barn', 'kids'), t('barnekokebok', 'kids cooking')])
        if bigabs: rec['image'] = [bigabs]
        if r.get('minutes'): rec['totalTime'] = f'PT{int(r["minutes"])}M'
        if r.get('servings'): rec['recipeYield'] = r['servings']
        rld = '<script type="application/ld+json">' + json.dumps(rec, ensure_ascii=False) + '</script>'
    h = head(f'{r["h1"].split(" – ")[0]} {t("for barn","for kids")} | {NAME}', b['intro'][LANG], path, depth,
             og_img=bigabs, og_type='article', canon=None, noindex=False, extra=rld)
    steps_json = '<script id="barn-steps" type="application/json">' + json.dumps(steps_data, ensure_ascii=False) + '</script>'
    return h + f'''
<body class="page-recipe page-barn-rec" data-slug="{E(r['slug'])}">
{header(depth, 'barn')}
<main class="wrap recipe">
  <nav class="crumbs no-print" aria-label="{t('Brødsmulesti','Breadcrumbs')}"><a href="{url('barn/', depth)}">👩‍🍳 {t('Barnekokebok','Kids cookbook')}</a><span>/</span><span>{E(r['h1'])}</span></nav>
  <article>
  <div class="r-top barn-top">
    <figure class="r-img img-box">{hero_img}</figure>
    <div class="r-head">
      <span class="cat-pill barn-pill">👩‍🍳 {t('Barnekokebok','Kids cookbook')} · {E(lv_txt)}</span>
      <h1 class="serif">{E(r['h1'])}</h1>
      <div class="chips"><span class="chip">⏱ {E(r['time'])}</span>{f'<span class="chip">{E(r["servings"])}</span>' if r['servings'] else ''}<span class="chip">🧰 {len(b['tools'][LANG])} {t('utstyr','tools')}</span></div>
      <p class="r-note barn-intro">{E(b['intro'][LANG])}</p>
      <div class="barn-badges">{_barn_badges(b.get('help', []))}</div>
      <div class="r-actions no-print">
        <button type="button" class="btn btn-barn-go" id="startKidsMode">▶ {t('Start steg-for-steg','Start step-by-step')}</button>
        {'' if only else f'<a class="btn btn-outline" href="{url(r["slug"] + ".html", depth)}">' + t('Vanlig visning','Regular view') + '</a>'}
        {share_btn()}
        <button type="button" class="btn btn-outline" id="print">{t('Skriv ut','Print')}</button>
      </div>
    </div>
  </div>
  <div class="barn-prep-grid">
    <section class="ing-card barn-tools-card" aria-labelledby="tools-h">
      <div class="ing-head"><h2 class="serif" id="tools-h">🧰 {t('Utstyr du trenger','Equipment you need')}</h2><span class="small">{len(b['tools'][LANG])} {t('stk','items')}</span></div>
      <p class="barn-card-sub">{t('Finn frem alt dette på kjøkkenbenken før du starter og kryss av!', 'Gather everything on the counter before you start and tick it off!')}</p>
      <ul class="ing-list barn-tools-list">{tools_li}</ul>
    </section>
    <section class="ing-card" aria-labelledby="ing-h">
      <div class="ing-head"><h2 class="serif" id="ing-h">🥣 {t('Ingredienser','Ingredients')}</h2><span class="small">{len(r['flat'])} {t('stk','items')}</span></div>
      <div class="scale no-print" role="group" aria-label="{t('Skaler mengder','Scale quantities')}"><span>{t('Mengde:','Scale:')}</span>
        <button type="button" data-mult="0.5" aria-pressed="false">{t('Halv','0.5x')}</button><button type="button" data-mult="1" aria-pressed="true">{t('Vanlig','1x')}</button><button type="button" data-mult="2" aria-pressed="false">{t('Dobbel','2x')}</button></div>
      {groups}
      <button type="button" class="btn btn-soft block no-print" id="copyList">{t('Kopier handleliste','Copy shopping list')}</button>
    </section>
  </div>
  <section class="steps-card barn-steps-card" aria-labelledby="steps-h">
    <div class="ing-head"><h2 class="serif" id="steps-h">👣 {t('Steg for steg','Step by step')}</h2><button type="button" class="btn btn-barn-go no-print" id="startKidsMode2">▶ {t('Stor steg-visning','Big step mode')}</button></div>
    <ol class="steps">{steps_li}</ol>
  </section>
  </article>
  {ad_slot('ad_slot_bottom', child=True)}
  <p class="fest-back-course no-print"><a href="{url('barn/', depth)}">← {t('Tilbake til alle barneoppskriftene','Back to all kids recipes')}</a></p>
</main>
<div id="kidModal" class="kid-modal no-print" role="dialog" aria-modal="true" aria-labelledby="kmTitle" hidden>
  <div class="kid-modal-in">
    <div class="km-top">
      <span class="km-count" id="kmCount"></span>
      <strong class="serif" id="kmTitle">{E(r['h1'])}</strong>
      <button type="button" class="btn btn-soft" id="kmClose">✕ {t('Lukk','Close')}</button>
    </div>
    <div class="km-prog"><div class="km-prog-bar" id="kmProg"></div></div>
    <div class="km-body">
      <div class="km-num serif" id="kmNum"></div>
      <img class="km-img" id="kmImg" alt="" hidden>
      <p class="km-text" id="kmText"></p>
      <div class="barn-tip km-tip" id="kmTip" hidden></div>
      <div class="km-timer" id="kmTimerBox" hidden>
        <span class="km-clock" id="kmClock">00:00</span>
        <button type="button" class="btn btn-barn-go" id="kmTimerToggle">{t('Start timer','Start timer')}</button>
        <button type="button" class="btn btn-soft" id="kmTimerReset">{t('Nullstill','Reset')}</button>
      </div>
    </div>
    <div class="km-foot">
      <button type="button" class="btn btn-outline km-nav" id="kmPrev">← {t('Forrige','Previous')}</button>
      <button type="button" class="btn btn-barn-go km-nav" id="kmNext">{t('Neste steg →','Next step →')}</button>
    </div>
  </div>
</div>
{footer(depth)}
{index_json(depth)}
{steps_json}
<script src="{aprefix(depth)}app.js?v={_av("app.js")}" defer></script>
</body></html>'''

def page_privacy():
    depth = 1
    h = head(t('Personvern og informasjonskapsler | ', 'Privacy and cookies | ') + NAME, t('Slik bruker oppskrift.sandvold.as informasjonskapsler, Google Analytics, AdSense og annonselenker, og hvordan du endrer samtykke.', 'How oppskrift.sandvold.as uses cookies, Google Analytics, AdSense and affiliate links, and how to change your consent.'), 'personvern/index.html', depth)
    if LANG == 'en':
        body = f'''<h1 class="serif">Privacy and cookies</h1>
  <p class="lead">Last updated {TODAY}. The site is run by {AUTHOR} (Sandvold AS).</p>
  <h2 class="serif" style="margin-top:28px">What we store</h2>
  <p>Favorites you save and your language choice are stored only in your browser (localStorage). None of this is sent to us.</p>
  <h2 class="serif" style="margin-top:28px">Statistics (Google Analytics)</h2>
  <p>We use Google Analytics 4 to see which recipes are read and how many people visit the site, so we can improve the content. Consent is managed through Google's certified consent banner.</p>
  <h2 class="serif" style="margin-top:28px">Ads (Google AdSense)</h2>
  <p>The site may show ads from Google AdSense. Depending on your consent choices, Google and its partners may use cookies and device identifiers to show and measure ads. You can read more in <a href="https://policies.google.com/technologies/partner-sites">Google's overview of how data is used</a>.</p>
  <h2 class="serif" id="affiliate-links" style="margin-top:28px">Affiliate links</h2>
  <p>Some recipes may include links to kitchen equipment or ingredients we use and recommend. Affiliate links are clearly marked as such, and may earn us a small commission at no extra cost to you if you make a purchase.</p>
  <h2 class="serif" style="margin-top:28px">Change or withdraw consent</h2>
  <p>You can change your choice at any time: <button type="button" class="link-btn" id="consentReset">reopen the consent choice</button>. You can also delete cookies in your browser.</p>
  <h2 class="serif" style="margin-top:28px">Contact</h2>
  <p>Questions about privacy can be sent to {AUTHOR} at the email address you find on sandvold.as.</p>'''
    else:
        body = f'''<h1 class="serif">Personvern og informasjonskapsler</h1>
  <p class="lead">Sist oppdatert {TODAY}. Nettstedet drives av {AUTHOR} (Sandvold AS).</p>
  <h2 class="serif" style="margin-top:28px">Hva vi lagrer</h2>
  <p>Favoritter du lagrer og språkvalget ditt ligger bare i nettleseren din (localStorage). Ingenting av dette sendes til oss.</p>
  <h2 class="serif" style="margin-top:28px">Statistikk (Google Analytics)</h2>
  <p>Vi bruker Google Analytics 4 til å se hvilke oppskrifter som leses og hvor mange som besøker siden, slik at vi kan forbedre innholdet. Samtykke styres via Googles sertifiserte samtykkebanner.</p>
  <h2 class="serif" style="margin-top:28px">Annonser (Google AdSense)</h2>
  <p>Siden kan vise annonser fra Google AdSense. Avhengig av samtykket ditt kan Google og samarbeidspartnere bruke informasjonskapsler og enhets-ID til å vise og måle annonser. Du kan lese mer i <a href="https://policies.google.com/technologies/partner-sites">Googles oversikt over hvordan data brukes</a>.</p>
  <h2 class="serif" id="annonselenker" style="margin-top:28px">Annonselenker (affiliate)</h2>
  <p>Enkelte oppskrifter kan inneholde lenker til kjøkkenutstyr eller råvarer jeg bruker og anbefaler. Slike lenker merkes tydelig som annonselenker, og kan gi en liten provisjon hvis du kjøper noe via lenken – uten ekstra kostnad for deg.</p>
  <h2 class="serif" style="margin-top:28px">Endre eller trekke tilbake samtykke</h2>
  <p>Du kan når som helst endre valget: <button type="button" class="link-btn" id="consentReset">åpne samtykkevalg på nytt</button>. Du kan også slette informasjonskapsler i nettleseren din.</p>
  <h2 class="serif" style="margin-top:28px">Kontakt</h2>
  <p>Spørsmål om personvern kan sendes til {AUTHOR} på e-postadressen du finner på sandvold.as.</p>'''
    return h + f'''
<body>
{header(depth)}
<main class="wrap recipe" style="max-width:760px">
  {body}
</main>
{footer(depth)}
{index_json(depth)}
<script src="{aprefix(depth)}app.js?v={_av("app.js")}" defer></script>
</body></html>'''

def page_404():
    depth = 0
    return head('Siden finnes ikke – ' + NAME, 'Fant ikke siden du lette etter.', '404.html', 0, noindex=True, no_track=True, abs_assets=True) + f'''
<body><main class="wrap" style="padding:96px 0;text-align:center"><h1 class="serif">Fant ikke siden</h1><p class="lead">Kanskje oppskriften har fått ny adresse. Se alle oppskriftene her:</p><p><a class="btn btn-primary" href="/">Til oppskriftene</a></p></main></body></html>'''

def page_stats():
    depth = 1
    api = CFG.get('rating_api', '')
    key = CFG.get('rating_key', '')
    h = head('Admin & statistikk | ' + NAME, 'Samlet oversikt: Supabase, Google Analytics 4 og Google Search Console.', 'stats/index.html', depth, noindex=True, no_track=True)
    return h + f'''
<body>
{header(depth)}
<main class="wrap stats-wrap" data-stats-api="{E(api)}" data-stats-key="{E(key)}">
  <div class="stats-head">
    <div><h1 class="serif">Admin &amp; statistikk</h1><p class="lead" id="stUpdated">Samlet oversikt fra Supabase (sanntid), GA4 og Google Search Console.</p></div>
    <nav class="stats-nav" aria-label="Seksjoner">
      <a class="btn btn-soft" href="#sec-live">Sanntid</a>
      <a class="btn btn-soft" href="#sec-ga4">GA4</a>
      <a class="btn btn-soft" href="#sec-gsc">Google Søk</a>
      <a class="btn btn-soft" href="#sec-ratings">Stjerner</a>
      <button type="button" class="btn btn-outline" id="statsRefresh">Oppdater</button>
    </nav>
  </div>
  <div id="stErrors" class="stat-warn" hidden></div>

  <section id="sec-summary" class="stats-sec">
    <div class="stats-sec-head"><div><h2 class="serif">Sammendrag</h2><p class="stats-sub">De viktigste tallene siste 7 dager, mot forrige 7 dager. Detaljer og forklaring per kilde står under.</p></div></div>
    <div class="stats-kpis">
      <div class="stat-card"><span>Besøk (GA4-økter)</span><strong id="sumSess">–</strong><em class="delta" id="sumSessD"></em></div>
      <div class="stat-card"><span>Klikk fra Google</span><strong id="sumClicks">–</strong><em class="delta" id="sumClicksD"></em></div>
      <div class="stat-card"><span>Visninger i Google-søk</span><strong id="sumImpr">–</strong><em class="delta" id="sumImprD"></em></div>
      <div class="stat-card"><span>Lagret / delt / stjerner (30 d)</span><strong id="sumAct">–</strong><em class="delta" id="sumActD"></em></div>
    </div>
    <div class="src-chips" id="srcChips"></div>
    <div class="stat-panel" id="todoPanel"><h3 class="serif">Hva bør du gjøre?</h3><ul class="todo-list" id="todoList"><li>Laster …</li></ul></div>
  </section>

  <section id="sec-live" class="stats-sec">
    <div class="stats-sec-head">
      <div><h2 class="serif">Sanntid (Supabase – uten cookies)</h2><p class="stats-sub">Alle sidevisninger uten cookies, norsk tid, også fra de som sier nei til cookies. Telleren er ny (desember 2026), så eldre dager viser 0. Egne besøk telles ikke når «ignorer»-knappen nederst er på.</p></div>
      <div class="stats-ctrl">
        <button type="button" class="btn btn-outline" data-days="7">7 dager</button>
        <button type="button" class="btn btn-primary" data-days="30">30 dager</button>
        <button type="button" class="btn btn-outline" data-days="90">90 dager</button>
      </div>
    </div>
    <div class="stats-kpis">
      <div class="stat-card"><span>I dag</span><strong id="stToday">–</strong><small id="stTodayU" style="display:block;opacity:.7"></small></div>
      <div class="stat-card"><span>I går</span><strong id="stYest">–</strong><small id="stYestU" style="display:block;opacity:.7"></small></div>
      <div class="stat-card"><span id="stPerLbl">Siste 30 dager</span><strong id="stTotal">–</strong></div>
      <div class="stat-card"><span>Stjernevurderinger</span><strong id="stRateTot">–</strong></div>
    </div>
    <div class="stat-panel">
      <h3 class="serif">Sidevisninger per dag</h3>
      <div class="stat-bars" id="stBars">Laster …</div>
    </div>
    <div class="stat-panel">
      <h3 class="serif">Unike besøkende per dag</h3>
      <p class="muted" style="margin:0 0 .5rem">Uten cookies: en daglig skiftende hash av IP og nettleser, som aldri lagres i klartekst. Telles fra 17. des 2026. Samme person telles på nytt hver dag.</p>
      <div class="stat-bars" id="stUBars">Laster …</div>
    </div>
    <div class="stats-grid">
      <div class="stat-panel"><h3 class="serif">Trafikkkilder</h3><table class="stat-tbl"><thead><tr><th>Kilde</th><th>Visninger</th></tr></thead><tbody id="stSources"></tbody></table></div>
      <div class="stat-panel"><h3 class="serif">Mest leste sider</h3><table class="stat-tbl"><thead><tr><th>Side</th><th>Visninger</th></tr></thead><tbody id="stPages"></tbody></table></div>
    </div>
  </section>

  <section id="sec-ga4" class="stats-sec">
    <div class="stats-sec-head">
      <div><h2 class="serif">Google Analytics 4</h2><p class="stats-sub">Bare de som godtar cookies, så tallene er lavere enn Supabase i teorien. «Direct» er ofte egne besøk og bokmerker, ikke nye lesere.</p></div>
      <div class="stats-ctrl">
        <button type="button" class="btn btn-outline" data-ga="7">Siste 7 dager</button>
        <button type="button" class="btn btn-primary" data-ga="30">Siste 30 dager</button>
      </div>
    </div>
    <div class="stats-kpis">
      <div class="stat-card"><span>Unike brukere</span><strong id="gaUsers">–</strong></div>
      <div class="stat-card"><span>Nye brukere</span><strong id="gaNew">–</strong></div>
      <div class="stat-card"><span>Økter</span><strong id="gaSess">–</strong></div>
      <div class="stat-card"><span>Sidevisninger</span><strong id="gaViews">–</strong></div>
      <div class="stat-card"><span>Snitt tid på siden</span><strong id="gaDur">–</strong></div>
      <div class="stat-card"><span>Sider / økt · Engasjement</span><strong id="gaEng">–</strong></div>
    </div>
    <div class="stat-panel">
      <h3 class="serif">Unike brukere per dag (GA4)</h3>
      <div class="stat-bars" id="gaBars">Laster …</div>
    </div>
    <div class="stats-grid">
      <div class="stat-panel"><h3 class="serif">Hvor brukerne kommer fra</h3><table class="stat-tbl"><thead><tr><th>Kanal / kilde</th><th>Brukere</th><th>Økter</th><th>Snitt tid</th></tr></thead><tbody id="gaChannels"></tbody></table></div>
      <div class="stat-panel"><h3 class="serif">Land &amp; enhet</h3><table class="stat-tbl"><thead><tr><th>Land</th><th>Brukere</th><th>Økter</th></tr></thead><tbody id="gaCountries"></tbody></table><table class="stat-tbl" style="margin-top:16px"><thead><tr><th>Enhet</th><th>Brukere</th><th>Økter</th></tr></thead><tbody id="gaDevices"></tbody></table><table class="stat-tbl" style="margin-top:16px"><thead><tr><th>Handlinger</th><th>Antall</th></tr></thead><tbody id="gaEvents"></tbody></table></div>
    </div>
    <div class="stat-panel">
      <h3 class="serif">Mest leste sider i GA4 (med tid på siden)</h3>
      <table class="stat-tbl"><thead><tr><th>Side</th><th>Visninger</th><th>Unike</th><th>Snitt tid</th></tr></thead><tbody id="gaPages"></tbody></table>
    </div>
    <div class="stats-grid">
      <div class="stat-panel"><h3 class="serif">Handlinger per side</h3><p class="stats-sub">Lagret i favoritter, delt og stjernevurdert. Lagring fra oppskriftslisten havner på forsiden.</p><table class="stat-tbl"><thead><tr><th>Side</th><th>Handling</th><th>Antall</th></tr></thead><tbody id="gaEvPages"></tbody></table></div>
      <div class="stat-panel"><h3 class="serif">Pinterest: besøk per oppskrift</h3><p class="stats-sub">Landingssider for besøk som kom fra Pinterest (GA4).</p><table class="stat-tbl"><thead><tr><th>Landingsside</th><th>Økter</th><th>Brukere</th><th>Snitt tid</th></tr></thead><tbody id="gaPin"></tbody></table></div>
    </div>
  </section>

  <section id="sec-gsc" class="stats-sec">
    <div class="stats-sec-head">
      <div><h2 class="serif">Google Search Console</h2><p class="stats-sub" id="gscRange">Bare Google-søk, siste 28 dager (ligger ca. 2 dager bak). Visninger = antall ganger siden vistes i søkeresultatet, klikk = antall som åpnet den.</p></div>
    </div>
    <div class="stats-kpis">
      <div class="stat-card"><span>Google-klikk</span><strong id="gscClicks">–</strong></div>
      <div class="stat-card"><span>Visninger i søk</span><strong id="gscImpr">–</strong></div>
      <div class="stat-card"><span>Klikkrate (CTR)</span><strong id="gscCtr">–</strong></div>
      <div class="stat-card"><span>Snittposisjon</span><strong id="gscPos">–</strong></div>
    </div>
    <div class="gsc-bar">
      <input type="search" id="gscFilter" class="gsc-input" placeholder="Filtrer søkeord eller side …" autocomplete="off">
      <div class="stats-ctrl">
        <button type="button" class="btn btn-primary" data-gf="all">Alle</button>
        <button type="button" class="btn btn-outline" data-gf="clicks">Med klikk</button>
        <button type="button" class="btn btn-outline" data-gf="top3">Topp 3</button>
        <button type="button" class="btn btn-outline" data-gf="opp">Plass 4–15</button>
      </div>
    </div>
    <div class="stats-grid">
      <div class="stat-panel"><h3 class="serif">Topp søkeord i Google <span class="muted" id="gscQCount"></span></h3><table class="stat-tbl"><thead><tr><th class="sortable" data-gt="q" data-sk="query">Søkeord</th><th class="sortable" data-gt="q" data-sk="clicks">Klikk</th><th class="sortable" data-gt="q" data-sk="impressions">Visn.</th><th class="sortable" data-gt="q" data-sk="ctr">CTR</th><th class="sortable" data-gt="q" data-sk="pos">Pos.</th></tr></thead><tbody id="gscQueries"></tbody></table></div>
      <div class="stat-panel"><h3 class="serif">Oppskrifter i Google Søk <span class="muted" id="gscPCount"></span></h3><table class="stat-tbl"><thead><tr><th class="sortable" data-gt="p" data-sk="page">Side</th><th class="sortable" data-gt="p" data-sk="clicks">Klikk</th><th class="sortable" data-gt="p" data-sk="impressions">Visn.</th><th class="sortable" data-gt="p" data-sk="pos">Pos.</th></tr></thead><tbody id="gscPages"></tbody></table></div>
    </div>
  </section>

  <section id="sec-ratings" class="stats-sec">
    <div class="stats-sec-head">
      <div><h2 class="serif">Stjernevurderinger (Supabase live)</h2><p class="stats-sub">Vises også i Google-søk (aggregateRating) etter nattlig bygg.</p></div>
    </div>
    <div class="stat-panel">
      <table class="stat-tbl"><thead><tr><th>Oppskrift</th><th>Snitt</th><th>Stemmer</th></tr></thead><tbody id="stRatings"></tbody></table>
    </div>
  </section>

  <p class="stats-ignore"><button type="button" class="link-btn" id="toggleSelf"></button></p>
</main>
{footer(depth)}
{index_json(depth)}
<script src="{aprefix(depth)}app.js?v={_av("app.js")}" defer></script>
<script>
(function(){{
  var m=document.querySelector('.stats-wrap'), api=m.dataset.statsApi, key=m.dataset.statsKey, days=30, gaDays='30', gData=null;
  var NAMES={{google:'Google',pinterest:'Pinterest',bing:'Bing',duckduckgo:'DuckDuckGo',facebook:'Facebook',instagram:'Instagram',reddit:'Reddit',direct:'Direkte / bokmerke',internal:'Internt (klikk på siden)',other:'Annet'}};
  var EVNAMES={{save_recipe:'Lagret i favoritter',share_recipe:'Delt oppskrift',rate_recipe:'Gitt stjernevurdering'}};
  function esc(s){{return String(s).replace(/[&<>"]/g,function(c){{return({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}})[c];}});}}
  function dur(sec){{sec=Math.round(sec||0);var mn=Math.floor(sec/60),s=sec%60;return mn+'m '+(s<10?'0':'')+s+'s';}}
  function posBadge(p){{var cls=p<=3?'top3':(p<=10?'top10':'');return '<span class="stat-pos '+cls+'">'+String(p).replace('.',',')+'</span>';}}
  function bars(el, arr, keyName, label){{
    if(!arr||!arr.length){{el.textContent='Ingen data ennå.';return;}}
    var max=1; arr.forEach(function(r){{if(r[keyName]>max)max=r[keyName];}});
    var mid=max>=2?Math.round(max/2):'';
    var axis='<div class="stat-y" aria-hidden="true"><span>'+max+'</span><span>'+mid+'</span><span>0</span></div>';
    el.innerHTML=axis+arr.map(function(r){{
      var v=r[keyName]||0, pct=Math.round((v/max)*100);
      return '<div class="stat-bar-col" title="'+esc(String(r.day).slice(0,10))+': '+v+' '+label+'"><div class="stat-bar-area"><div class="stat-bar" style="height:'+Math.max(pct,v?4:0)+'%">'+(v?'<em class="stat-val">'+v+'</em>':'')+'</div></div><span>'+esc(String(r.day).slice(8,10))+'</span></div>';
    }}).join('');
  }}
  function loadSupa(d){{
    days=d;
    document.querySelectorAll('[data-days]').forEach(function(b){{b.className='btn '+(+b.dataset.days===d?'btn-primary':'btn-outline');}});
    document.getElementById('stPerLbl').textContent='Siste '+d+' dager';
    fetch(api+'/oppskrift_get_stats',{{method:'POST',headers:{{'Content-Type':'application/json',apikey:key}},body:JSON.stringify({{p_days:d}})}})
      .then(function(r){{return r.json();}})
      .then(function(x){{
        document.getElementById('stToday').textContent=x.today;
        document.getElementById('stYest').textContent=x.yesterday;
        document.getElementById('stTodayU').textContent=(x.uniques_today||0)+' unike';
        document.getElementById('stYestU').textContent=(x.uniques_yesterday||0)+' unike';
        document.getElementById('stTotal').textContent=x.total;
        bars(document.getElementById('stBars'), x.by_day, 'views', 'visninger');
        bars(document.getElementById('stUBars'), x.by_day, 'uniques', 'unike');
        document.getElementById('stSources').innerHTML=(x.by_source||[]).length?(x.by_source||[]).map(function(r){{
          return '<tr><td>'+esc(NAMES[r.source]||r.source)+'</td><td>'+r.views+'</td></tr>';
        }}).join(''):'<tr><td colspan="2">Ingen data ennå</td></tr>';
        document.getElementById('stPages').innerHTML=(x.top_pages||[]).length?(x.top_pages||[]).map(function(r){{
          return '<tr><td><a href="'+esc(r.path)+'">'+esc(r.path)+'</a></td><td>'+r.views+'</td></tr>';
        }}).join(''):'<tr><td colspan="2">Ingen data ennå</td></tr>';
      }}).catch(function(){{document.getElementById('stBars').textContent='Kunne ikke hente Supabase-tall.';}});
  }}
  function loadRatings(){{
    fetch(api+'/oppskrift_get_ratings',{{method:'POST',headers:{{'Content-Type':'application/json',apikey:key}},body:'{{}}'}})
      .then(function(r){{return r.json();}})
      .then(function(obj){{
        var rows=Object.keys(obj||{{}}).filter(function(k){{return k!=='test/slug';}}).map(function(k){{return {{slug:k,avg:obj[k].avg,count:obj[k].count}};}});
        rows.sort(function(a,b){{return b.count-a.count||b.avg-a.avg;}});
        var tot=rows.reduce(function(s,r){{return s+r.count;}},0);
        document.getElementById('stRateTot').textContent=tot;
        document.getElementById('stRatings').innerHTML=rows.length?rows.map(function(r){{
          var u=r.slug.indexOf('fest/')===0?'/'+r.slug+'/':'/'+r.slug+'.html';
          return '<tr><td><a href="'+esc(u)+'">'+esc(r.slug)+'</a></td><td>'+String(r.avg).replace('.',',')+' ★</td><td>'+r.count+'</td></tr>';
        }}).join(''):'<tr><td colspan="3">Ingen stjernevurderinger ennå</td></tr>';
      }}).catch(function(){{}});
  }}
  function renderGA(p){{
    gaDays=p;
    document.querySelectorAll('[data-ga]').forEach(function(b){{b.className='btn '+(b.dataset.ga===p?'btn-primary':'btn-outline');}});
    if(!gData||!gData.ga4||!gData.ga4[p]){{document.getElementById('gaBars').textContent='Ingen GA4-data hentet ennå (kjøres automatisk ved neste bygg i GitHub Actions).';return;}}
    var g=gData.ga4[p], s=g.summary;
    document.getElementById('gaUsers').textContent=s.users;
    document.getElementById('gaNew').textContent=s.new_users;
    document.getElementById('gaSess').textContent=s.sessions;
    document.getElementById('gaViews').textContent=s.views;
    document.getElementById('gaDur').textContent=dur(s.avg_sec);
    document.getElementById('gaEng').textContent=String(s.pages_per_session).replace('.',',')+' · '+String(s.eng_rate).replace('.',',')+'%';
    bars(document.getElementById('gaBars'), g.by_day, 'users', 'unike brukere');
    document.getElementById('gaChannels').innerHTML=(g.channels||[]).length?g.channels.map(function(r){{
      return '<tr><td><strong>'+esc(r.channel)+'</strong> <span class="muted">('+esc(r.source)+')</span></td><td>'+r.users+'</td><td>'+r.sessions+'</td><td>'+dur(r.avg_sec)+'</td></tr>';
    }}).join(''):'<tr><td colspan="4">Ingen data</td></tr>';
    document.getElementById('gaCountries').innerHTML=(g.countries||[]).length?g.countries.map(function(r){{
      return '<tr><td>'+esc(r.country)+'</td><td>'+r.users+'</td><td>'+r.sessions+'</td></tr>';
    }}).join(''):'<tr><td colspan="3">Ingen data</td></tr>';
    document.getElementById('gaDevices').innerHTML=(g.devices||[]).length?g.devices.map(function(r){{
      return '<tr><td>'+esc(r.device)+'</td><td>'+r.users+'</td><td>'+r.sessions+'</td></tr>';
    }}).join(''):'<tr><td colspan="3">Ingen data</td></tr>';
    document.getElementById('gaEvents').innerHTML=(g.events||[]).length?g.events.map(function(r){{
      return '<tr><td>'+esc(EVNAMES[r.event]||r.event)+'</td><td>'+r.count+'</td></tr>';
    }}).join(''):'<tr><td colspan="2">Ingen hendelser registrert ennå</td></tr>';
    document.getElementById('gaPages').innerHTML=(g.pages||[]).length?g.pages.map(function(r){{
      return '<tr><td><a href="'+esc(r.path)+'">'+esc(r.path)+'</a></td><td>'+r.views+'</td><td>'+r.users+'</td><td>'+dur(r.avg_sec)+'</td></tr>';
    }}).join(''):'<tr><td colspan="4">Ingen data</td></tr>';

    var evn=g.events_by_page||[];
    document.getElementById('gaEvPages').innerHTML=evn.length?evn.map(function(r){{return '<tr><td><a href="'+esc(r.path)+'">'+esc(r.path)+'</a></td><td>'+esc(EVNAMES[r.event]||r.event)+'</td><td>'+r.count+'</td></tr>';}}).join(''):'<tr><td colspan="3">Ingen handlinger registrert ennå</td></tr>';
    var pn=g.pinterest||[];
    document.getElementById('gaPin').innerHTML=pn.length?pn.map(function(r){{return '<tr><td><a href="'+esc(r.path)+'">'+esc(r.path)+'</a></td><td>'+r.sessions+'</td><td>'+r.users+'</td><td>'+dur(r.avg_sec)+'</td></tr>';}}).join(''):'<tr><td colspan="4">Ingen Pinterest-besøk registrert ennå</td></tr>';
  }}
  var gscState={{q:'',mode:'all',qSort:{{k:'impressions',dir:-1}},pSort:{{k:'impressions',dir:-1}}}};
  function gscMatch(r, txt){{
    if(gscState.mode==='clicks'&&!(r.clicks>0))return false;
    if(gscState.mode==='top3'&&!(r.pos>0&&r.pos<=3))return false;
    if(gscState.mode==='opp'&&!(r.pos>3&&r.pos<=15))return false;
    if(gscState.q&&txt.toLowerCase().indexOf(gscState.q)===-1)return false;
    return true;
  }}
  function gscSort(arr, st){{
    return arr.slice().sort(function(a,b){{
      var av=a[st.k], bv=b[st.k];
      if(typeof av==='string')return av.localeCompare(bv,'nb')*st.dir;
      return (av-bv)*st.dir || (b.impressions-a.impressions);
    }});
  }}
  function renderGSC(){{
    if(!gData||!gData.gsc)return;
    var sc=gData.gsc;
    document.querySelectorAll('[data-gf]').forEach(function(b){{b.className='btn '+(b.dataset.gf===gscState.mode?'btn-primary':'btn-outline');}});
    document.querySelectorAll('th.sortable').forEach(function(th){{
      var st=th.dataset.gt==='q'?gscState.qSort:gscState.pSort;
      th.dataset.dir=(st.k===th.dataset.sk)?(st.dir>0?'asc':'desc'):'';
    }});
    var qs=gscSort((sc.queries||[]).filter(function(r){{return gscMatch(r, r.query);}}), gscState.qSort);
    document.getElementById('gscQCount').textContent='('+qs.length+')';
    document.getElementById('gscQueries').innerHTML=qs.length?qs.map(function(r){{
      return '<tr><td>'+esc(r.query)+'</td><td>'+r.clicks+'</td><td>'+r.impressions+'</td><td>'+String(r.ctr).replace('.',',')+'%</td><td>'+posBadge(r.pos)+'</td></tr>';
    }}).join(''):'<tr><td colspan="5">Ingen treff for filteret</td></tr>';
    var ps=gscSort((sc.pages||[]).filter(function(r){{
      var qtxt=(r.queries||[]).map(function(q){{return q.q;}}).join(' ');
      return gscMatch(r, r.page+' '+qtxt);
    }}), gscState.pSort);
    document.getElementById('gscPCount').textContent='('+ps.length+')';
    document.getElementById('gscPages').innerHTML=ps.length?ps.map(function(r){{
      var subQs=(r.queries||[]).map(function(q){{return esc(q.q)+' ('+q.impressions+')';}}).join(', ');
      var sub='<div class="muted" style="font-size:12px;margin-top:2px">'+(subQs||'Skjult av Google (få søk)')+'</div>';
      return '<tr><td><a href="'+esc(r.page)+'">'+esc(r.page)+'</a>'+sub+'</td><td>'+r.clicks+'</td><td>'+r.impressions+'</td><td>'+posBadge(r.pos)+'</td></tr>';
    }}).join(''):'<tr><td colspan="4">Ingen treff for filteret</td></tr>';
  }}

  function sumLast(arr,k,from,to){{var a=arr.slice(from,to),t=0;a.forEach(function(r){{t+=(r[k]||0);}});return t;}}
  function delta(el,now,prev){{
    if(!prev&&!now){{el.textContent='';el.className='delta';return;}}
    if(!prev){{el.textContent='ny (forrige uke: 0)';el.className='delta up';return;}}
    var d=Math.round((now-prev)/prev*100);
    el.textContent=(d>0?'+':'')+d+' % mot forrige uke ('+prev+')';
    el.className='delta '+(d>0?'up':(d<0?'down':''));
  }}
  function chip(label,state,text){{return '<span class="src-chip '+state+'"><b>'+label+'</b> '+esc(text)+'</span>';}}
  function renderSummary(){{
    var d=gData; if(!d)return;
    var g30=d.ga4&&d.ga4['30'];
    if(g30){{
      var bd=g30.by_day||[];
      var now=sumLast(bd,'sessions',-7), prev=sumLast(bd,'sessions',-14,-7);
      document.getElementById('sumSess').textContent=now; delta(document.getElementById('sumSessD'),now,prev);
      var evs=g30.events||[], tot=evs.reduce(function(s,e){{return s+e.count;}},0);
      document.getElementById('sumAct').textContent=tot;
      document.getElementById('sumActD').textContent=evs.map(function(e){{return (EVNAMES[e.event]||e.event)+': '+e.count;}}).join(' · ');
    }}
    if(d.gsc){{
      var gb=d.gsc.by_day||[];
      var c1=sumLast(gb,'clicks',-7), c0=sumLast(gb,'clicks',-14,-7), i1=sumLast(gb,'impressions',-7), i0=sumLast(gb,'impressions',-14,-7);
      document.getElementById('sumClicks').textContent=c1; delta(document.getElementById('sumClicksD'),c1,c0);
      document.getElementById('sumImpr').textContent=i1; delta(document.getElementById('sumImprD'),i1,i0);
    }}
  }}
  function renderChips(){{
    var d=gData, el=document.getElementById('srcChips'), h=chip('Supabase','ok','live nå, uten cookies');
    if(!d){{el.innerHTML=h+chip('GA4 og Search Console','bad','ingen data hentet');return;}}
    var errs=(d.errors||[]).join(' '), age=null;
    var m=/(\\d{{4}})-(\\d\\d)-(\\d\\d) (\\d\\d):(\\d\\d)/.exec(d.updated_at||'');
    if(m) age=(Date.now()-Date.UTC(+m[1],+m[2]-1,+m[3],+m[4],+m[5]))/3600000;
    var stale=age!==null&&age>36, when=d.updated_at?('hentet '+d.updated_at):'ukjent tidspunkt';
    h+=chip('GA4',(!d.ga4||/GA4|Auth/.test(errs))?'bad':(stale?'warn':'ok'),(!d.ga4?'ikke hentet':when)+(stale?' (eldre enn 1,5 døgn)':''));
    h+=chip('Search Console',(!d.gsc||/Search Console|Auth/.test(errs))?'bad':(stale?'warn':'ok'),(!d.gsc?'ikke hentet':(d.gsc.range+' (ca. 2 dager forsinket)')));
    el.innerHTML=h;
  }}
  function renderTodo(){{
    var d=gData, el=document.getElementById('todoList'), items=[];
    if(!d||(!d.gsc&&!d.ga4)){{el.innerHTML='<li>Ingen Google-data å vurdere ennå.</li>';return;}}
    if(d.gsc){{
      var pg=(d.gsc.pages||[]).filter(function(r){{return r.impressions>=20&&r.ctr<3&&/^\\/(20|en\\/20|fest)/.test(r.page);}}).sort(function(a,b){{return b.impressions-a.impressions;}}).slice(0,3);
      pg.forEach(function(r){{items.push('<b>Lav klikkrate:</b> <a href="'+esc(r.page)+'">'+esc(r.page)+'</a> vises '+r.impressions+' ganger men gir '+r.clicks+' klikk ('+String(r.ctr).replace('.',',')+' %). Skriv om tittel og beskrivelse (SEO-feltene) så de frister mer.');}});
      var qs=(d.gsc.queries||[]).filter(function(r){{return r.pos>3&&r.pos<=15&&r.impressions>=5;}}).sort(function(a,b){{return b.impressions-a.impressions;}}).slice(0,3);
      qs.forEach(function(r){{items.push('<b>Nær toppen:</b> «'+esc(r.query)+'» ligger på plass '+String(r.pos).replace('.',',')+' ('+r.impressions+' visninger). Ta ordet inn i tittel og overskrift, og lenk til siden fra andre oppskrifter.');}});
      var old=(d.gsc.pages||[]).filter(function(r){{return /^\\/search\\/|^https?:/.test(r.page);}}).slice(0,2);
      old.forEach(function(r){{items.push('<b>Gammel Blogger-adresse i Google:</b> '+esc(r.page)+' ('+r.impressions+' visninger). Videresendingen er på plass, så den forsvinner av seg selv; ingen handling.');}});
    }}
    var g=d.ga4&&d.ga4['30'];
    if(g&&!(g.events||[]).length) items.push('<b>Ingen favoritter, delinger eller stjerner registrert i GA4.</b> Enten er det ikke brukt ennå, eller så mangler registrering av «recipe» som egendefinert dimensjon i GA4 (Admin → Egendefinerte definisjoner).');
    if(!items.length) items.push('Ingenting skiller seg ut akkurat nå.');
    el.innerHTML=items.map(function(x){{return '<li>'+x+'</li>';}}).join('');
  }}
  function renderExtras(){{renderSummary();renderChips();renderTodo();}}
  function loadGoogle(){{
    fetch('./google.json?t='+Date.now()).then(function(r){{return r.ok?r.json():null;}}).then(function(d){{
      gData=d;
      if(!d){{renderChips();return;}}
      if(d.updated_at) document.getElementById('stUpdated').textContent='Google-tall sist hentet: '+d.updated_at+' · Supabase-tall oppdateres i sanntid.';
      var errBox=document.getElementById('stErrors');
      if(d.errors&&d.errors.length){{errBox.hidden=false;errBox.innerHTML='<strong>Merk fra Google-henting:</strong> '+d.errors.map(esc).join(' · ');}}
      renderGA(gaDays);
      renderExtras();
      if(d.gsc){{
        var sc=d.gsc, sm=sc.summary;
        document.getElementById('gscRange').textContent='Periode: '+sc.range+' ('+sc.site+')';
        document.getElementById('gscClicks').textContent=sm.clicks;
        document.getElementById('gscImpr').textContent=sm.impressions;
        document.getElementById('gscCtr').textContent=String(sm.ctr).replace('.',',')+'%';
        document.getElementById('gscPos').textContent=String(sm.pos).replace('.',',');
        renderGSC();
      }}
    }}).catch(function(){{}});
  }}
  document.getElementById('gscFilter').addEventListener('input',function(e){{gscState.q=e.target.value.trim().toLowerCase();renderGSC();}});
  document.querySelectorAll('[data-gf]').forEach(function(b){{b.addEventListener('click',function(){{gscState.mode=b.dataset.gf;renderGSC();}});}});
  document.querySelectorAll('th.sortable').forEach(function(th){{
    th.addEventListener('click',function(){{
      var st=th.dataset.gt==='q'?gscState.qSort:gscState.pSort, k=th.dataset.sk;
      if(st.k===k)st.dir=-st.dir;
      else{{st.k=k;st.dir=(k==='pos'||k==='query'||k==='page')?1:-1;}}
      renderGSC();
    }});
  }});
  document.querySelectorAll('[data-days]').forEach(function(b){{b.addEventListener('click',function(){{loadSupa(+b.dataset.days);}});}});
  document.querySelectorAll('[data-ga]').forEach(function(b){{b.addEventListener('click',function(){{renderGA(b.dataset.ga);}});}});
  document.getElementById('statsRefresh').addEventListener('click',function(){{loadSupa(days);loadRatings();loadGoogle();}});
  var ts=document.getElementById('toggleSelf');
  function updSelf(){{var off=localStorage.getItem('oppskrift_no_track')==='1';ts.textContent=off?'Egne besøk ignoreres i denne nettleseren (klikk for å slå på telling)':'Ignorer mine egne besøk i denne nettleseren';}}
  ts.addEventListener('click',function(){{if(localStorage.getItem('oppskrift_no_track')==='1')localStorage.removeItem('oppskrift_no_track');else localStorage.setItem('oppskrift_no_track','1');updSelf();}});
  updSelf(); loadSupa(30); loadRatings(); loadGoogle();
}})();
</script>
</body></html>'''

def write(path, content):
    f = DIST / (LANGDIR + path); f.parent.mkdir(parents=True, exist_ok=True); f.write_text(content, encoding='utf-8')

if DIST.exists(): shutil.rmtree(DIST)
DIST.mkdir()
for f in ['style.css', 'app.js', 'favicon.svg', 'logo.png']: shutil.copy(ROOT / 'src' / f, DIST / f)
shutil.copytree(ROOT / 'src/img', DIST / 'img')
if (ROOT / 'src/pins').exists(): shutil.copytree(ROOT / 'src/pins', DIST / 'pins')
if (ROOT / 'src/pins-en').exists(): shutil.copytree(ROOT / 'src/pins-en', DIST / 'pins-en')
for _lang in ('nb', 'en'):
    prep(_lang)
    FCANON.clear(); FCANON.update(fest_canon())
    FMEM.clear(); FMEM.update(fest_membership())
    write('index.html', page_index())
    for c in CATS: write(f'kategori/{c[0]}/index.html', page_category(c))
    for r in recipes:
        if not r['barn_only']: write(r['slug'] + '.html', page_recipe(r))
    write('personvern/index.html', page_privacy())
    write('kokebok/index.html', page_kokebok())
    write('barn/index.html', page_barn())
    for r in recipes:
        if r['slug'] in BARN: write('barn/' + r['slug'] + '.html', page_barn_recipe(r))
    write('fest/index.html', page_fest())
    for _m in _fest_data()['menus']:
        write(f'fest/{_m["id"]}/index.html', page_fest_menu(_m))
        for _c in _m['courses']:
            if _c.get('recipe'): write(f'fest/{_m["id"]}/{_c["id"]}/index.html', page_fest_course(_m, _c))
    for r in recipes:
        if not r['barn_only']: write('kokebok/' + r['slug'] + '.html', page_book(r))
prep('nb')
if not PREVIEW:
    write('404.html', page_404())
    write('stats/index.html', page_stats())
    _gs = ROOT / 'data/google_stats.json'
    write('stats/google.json', _gs.read_text(encoding='utf-8') if _gs.exists() else '{}')
    _fest_rel = ['fest/'] + [f'fest/{_m["id"]}/' for _m in _fest_data()['menus']] + [f'fest/{_m["id"]}/{_c["id"]}/' for _m in _fest_data()['menus'] for _c in _m['courses'] if _c.get('recipe')]
    rel = ['', 'kokebok/', 'barn/', 'personvern/'] + [f'kategori/{c[0]}/' for c in CATS] + _fest_rel + [r['slug'] + '.html' for r in recipes if r['slug'] not in FCANON and not r['barn_only']] + [f'barn/{r["slug"]}.html' for r in recipes if r['slug'] in BARN]
    dates = {r['slug'] + '.html': r['published'] for r in recipes}
    dates.update({f'barn/{r["slug"]}.html': r['published'] for r in recipes if r['slug'] in BARN})
    def entry(path, L):
        u = SITE + '/' + ('en/' if L == 'en' else '') + path
        alts = ''.join(f'<xhtml:link rel="alternate" hreflang="{x}" href="{SITE}/{"en/" if x == "en" else ""}{path}"/>' for x in ('nb', 'en')) + f'<xhtml:link rel="alternate" hreflang="x-default" href="{SITE}/{path}"/>'
        return f'<url><loc>{u}</loc><lastmod>{dates.get(path, TODAY)}</lastmod>{alts}</url>\n'
    write('sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + ''.join(entry(pth, L) for pth in rel for L in ('nb', 'en')) + '</urlset>\n')
    write('robots.txt', f'User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n')
    # RSS-feeder (norsk + engelsk; Pinterest henter nye oppskrifter herfra og lager pins automatisk)
    def _rfc(d):
        import datetime, email.utils
        return email.utils.format_datetime(datetime.datetime.fromisoformat(d + 'T08:00:00+00:00'))
    FEED_SKIP = {'2026/11/char-siu-ribbe-kalrabistappe', '2026/11/pinnekjott-patatas-bravas'}  # pinnes manuelt 25. des.
    EN_FEED_SINCE = '2026-12-03'  # kun nye oppskrifter i /en/feed.xml, så tidligere publiserte engelske pins ikke legges ut dobbelt
    FEST_FEED_SINCE = '2026-12-07'  # kun nye festmenyer og festretter i RSS, så eldre menyer ikke pinnes dobbelt
    def _build_feed(lang):
        prep(lang)
        pin_dir = 'pins-en' if lang == 'en' else 'pins'
        feed_url = f'{SITE}/{LANGDIR}feed.xml'
        entries = []
        pool = [x for x in new_first if x['slug'] not in FCANON and x['slug'] not in FEED_SKIP]
        if lang == 'en': pool = [x for x in pool if x['published'] >= EN_FEED_SINCE]
        for r in pool[:30]:
            n = LOCAL.get(r['slug'])
            if not n: continue
            pin = ROOT / f'src/{pin_dir}/{n}.jpg'
            pfile = pin if pin.exists() else (ROOT / f'src/img/{n}-1200.jpg')
            iu = f'{SITE}/{pin_dir}/{n}.jpg' if pin.exists() else f'{SITE}/img/{n}-1200.jpg'
            entries.append((r['published'], r['title'], f'{SITE}/{LANGDIR}{r["slug"]}.html', SEO.get(r['slug'], {}).get('d') or r.get('note', ''), pfile, iu))
        for m in _fest_data()['menus']:
            pub = m.get('published') or ''
            if pub < FEST_FEED_SINCE: continue
            fseo = FEST_SEO.get(m['id'], {}).get(lang)
            m_title = fseo[0] if fseo else m['title'][lang]
            m_desc = fseo[1] if fseo else m['intro'][lang]
            mpin = ROOT / f'src/{pin_dir}/fest-{m["id"]}.jpg'
            first_img = next((c['image'] for c in m['courses'] if c.get('image')), None)
            if mpin.exists():
                entries.append((pub, m_title, f'{SITE}/{LANGDIR}fest/{m["id"]}/', m_desc, mpin, f'{SITE}/{pin_dir}/fest-{m["id"]}.jpg'))
            elif first_img:
                pfile = ROOT / f'src/img/{first_img}-1200.jpg'
                entries.append((pub, m_title, f'{SITE}/{LANGDIR}fest/{m["id"]}/', m_desc, pfile, f'{SITE}/img/{first_img}-1200.jpg'))
            for c in m['courses']:
                if not (c.get('recipe') and c.get('image')): continue
                img = c['image']
                cpin = ROOT / f'src/{pin_dir}/{img}.jpg'
                pfile = cpin if cpin.exists() else (ROOT / f'src/img/{img}-1200.jpg')
                iu = f'{SITE}/{pin_dir}/{img}.jpg' if cpin.exists() else f'{SITE}/img/{img}-1200.jpg'
                entries.append((pub, c['name'][lang], f'{SITE}/{LANGDIR}fest/{m["id"]}/{c["id"]}/', c['desc'][lang], pfile, iu))
        # Pin-varianter fra kø (data/pin-queue.json): én ny variant per dato; egen lenke (utm) gir egen pin og sporing i GA4
        _qf = ROOT / 'data/pin-queue.json'
        if lang == 'nb' and _qf.exists():
            for q in json.loads(_qf.read_text(encoding='utf-8')):
                if q['date'] > TODAY: continue
                r = by_slug.get(q['slug']); n = LOCAL.get(q['slug'])
                vpin = ROOT / f'src/pins/{n}-{q["variant"]}.jpg' if n else None
                if not r or not vpin or not vpin.exists(): continue
                entries.append((q['date'], r['title'], f'{SITE}/{r["slug"]}.html?utm_source=pinterest&amp;utm_medium=social&amp;utm_campaign={q["variant"]}',
                                SEO.get(r['slug'], {}).get('d') or r.get('note', ''), vpin, f'{SITE}/pins/{n}-{q["variant"]}.jpg'))
        entries.sort(key=lambda x: x[0], reverse=True)
        items = ''
        for pub, ttl, link, sd, pfile, iu in entries[:30]:
            plen = pfile.stat().st_size if pfile.exists() else 0
            pw, ph = _jpg_size(pfile)
            items += (f'<item><title>{E(ttl)}</title><link>{link}</link><guid isPermaLink="true">{link}</guid>'
                      f'<pubDate>{_rfc(pub)}</pubDate><description>{E(sd)}</description>'
                      f'<enclosure url="{iu}" type="image/jpeg" length="{plen}"/><media:content url="{iu}" medium="image" type="image/jpeg" width="{pw or 1000}" height="{ph or 1500}"/></item>\n')
        desc_txt = 'Recipes, feast menus and cookbook.' if lang == 'en' else 'Oppskrifter, festmenyer og kokebok.'
        write('feed.xml', '<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0" xmlns:media="http://search.yahoo.com/mrss/" xmlns:atom="http://www.w3.org/2005/Atom"><channel>'
              f'<title>{E(NAME)} – {AUTHOR}</title><link>{SITE}/{LANGDIR}</link><atom:link href="{feed_url}" rel="self" type="application/rss+xml"/>'
              f'<description>{desc_txt}</description><language>{lang}</language>\n' + items + '</channel></rss>\n')
    _build_feed('en')
    _build_feed('nb')
    adsfile = ROOT / 'src/ads.txt'
    if adsfile.exists(): shutil.copy(adsfile, DIST / 'ads.txt')
    # 301-omdirigering av gamle Blogger-etiketter til nye kategorisider
    labels = {}
    for r in recipes:
        for t in r['tags']: labels.setdefault(t, {}).setdefault(r['cat'], 0); labels[t][r['cat']] += 1
    red = ''.join(f'Redirect 301 /search/label/{t} /kategori/{max(v, key=v.get)}/\n' for t, v in sorted(labels.items()))
    # GitHub Pages: ingen .htaccess, så gamle Blogger-adresser får små videresendingssider
    (DIST / 'CNAME').write_text('oppskrift.sandvold.as\n')
    def redirect_page(to):
        full = SITE + to
        return f'<!doctype html><html lang="nb"><head><meta charset="utf-8"><title>Flyttet</title><meta name="robots" content="noindex"><link rel="canonical" href="{full}"><meta http-equiv="refresh" content="0; url={full}"></head><body><p>Siden har flyttet: <a href="{full}">{full}</a></p><script>location.replace({json.dumps(full)})</script></body></html>'
    for t, v in labels.items(): write(f'search/label/{t}.html', redirect_page(f'/kategori/{max(v, key=v.get)}/'))
    write('search/label.html', redirect_page('/'))
    # Gamle Blogger-arkivsider (/ÅÅÅÅ/ og /ÅÅÅÅ/MM/) -> forsiden, og /search/label/ uten navn
    write('search/label/index.html', redirect_page('/'))
    for _y in range(2015, 2022):
        write(f'{_y}/index.html', redirect_page('/'))
        for _m in range(1, 13): write(f'{_y}/{_m:02d}/index.html', redirect_page('/'))
    write('.htaccess', f'''# Genereres av build.py
ErrorDocument 404 /404.html
DirectoryIndex index.html
Options -Indexes
RewriteEngine On
RewriteCond %{{HTTPS}} off
RewriteRule ^ https://%{{HTTP_HOST}}%{{REQUEST_URI}} [L,R=301]
# Blogger-parametere (?m=1 / ?m=0) fjernes
RewriteCond %{{QUERY_STRING}} (^|&)m=[01](&|$)
RewriteRule ^(.*)$ /$1? [L,R=301]
# Blogger-arkivsider (/2021/04/) -> forsiden
RewriteRule ^20[0-9]{{2}}/[0-9]{{2}}/?$ / [L,R=301]
RewriteRule ^20[0-9]{{2}}/?$ / [L,R=301]
# Gamle Blogger-etiketter -> nye kategorisider
{red}Redirect 301 /search/label /
Redirect 301 /feeds/posts/default /sitemap.xml
<IfModule mod_deflate.c>
AddOutputFilterByType DEFLATE text/html text/css application/javascript application/json image/svg+xml
</IfModule>
<IfModule mod_expires.c>
ExpiresActive On
ExpiresByType text/css "access plus 1 week"
ExpiresByType application/javascript "access plus 1 week"
ExpiresByType image/svg+xml "access plus 1 month"
</IfModule>
''')
print('Bygget', len(recipes), 'oppskrifter ->', DIST, '(%d filer)' % sum(1 for _ in DIST.rglob('*') if _.is_file()))
