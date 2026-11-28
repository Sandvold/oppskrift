#!/usr/bin/env python3
"""Bygger hele nettstedet til dist/ fra data/recipes.json.
Bruk:  python3 build.py            (produksjon, penke mappe-URL-er)
       python3 build.py --preview  (lenker til index.html, for forhåndsvisning uten webserver)"""
import json, re, shutil, sys, html, os
from pathlib import Path
SITE = 'https://oppskrift.sandvold.as'
NAME = 'Oppskrift'
AUTHOR = 'Kristoffer Sandvold'
PREVIEW = '--preview' in sys.argv
DIRIDX = 'index.html' if PREVIEW else ''
ROOT = Path(__file__).parent
DIST = ROOT / ('dist-preview' if PREVIEW else 'dist')
E = html.escape

CATS = [
 ('fisk-sjomat', 'Fisk & sjømat', 'Fra sprøstekt laks, dorado og kveite til dampet rødspette med ingefær og soya. Enkle, friske retter der råvaren spiller hovedrollen.'),
 ('asiatisk-thai', 'Asiatisk & Thai', 'Raske, aromatiske hverdagsretter med lime, chili, fiskesaus og friske urter, klare på 10 til 30 minutter.'),
 ('meksikansk-taco', 'Meksikansk & taco', 'Alt til et komplett tacobord: langtidskokt carnitas, grillet maissalat, syrlig kål og fersk pico de gallo.'),
 ('italiensk-pasta', 'Italiensk & pasta', 'Hjemmelaget pasta, fersk pizzasaus, sprø pizzabunn, reker i hvitløkssmør og klassisk kylling cacciatore.'),
 ('tilbehor-gront', 'Tilbehør & grønt', 'Kremede pureer og andre tilbehør som løfter hovedretten: enkle, smakfulle grønnsaker og sauser til kjøtt og fisk.'),
 ('bakst-dessert', 'Bakst & dessert', 'Luftige pitabrød, sprø baguetter, saftige kanelboller med kremostglasur og mørk, konfektaktig brownie.'),
]
CATMAP = {c[0]: c for c in CATS}
def classify(tags):
    l = [t.lower() for t in tags]
    if any(t in l for t in ['fisk', 'sei', 'isgalte', 'rødspette']): return 'fisk-sjomat'
    if any(t in l for t in ['thai', 'asiatisk']): return 'asiatisk-thai'
    if any(t in l for t in ['meksikansk', 'taco']): return 'meksikansk-taco'
    if any(t in l for t in ['italiensk', 'pasta']): return 'italiensk-pasta'
    if any(t in l for t in ['puré', 'grønnsaker']): return 'tilbehor-gront'
    return 'bakst-dessert'
CREDIT = {'laks-med': 'Foto: BBC', 'ishavsrye': 'Foto: Food Network'}

recipes = json.load(open(ROOT / 'data/recipes.json'))
for r in recipes:
    r['cat'] = classify(r['tags'])
    m = re.match(r'^(.*?)\s*\((.*)\)\s*$', r['title'])
    r['h1'], r['sub'] = (m.group(1), m.group(2)[0].upper() + m.group(2)[1:]) if m else (r['title'], '')
    r['credit'] = next((v for k, v in CREDIT.items() if k in r['slug']), '')
    r['flat'] = [i for g in r['groups'] for i in g['items']]
    r['steps_text'] = [s for s in r['steps'] if isinstance(s, str)]
by_slug = {r['slug']: r for r in recipes}
site_order = sorted(recipes, key=lambda r: (r['published'], r['title']))

def prefix(depth): return '../' * depth
def url(path, depth):
    """Relativ lenke til en sti på nettstedet. path er f.eks. '2021/04/carnitas.html' eller 'kategori/fisk-sjomat/' eller ''."""
    if path.endswith('/') or path == '': path = path + DIRIDX
    return (prefix(depth) + path) or ('./' if depth == 0 else prefix(depth))
def img_url(u, size):
    if not u: return ''
    return re.sub(r'/(s\d+|w\d+-h\d+)/([^/]+)$', r'/s%d/\2' % size, u) if 'googleusercontent' in u else u
LOCAL = json.loads((ROOT / 'data/images.json').read_text(encoding='utf-8'))
def local_img(r, size, depth=None):
    n = LOCAL.get(r['slug'])
    if not n: return None
    return (SITE + '/' if depth is None else '../' * depth) + f'img/{n}-{size}.jpg'
