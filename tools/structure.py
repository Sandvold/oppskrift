#!/usr/bin/env python3
"""data/raw.json -> data/recipes.json (strukturert: tid, porsjoner, ingredienser i grupper, steg)."""
import json, re
raw = json.load(open('data/raw.json'))
GROUPS = {'ingredienser', 'marinade', 'salsa verde', 'tomatsalsa', 'saus', 'deig', 'fyll', 'krem'}
STEPHEAD = re.compile(r'^(fremgangsmåte|fremgangsmåter|oppskrift)\s*:?$', re.I)
SUBHEAD = {'fisken', 'salaten', 'kjøkkenmaskin'}
START = {'pico-de-gallo': 'Hakk opp tomaten', 'cacciatore': 'Mariner kyllingen', 'pad-kra-pao': 'Varm opp olje'}
MINUTES = {'carnitas': 360, 'rask-syltet-kal': 240, 'kanelboller': 150, 'deig-som-passer': 120, 'hjemmelaget-baguette': 80, 'pitabrd': 60,
           'cacciatore': 120, 'pizzasaus': 60, 'pizzadeig': 40}
def slug_of(p): return re.sub(r'^/|\.html$', '', p)
def minutes(slug, time):
    for k, v in MINUTES.items():
        if k in slug: return v
    m = re.search(r'(\d+)\s*min', time)
    return int(m.group(1)) if m else 30
def norm_time(t):
    t = re.sub(r'^tid:?\s*', '', t, flags=re.I).strip()
    t = re.sub(r'(\d)min', r'\1 min', t)
    note = ''
    t = re.sub(r'^helst\s+', '', t, flags=re.I)
    if ', ' in t: t, note = [x.strip() for x in t.split(', ', 1)]
    t = re.sub(r'\b1t og (\d+) min', r'1 time \1 min', t); t = re.sub(r'^1t$', '1 time', t)
    return t, (note[:1].upper() + note[1:] if note else '')
out = []
for r in raw:
    slug = slug_of(r['path']); lines = r['lines']
    time, note, serv = '', '', ''
    groups = [{'name': '', 'items': []}]; steps = []; mode = 'meta'
    for ln in lines:
        low = ln.lower().rstrip(':').strip()
        sm = re.match(r'^ingredienser\s*\(([^)]+)\)', low) or re.match(r'^ingredienser\s+(pr pers)', low)
        if STEPHEAD.match(ln): mode = 'steps'; continue
        if mode in ('meta', 'ing') and (low in GROUPS or low.startswith('ingredienser')):
            if sm: serv = sm.group(1)
            if low in GROUPS and low != 'ingredienser':
                if groups[-1]['items'] or groups[-1]['name']: groups.append({'name': ln.rstrip(':').strip(), 'items': []})
                else: groups[-1]['name'] = ln.rstrip(':').strip()
            mode = 'ing'; continue
        if mode == 'meta':
            if not time and re.match(r'^(tid\b|helst|\d+\s*(min|timer|t\b))', ln, re.I):
                time, note = norm_time(ln)
                m = re.search(r'\((\d+ pers)\)', time)
                if m: serv = m.group(1); time = time.replace(m.group(0), '').strip()
            elif re.match(r'^pers:', ln, re.I): serv = re.sub(r'^pers:\s*', '', ln, flags=re.I) + ' pers'
            elif re.search(r'pers|^\(|pitabrød|baguetter', ln): serv = re.sub(r'^[(]|[)]$', '', re.sub(r'^Til ', '', ln)).strip()
            elif ln[0].isdigit() and time:
                mode = 'ing'; groups[-1]['items'].append(ln)
            else: note = (note + ' ' + ln).strip()
            continue
        if mode == 'ing':
            if (len(ln) > 52 and not ln.startswith('(')) or any(k in slug and ln.startswith(v) for k, v in START.items()):
                mode = 'steps'
            elif ln.startswith('(') and groups[-1]['items']:
                groups[-1]['items'][-1] += ' ' + ln; continue
            else:
                groups[-1]['items'].append(ln); continue
        if mode == 'steps':
            if low in SUBHEAD: steps.append({'heading': ln.rstrip(':')}); continue
            ln = re.sub(r'^\d+\.\s*', '', ln); steps.append(ln)
    SERV = {'pizzadeig': '2 pers (langpanne)', 'rdspette': 'Mengder per person'}
    for k, v in SERV.items():
        if k in slug: serv = v
    groups = [g for g in groups if g['items']] or [{'name': '', 'items': []}]
    if not groups[0]['items']: print('INGEN INGREDIENSER', slug)
    if not groups[0]['name'] and len(groups) > 1: groups[0]['name'] = 'Ingredienser'
    if len(groups) == 1: groups[0]['name'] = ''
    for g in groups:
        if g['name'].lower() == 'ingredienser': g['name'] = ''
    out.append({'slug': slug, 'title': r['title'], 'published': r['published'], 'tags': r['tags'], 'image': r['image'],
                'time': time, 'minutes': minutes(slug, time), 'servings': serv, 'note': note, 'groups': groups, 'steps': steps})
json.dump(out, open('data/recipes.json', 'w'), ensure_ascii=False, indent=1)
for o in out:
    print(f"{o['slug'].split('/',2)[2][:30]:30} t={o['time']!r:22} s={o['servings']!r:16} n={o['note'][:30]!r:34} g={[ (g['name'],len(g['items'])) for g in o['groups']]} steps={len(o['steps'])}")