def iso_dur(mn): h, m = divmod(mn, 60); return 'PT' + (f'{h}H' if h else '') + (f'{m}M' if m else ('' if h else '0M'))
def fav_svg(): return '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M21 8.25c0-2.485-2.099-4.5-4.688-4.5-1.935 0-3.597 1.126-4.312 2.733-.715-1.607-2.377-2.733-4.313-2.733C5.1 3.75 3 5.765 3 8.25c0 7.22 9 12 9 12s9-4.78 9-12z"/></svg>'
ICON_BOOK = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/><path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"/><path d="M9 7h6"/><path d="M9 11h4"/></svg>'
ICON_DICE = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><rect x="2" y="2" width="20" height="20" rx="5"/><circle cx="8.5" cy="8.5" r="1.4" fill="currentColor"/><circle cx="15.5" cy="15.5" r="1.4" fill="currentColor"/><circle cx="15.5" cy="8.5" r="1.4" fill="currentColor"/><circle cx="8.5" cy="15.5" r="1.4" fill="currentColor"/></svg>'

SEO = json.loads((ROOT / 'data/seo.json').read_text(encoding='utf-8'))
CFG = json.loads((ROOT / 'data/site.json').read_text(encoding='utf-8'))
TODAY = __import__('datetime').date.today().isoformat()

def tracking():
    ga, ad = CFG.get('ga_id', ''), CFG.get('adsense', '')
    if not (ga or ad): return ''
    out = """<script>
window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}
(function(){var g='denied';try{if(localStorage.getItem('oppskrift_consent_v1')==='granted')g='granted';}catch(e){}
gtag('consent','default',{ad_storage:g,analytics_storage:g,ad_user_data:g,ad_personalization:g,wait_for_update:500});})();
gtag('set','ads_data_redaction',true);
</script>
"""
    if ga: out += '<script async src="https://www.googletagmanager.com/gtag/js?id=' + ga + '"></script>\n<script>gtag("js",new Date());gtag("config","' + ga + '");</script>\n'
    if ad: out += f'<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={ad}" crossorigin="anonymous"></script>\n'
    return out

def consent_banner():
    if not (CFG.get('ga_id') or CFG.get('adsense')): return ''
    return """<div id="consent" class="consent no-print" role="dialog" aria-label="Informasjonskapsler" hidden>
  <p>Vi bruker informasjonskapsler til statistikk og annonser. Du velger selv.</p>
  <div><button type="button" class="btn btn-primary" id="consentYes">Godta</button> <button type="button" class="btn" id="consentNo">Bare nødvendige</button></div>
</div>"""

def head(title, desc, path, depth, extra='', og_img=None, og_type='website', canon=None):
    canon = canon or SITE + '/' + (path if not path.endswith('index.html') else path[:-10])
    p = prefix(depth)
    img = og_img or ''
    return f'''<!doctype html>
<html lang="nb" data-root="{p or './'}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<link rel="canonical" href="{E(canon)}">
<meta property="og:site_name" content="{NAME}">
<meta property="og:type" content="{og_type}">
<meta property="og:title" content="{E(title)}">
<meta property="og:description" content="{E(desc)}">
<meta property="og:url" content="{E(canon)}">
<meta property="og:locale" content="nb_NO">
{f'<meta property="og:image" content="{E(img)}">' if img else ''}
<meta name="theme-color" content="#FAF8F5">
<link rel="icon" href="{p}favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@0,9..144,400;0,9..144,600;0,9..144,700;0,9..144,800;1,9..144,400&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{p}style.css">
{extra}
{tracking()}</head>'''

def header(depth, active='overview'):
    ao = ' aria-current="page"' if active == 'overview' else ''
    ak = ' aria-current="page"' if active == 'kokebok' else ''
    return f'''<header class="site-header no-print">
  <div class="wrap bar">
    <a class="brand" href="{url('', depth)}"><span class="brand-mark">{ICON_BOOK}</span><span><span class="brand-name">{NAME}</span><span class="brand-sub">Oppskrifter inspirert av alt mulig</span></span></a>
    <nav class="tabs" aria-label="Visning"><a class="tab" href="{url('', depth)}"{ao}>Oversikt</a><a class="tab tab-book" href="{url('kokebok/', depth)}"{ak}>Kokebok</a></nav>
    <nav class="bar-actions" aria-label="Hovedmeny">
      <button type="button" class="btn btn-ghost" id="favNav" title="Vis lagrede favoritter">{fav_svg()}<span class="hide-sm">Favoritter</span><span class="count" id="favCount">0</span></button>
      <button type="button" class="btn btn-primary" id="randomBtn" title="Trekk en tilfeldig middag">{ICON_DICE}<span class="hide-sm">Tilfeldig middag</span></button>
    </nav>
  </div>
</header>'''

def footer(depth):
    cats = ''.join(f'<a href="{url("kategori/" + c[0] + "/", depth)}">{E(c[1])}</a>' for c in CATS)
    return f'''<footer class="site-footer no-print">
  <div class="wrap foot">
    <div><strong class="serif">{NAME}</strong><span> – oppskrifter inspirert av alt mulig, testet og prøvd ut til jeg liker dem. Av {AUTHOR}.</span></div>
    <nav class="foot-links" aria-label="Kategorier"><a href="{url('', depth)}">Alle oppskrifter</a><a href="{url('kokebok/', depth)}">Kokeboken</a>{cats}<a href="{url('personvern/', depth)}">Personvern</a></nav>
  </div>
</footer>
<div id="toast" class="toast no-print" role="status" aria-live="polite"></div>
{consent_banner()}'''

def index_json(depth):
    data = [{'t': r['title'], 'u': r['slug'] + '.html'} for r in site_order]
    return '<script id="recipe-index" type="application/json">' + json.dumps(data, ensure_ascii=False) + '</script>'

def card(r, depth):
    link = url(r['slug'] + '.html', depth)
    prev = ', '.join(r['flat'][:3]) + (' …' if len(r['flat']) > 3 else '')
    search = ' '.join([r['title'], ' '.join(r['tags']), CATMAP[r['cat']][1], ' '.join(r['flat']), ' '.join(r['steps_text'])]).lower()
    im = local_img(r, 640, depth) or img_url(r['image'], 640)
    return f'''<article class="card" data-slug="{E(r['slug'])}" data-cat="{r['cat']}" data-min="{r['minutes']}" data-date="{r['published']}" data-title="{E(r['title'].lower())}" data-search="{E(search)}">
  <div class="card-img img-box"><img src="{E(im)}" alt="" loading="lazy" onerror="this.parentNode.classList.add('noimg');this.remove()"><span class="card-cat">{E(CATMAP[r['cat']][1])}</span></div>
  <button type="button" class="fav" data-fav="{E(r['slug'])}" aria-pressed="false" aria-label="Lagre {E(r['title'])} i favoritter">{fav_svg()}</button>
  <div class="card-body">
    <div class="card-meta">⏱ {E(r['time'])} · {len(r['flat'])} ingredienser</div>
    <h3><a class="stretch" href="{link}">{E(r['h1'])}</a></h3>
    {f'<div class="card-sub">{E(r["sub"])}</div>' if r['sub'] else ''}
    <p>{E(prev)}</p>
  </div>
</article>'''

def page_index():
    depth = 0
    n = len(recipes)
    pills = '<button type="button" class="pill active" data-cat="all">Alle <span>%d</span></button>' % n + ''.join(
        f'<button type="button" class="pill" data-cat="{c[0]}">{E(c[1])} <span>{sum(1 for r in recipes if r["cat"] == c[0])}</span></button>' for c in CATS)
    chapters = ''.join(f'''<a class="chapter" href="{url("kategori/" + c[0] + "/", depth)}"><span class="roman">{['I','II','III','IV','V','VI'][i]}</span><h3>{E(c[1])}</h3><p>{E(c[2])}</p><span class="more">{sum(1 for r in recipes if r["cat"] == c[0])} oppskrifter →</span></a>''' for i, c in enumerate(CATS))
    ld = {'@context': 'https://schema.org', '@type': 'WebSite', 'name': NAME, 'url': SITE + '/', 'inLanguage': 'nb',
          'description': 'Oppskrifter inspirert av alt mulig, testet og prøvd ut sånn at jeg liker dem.', 'author': {'@type': 'Person', 'name': AUTHOR}}
    h = head('Oppskrifter: fisk, taco, thai og pasta – testet hjemme | Oppskrift', 'Hjemmelagde oppskrifter på fisk og sjømat, thai, taco, pasta, brød og dessert. Alle testet hjemme, med tid, mengder og steg-for-steg.', 'index.html', depth,
             f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>')
    return h + f'''
<body class="page-home">
<a class="skip" href="#oppskrifter">Hopp til oppskriftene</a>
{header(depth)}
<main>
<section class="hero">
  <div class="wrap">
    <span class="eyebrow">Oversikt &amp; søk</span>
    <h1 class="serif">Hva skal vi lage i dag?</h1>
    <p class="lead">Søk på råvarer, filtrer på kjøkken eller tid, eller bla kapittel for kapittel. {n} oppskrifter, alle testet hjemme.</p>
    <div class="controls no-print">
      <label class="search"><span class="sr">Søk i oppskrifter</span>
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="11" cy="11" r="8"/><path d="M21 21l-4.35-4.35"/></svg>
        <input type="search" id="q" placeholder="Søk i tittel, ingredienser (lime, svineknoke, steinbit) eller steg …" autocomplete="off"></label>
      <div class="toggles">
        <button type="button" class="btn btn-outline" id="quick" aria-pressed="false">⚡ Under 30 min</button>
        <button type="button" class="btn btn-outline" id="onlyFav" aria-pressed="false"><span class="heart">♥</span> Kun favoritter</button>
        <label class="sr" for="sort">Sorter</label>
        <select id="sort" class="select"><option value="default">Standard rekkefølge</option><option value="alpha">Alfabetisk (A–Å)</option><option value="quickest">Raskest først</option><option value="newest">Nyeste først</option></select>
      </div>
    </div>
    <div class="pills no-print" id="pills" role="group" aria-label="Kjøkken">{pills}</div>
  </div>
</section>
<section class="wrap results" id="oppskrifter">
  <div class="results-bar"><p id="counter" aria-live="polite">Viser {n} av {n} oppskrifter</p><button type="button" class="link-btn" id="reset" hidden>Nullstill alle filtre</button></div>
  <div class="grid" id="grid">
{chr(10).join(card(r, depth) for r in site_order)}
  </div>
  <div class="empty" id="empty" hidden><h2 class="serif">Ingen oppskrifter funnet</h2><p>Prøv å fjerne et filter eller søke på en annen ingrediens.</p><button type="button" class="btn btn-primary" id="empty-reset">Vis alle {n} oppskrifter</button></div>
  <p class="intro-bottom">Her finner du norske hverdagsoppskrifter på fisk og sjømat, thai og asiatisk mat, taco og meksikansk, pasta og italiensk, samt hjemmebakt brød og dessert. Hver oppskrift har tilberedningstid, mengder du kan skalere og en fremgangsmåte du kan krysse av underveis.</p>
</section>
<section class="chapters-sec">
  <div class="wrap"><h2 class="serif">Bla i kapitler</h2><div class="chapters">{chapters}</div></div>
</section>
</main>
{footer(depth)}
{index_json(depth)}
<script src="{prefix(depth)}app.js" defer></script>
</body></html>'''

def page_category(c):
    depth = 2; slug, name, intro = c
    items = [r for r in site_order if r['cat'] == slug]
    ld = {'@context': 'https://schema.org', '@type': 'CollectionPage', 'name': name + ' – ' + NAME, 'url': f'{SITE}/kategori/{slug}/',
          'hasPart': [{'@type': 'Recipe', 'name': r['title'], 'url': f"{SITE}/{r['slug']}.html"} for r in items]}
    h = head(f'{name} – oppskrifter | {NAME}', f'{intro} {len(items)} oppskrifter.', f'kategori/{slug}/index.html', depth,
             f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>')
    return h + f'''
<body class="page-cat">
{header(depth)}
<main class="wrap results">
  <nav class="crumbs" aria-label="Brødsmulesti"><a href="{url('', depth)}">Oppskrifter</a><span>/</span><span>{E(name)}</span></nav>
  <h1 class="serif">{E(name)}</h1>
  <p class="lead">{E(intro)}</p>
  <div class="grid">{chr(10).join(card(r, depth) for r in items)}</div>
</main>
{footer(depth)}
{index_json(depth)}
<script src="{prefix(depth)}app.js" defer></script>
</body></html>'''

def page_recipe(r):
    path = r['slug'] + '.html'; depth = r['slug'].count('/')
    cat = CATMAP[r['cat']]
    same = [x for x in site_order if x['cat'] == r['cat']]
    i = same.index(r); prv = same[i - 1] if i > 0 else None; nxt = same[i + 1] if i < len(same) - 1 else None
    related = [x for x in same if x is not r][:3]
    big = local_img(r, 1200, depth) or img_url(r['image'], 1000)
    bigabs = local_img(r, 1200) or big
    seo = SEO[r['slug']]; desc = seo['d']
    if seo.get('y') and not r['servings']: r['servings'] = seo['y']
    ld = {'@context': 'https://schema.org', '@type': 'Recipe', 'name': r['title'], 'datePublished': r['published'], 'inLanguage': 'nb',
          'author': {'@type': 'Person', 'name': AUTHOR}, 'description': desc, 'totalTime': iso_dur(r['minutes']), 'recipeCategory': cat[1],
          'keywords': ', '.join(r['tags']), 'recipeIngredient': r['flat'],
          'recipeInstructions': [{'@type': 'HowToStep', 'text': s} for s in r['steps_text']]}
    if bigabs: ld['image'] = [bigabs]
    if r['servings']: ld['recipeYield'] = r['servings']
    bc = {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': 1, 'name': 'Oppskrifter', 'item': SITE + '/'},
        {'@type': 'ListItem', 'position': 2, 'name': cat[1], 'item': f'{SITE}/kategori/{cat[0]}/'},
        {'@type': 'ListItem', 'position': 3, 'name': r['h1']}]}
    h = head(f"{seo['t']} | {NAME}", desc, path, depth, f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>\n<script type="application/ld+json">{json.dumps(bc, ensure_ascii=False)}</script>', og_img=bigabs, og_type='article')
    groups = ''
    for g in r['groups']:
        groups += (f'<h3 class="ing-group">{E(g["name"])}</h3>' if g['name'] else '') + '<ul class="ing-list">' + ''.join(
            f'<li><label><input type="checkbox" class="ing-cb"><span class="ing-text" data-orig="{E(x)}">{E(x)}</span></label></li>' for x in g['items']) + '</ul>'
    steps = ''; n = 0
    for s in r['steps']:
        if isinstance(s, dict): steps += f'<li class="step-head" role="presentation"><h3>{E(s["heading"])}</h3></li>'
        else: n += 1; steps += f'<li class="step" tabindex="0" role="checkbox" aria-checked="false"><span class="num">{n}</span><p>{E(s)}</p></li>'
    chips = f'<span class="chip">⏱ {E(r["time"])}</span>' + (f'<span class="chip">{E(r["servings"])}</span>' if r['servings'] else '')
    tags = ''.join(f'<span class="tag">#{E(t)}</span>' for t in r['tags'])
    nav = ''
    if prv: nav += f'<a class="pn" href="{url(prv["slug"] + ".html", depth)}"><small>← Forrige i kapittelet</small><span class="serif">{E(prv["h1"])}</span></a>'
    else: nav += '<span></span>'
    if nxt: nav += f'<a class="pn right" href="{url(nxt["slug"] + ".html", depth)}"><small>Neste i kapittelet →</small><span class="serif">{E(nxt["h1"])}</span></a>'
    return h + f'''
<body class="page-recipe" data-slug="{E(r['slug'])}">
{header(depth)}
<main class="wrap recipe">
  <nav class="crumbs no-print" aria-label="Brødsmulesti"><a href="{url('', depth)}">Oppskrifter</a><span>/</span><a href="{url('kategori/' + cat[0] + '/', depth)}">{E(cat[1])}</a><span>/</span><span>{E(r['h1'])}</span></nav>
  <article>
  <div class="r-top">
    <figure class="r-img img-box">{f'<img src="{E(big)}" alt="{E(r["title"])}" fetchpriority="high" decoding="async" onerror="this.parentNode.classList.add(&quot;noimg&quot;);this.remove()">' if big else ''}{f'<figcaption>{E(r["credit"])}</figcaption>' if r['credit'] and r['slug'] not in LOCAL else ''}</figure>
    <div class="r-head">
      <a class="cat-pill" href="{url('kategori/' + cat[0] + '/', depth)}">{E(cat[1])}</a>
      <h1 class="serif">{E(r['h1'])}</h1>
      {f'<p class="r-sub">{E(r["sub"])}</p>' if r['sub'] else ''}
      <div class="chips">{chips}</div>
      {f'<p class="r-note">{E(r["note"])}</p>' if r['note'] else ''}
      <div class="tags">{tags}</div>
      <div class="r-actions no-print">
        <button type="button" class="btn btn-outline" id="cook" aria-pressed="false">☀ Kokkemodus</button>
        <button type="button" class="btn btn-outline fav-btn" data-fav="{E(r['slug'])}" aria-pressed="false">{fav_svg()}<span class="fav-label">Lagre</span></button>
        <a class="btn btn-outline" href="{url('kokebok/' + r['slug'] + '.html', depth)}">Åpne i kokeboken</a>
        <button type="button" class="btn btn-outline" id="print">Skriv ut</button>
      </div>
    </div>
  </div>
  <div class="r-cols">
    <section class="ing-card" aria-labelledby="ing-h">
      <div class="ing-head"><h2 class="serif" id="ing-h">Ingredienser</h2><span class="small">{len(r['flat'])} stk</span></div>
      <div class="scale no-print" role="group" aria-label="Skaler mengder"><span>Skaler:</span>
        <button type="button" data-mult="0.5" aria-pressed="false">0,5x</button><button type="button" data-mult="1" aria-pressed="true">1x</button><button type="button" data-mult="1.5" aria-pressed="false">1,5x</button><button type="button" data-mult="2" aria-pressed="false">2x</button></div>
      {groups}
      <button type="button" class="btn btn-soft block no-print" id="copyList">Kopier handleliste</button>
    </section>
    <section class="steps-card" aria-labelledby="steps-h">
      <div class="ing-head"><h2 class="serif" id="steps-h">Fremgangsmåte</h2><span class="small no-print">Trykk på et steg for å krysse det av</span></div>
      <ol class="steps">{steps}</ol>
    </section>
  </div>
  </article>
  <nav class="pn-row no-print" aria-label="Flere oppskrifter">{nav}</nav>
  <section class="more no-print"><h2 class="serif">Flere i {E(cat[1])}</h2><div class="grid">{chr(10).join(card(x, depth) for x in related)}</div></section>
</main>
{footer(depth)}
{index_json(depth)}
<script src="{prefix(depth)}app.js" defer></script>
</body></html>'''


ROMAN = ['I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X']
NUMW = ['', 'ett', 'to', 'tre', 'fire', 'fem', 'seks', 'sju', 'åtte', 'ni', 'ti']
FEATURED = '2021/04/carnitas'
def chap_of(r):
    return [c[0] for c in CATS].index(r['cat'])

def page_kokebok():
    depth = 1
    feat = by_slug.get(FEATURED) or site_order[0]
    fd = SEO[feat['slug']]['d']
    fimg = local_img(feat, 1200, depth) or img_url(feat['image'], 1000)
    jump = ''.join(f'<a href="#kapittel-{ROMAN[i]}">Kapittel {ROMAN[i]}: {E(c[1])}</a>' for i, c in enumerate(CATS))
    chaps = ''
    for i, c in enumerate(CATS):
        items = [r for r in site_order if r['cat'] == c[0]]
        cards = ''
        for k, r in enumerate(items, 1):
            im = local_img(r, 640, depth) or img_url(r['image'], 640)
            first = r['steps_text'][0] if r['steps_text'] else ''
            cards += f'''<article class="kb-card"><div class="kb-thumb img-box">{f'<img src="{E(im)}" alt="" loading="lazy" onerror="this.parentNode.classList.add(&quot;noimg&quot;);this.remove()">' if im else ''}</div>
  <div class="kb-card-body"><div class="kb-nr">Nr. {ROMAN[i]}.{k} · ⏱ {E(r['time'])}</div><h3><a class="stretch" href="{url('kokebok/' + r['slug'] + '.html', depth)}">{E(r['h1'])}</a></h3><p>{E(first)}</p><span class="kb-more">{len(r['flat'])} ingredienser · Åpne bokoppslag →</span></div></article>'''
        chaps += f'''<section id="kapittel-{ROMAN[i]}" class="kb-chapter"><div class="kb-chap-head"><div><span class="kb-eyebrow">Kapittel {ROMAN[i]}</span><h2 class="serif">{E(c[1])}</h2><p>{E(c[2])}</p></div><span class="kb-count">{len(items)} oppskrifter</span></div><div class="kb-grid">{cards}</div></section>'''
    n = len(recipes)
    years = sorted({r['published'][:4] for r in recipes})
    h = head(f'Kokeboken – oppskrifter samlet i {NUMW[len(CATS)]} kapitler | ' + NAME, f'Kokeboken samler {n} hjemmetestede oppskrifter i {NUMW[len(CATS)]} kapitler: ' + ', '.join(c[1].lower() for c in CATS) + '. Les dem som bokoppslag med ingredienser og fremgangsmåte side om side.', 'kokebok/index.html', depth)
    return h + f'''
<body class="kb kb-index">
{header(depth, 'kokebok')}
<main>
<div class="kb-mast"><div class="wrap">
  <div class="kb-strip"><span class="kb-strong">{n} utvalgte oppskrifter · Samlet utgave</span><span>{NAME} – kokebok</span><span>{years[0]} – {years[-1]}</span></div>
  <div class="kb-title"><h1 class="serif">Kokeboken</h1><p class="serif">En kuratert samling av hverdagsfavoritter, langtidskokte klassikere og hjemmebakst, ordnet i {NUMW[len(CATS)]} kapitler.</p></div>
  <nav class="kb-jump" aria-label="Kapitler">{jump}</nav>
</div></div>
<div class="wrap kb-main">
  <section class="kb-hero">
    <a class="kb-hero-img img-box" href="{url('kokebok/' + feat['slug'] + '.html', depth)}" aria-label="{E(feat['h1'])}">{f'<img src="{E(fimg)}" alt="{E(feat["title"])}" fetchpriority="high">' if fimg else ''}</a>
    <div class="kb-hero-text"><span class="kb-badge">Ukens utvalgte oppskrift</span>
      <h2 class="serif"><a href="{url('kokebok/' + feat['slug'] + '.html', depth)}">{E(feat['h1'])}</a></h2>
      <p>{E(fd)}</p>
      <div class="kb-hero-meta"><span>⏱ {E(feat['time'])}</span><span>{E(feat['servings']) if feat['servings'] else ''}</span><span>{len(feat['flat'])} ingredienser</span></div>
      <a class="btn btn-dark" href="{url('kokebok/' + feat['slug'] + '.html', depth)}">Les oppskrift i bokvisning →</a></div>
  </section>
  {chaps}
</div>
</main>
{footer(depth)}
{index_json(depth)}
<script src="{prefix(depth)}app.js" defer></script>
</body></html>'''

def page_book(r):
    depth = r['slug'].count('/') + 1
    path = 'kokebok/' + r['slug'] + '.html'
    ci = chap_of(r); cat = CATS[ci]
    same = [x for x in site_order if x['cat'] == r['cat']]
    pos = same.index(r)
    prv = same[pos - 1] if pos > 0 else None; nxt = same[pos + 1] if pos < len(same) - 1 else None
    big = local_img(r, 1200, depth) or img_url(r['image'], 1000)
    seo = SEO[r['slug']]
    groups = ''
    for g in r['groups']:
        groups += (f'<h3 class="ing-group">{E(g["name"])}</h3>' if g['name'] else '') + '<ul class="ing-list">' + ''.join(
            f'<li><label><input type="checkbox" class="ing-cb"><span class="ing-text" data-orig="{E(x)}">{E(x)}</span></label></li>' for x in g['items']) + '</ul>'
    steps = ''; n = 0
    for s_ in r['steps']:
        if isinstance(s_, dict): steps += f'<h3 class="bk-sub">{E(s_["heading"])}</h3>'
        else:
            n += 1
            steps += f'<p class="bk-first">{E(s_)}</p>' if n == 1 else f'<div class="bk-step"><span class="bk-n serif">{n}.</span><p>{E(s_)}</p></div>'
    tags = ''.join(f'<span class="tag">#{E(t)}</span>' for t in r['tags'])
    pn = ''
    pn += f'<a class="pn" href="{url("kokebok/" + prv["slug"] + ".html", depth)}"><small>← Forrige i kapittelet</small><span class="serif">{E(prv["h1"])}</span></a>' if prv else '<span></span>'
    pn += f'<a class="pn right" href="{url("kokebok/" + nxt["slug"] + ".html", depth)}"><small>Neste i kapittelet →</small><span class="serif">{E(nxt["h1"])}</span></a>' if nxt else ''
    h = head(f"{r['h1']} – bokvisning | {NAME}", seo['d'], path, depth, og_img=(local_img(r, 1200) or big), og_type='article', canon=f"{SITE}/{r['slug']}.html")
    return h + f'''
<body class="kb kb-book" data-slug="{E(r['slug'])}">
{header(depth, 'kokebok')}
<main class="wrap kb-main">
  <div class="kb-top no-print">
    <a class="btn btn-soft" href="{url('kokebok/', depth)}">← Tilbake til innholdsfortegnelsen</a>
    <div class="kb-top-r"><span class="kb-eyebrow hide-sm">Kapittel {ROMAN[ci]}: {E(cat[1])}</span>
      <button type="button" class="btn btn-outline fav-btn" data-fav="{E(r['slug'])}" aria-pressed="false">{fav_svg()}<span class="fav-label">Lagre</span></button>
      <button type="button" class="btn btn-outline" id="print">Skriv ut</button></div>
  </div>
  <article class="kb-spread">
    <div class="kb-left">
      <figure class="kb-fig img-box">{f'<img src="{E(big)}" alt="{E(r["title"])}" fetchpriority="high" decoding="async" onerror="this.parentNode.classList.add(&quot;noimg&quot;);this.remove()">' if big else ''}</figure>
      <div class="kb-meta"><span class="kb-cat">{E(cat[1])}</span><span>⏱ {E(r['time'])}</span>{f"<span>· {E(r['servings'])}</span>" if r['servings'] else ''}</div>
      <div class="ing-head"><h2 class="serif">Ingredienser</h2><span class="small">{len(r['flat'])} stk</span></div>
      <div class="scale no-print" role="group" aria-label="Skaler mengder"><span>Skaler:</span>
        <button type="button" data-mult="0.5" aria-pressed="false">0,5x</button><button type="button" data-mult="1" aria-pressed="true">1x</button><button type="button" data-mult="1.5" aria-pressed="false">1,5x</button><button type="button" data-mult="2" aria-pressed="false">2x</button></div>
      {groups}
      <button type="button" class="btn btn-soft block no-print" id="copyList">Kopier handleliste</button>
    </div>
    <div class="kb-right">
      <div class="kb-eyebrow kb-terra">Kapittel {ROMAN[ci]} · Oppskrift {pos + 1} av {len(same)}</div>
      <h1 class="serif">{E(r['h1'])}</h1>
      {f'<p class="r-sub">{E(r["sub"])}</p>' if r['sub'] else ''}
      <div class="tags kb-tags">{tags}</div>
      <h2 class="serif kb-h2">Fremgangsmåte</h2>
      <div class="bk-steps">{steps}</div>
      <p class="kb-link no-print"><a href="{url(r['slug'] + '.html', depth)}">Se oppskriften i vanlig visning (med kokkemodus)</a></p>
      <nav class="pn-row no-print" aria-label="Flere oppskrifter">{pn}</nav>
    </div>
  </article>
</main>
{footer(depth)}
{index_json(depth)}
<script src="{prefix(depth)}app.js" defer></script>
</body></html>'''

def page_privacy():
    depth = 1
    h = head('Personvern og informasjonskapsler | ' + NAME, 'Slik bruker oppskrift.sandvold.as informasjonskapsler, Google Analytics og Google AdSense, og hvordan du endrer samtykket ditt.', 'personvern/index.html', depth)
    return h + f'''
<body>
{header(depth)}
<main class="wrap recipe" style="max-width:760px">
  <h1 class="serif">Personvern og informasjonskapsler</h1>
  <p class="lead">Sist oppdatert {TODAY}. Nettstedet drives av {AUTHOR} (Sandvold AS).</p>
  <h2 class="serif" style="margin-top:28px">Hva vi lagrer</h2>
  <p>Favoritter du lagrer og samtykkevalget ditt ligger bare i nettleseren din (localStorage). Ingenting av dette sendes til oss.</p>
  <h2 class="serif" style="margin-top:28px">Statistikk (Google Analytics)</h2>
  <p>Hvis du godtar, bruker vi Google Analytics 4 til å se hvilke oppskrifter som leses og hvor mange som besøker siden. Vi bruker det til å forbedre innholdet. Uten samtykke lagres ingen analyse-informasjonskapsler.</p>
  <h2 class="serif" style="margin-top:28px">Annonser (Google AdSense)</h2>
  <p>Siden kan vise annonser fra Google AdSense. Hvis du godtar, kan Google og samarbeidspartnere bruke informasjonskapsler og enhets-ID til å vise og måle annonser. Du kan lese mer i <a href="https://policies.google.com/technologies/partner-sites">Googles oversikt over hvordan data brukes</a>.</p>
  <h2 class="serif" style="margin-top:28px">Endre eller trekke tilbake samtykke</h2>
  <p>Du kan når som helst endre valget: <button type="button" class="link-btn" id="consentReset">åpne samtykkevalg på nytt</button>. Du kan også slette informasjonskapsler i nettleseren din.</p>
  <h2 class="serif" style="margin-top:28px">Kontakt</h2>
  <p>Spørsmål om personvern kan sendes til {AUTHOR} på e-postadressen du finner på sandvold.as.</p>
</main>
{footer(depth)}
</body></html>'''

def page_404():
    depth = 0
    return head('Siden finnes ikke – ' + NAME, 'Fant ikke siden du lette etter.', '404.html', 0).replace('<link rel="stylesheet" href="style.css">', '<link rel="stylesheet" href="/style.css">') + f'''
<body><main class="wrap" style="padding:96px 0;text-align:center"><h1 class="serif">Fant ikke siden</h1><p class="lead">Kanskje oppskriften har fått ny adresse. Se alle oppskriftene her:</p><p><a class="btn btn-primary" href="/">Til oppskriftene</a></p></main></body></html>'''

def write(path, content):
    f = DIST / path; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(content, encoding='utf-8')

if DIST.exists(): shutil.rmtree(DIST)
DIST.mkdir()
for f in ['style.css', 'app.js', 'favicon.svg', 'logo.png']: shutil.copy(ROOT / 'src' / f, DIST / f)
shutil.copytree(ROOT / 'src/img', DIST / 'img')
write('index.html', page_index())
for c in CATS: write(f'kategori/{c[0]}/index.html', page_category(c))
for r in recipes: write(r['slug'] + '.html', page_recipe(r))
write('personvern/index.html', page_privacy())
write('kokebok/index.html', page_kokebok())
for r in recipes: write('kokebok/' + r['slug'] + '.html', page_book(r))
if not PREVIEW:
    write('404.html', page_404())
    urls = [SITE + '/', SITE + '/kokebok/', SITE + '/personvern/'] + [f'{SITE}/kategori/{c[0]}/' for c in CATS] + [f"{SITE}/{r['slug']}.html" for r in recipes]
    dates = {f"{SITE}/{r['slug']}.html": r['published'] for r in recipes}
    dates.update({u: TODAY for u in urls if u not in dates})
    write('sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(
        f'<url><loc>{u}</loc>' + (f'<lastmod>{dates[u]}</lastmod>' if u in dates else '') + '</url>\n' for u in urls) + '</urlset>\n')
    write('robots.txt', f'User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n')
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
