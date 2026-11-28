#!/usr/bin/env python3
"""Leser Blogger-eksport (feed.atom) og lager data/recipes.json (kun publiserte poster, ingen kommentarer/spam)."""
import sys, re, json, html
import xml.etree.ElementTree as ET
NS = {'a': 'http://www.w3.org/2005/Atom', 'b': 'http://schemas.google.com/blogger/2018'}
FIX = [(r'\borgano\b', 'oregano'), (r'\bOrgano\b', 'Oregano'), (r'\b[Ll]aubærblad\b', lambda m: 'L' + 'aurbærblad'[0:0] + 'aurbærblad' if m.group(0)[0] == 'L' else 'laurbærblad'),
       (r'\btørrgjør\b', 'tørrgjær'), (r'\bsalg og pepper\b', 'salt og pepper'), (r'\bcripsy\b', 'crispy'), (r'\bkaldheves\b', 'kaldheves')]
def fix(t):
    for pat, rep in FIX: t = re.sub(pat, rep, t)
    return t
def to_lines(c):
    c = re.sub(r'<br\s*/?>', '\n', c); c = re.sub(r'</(p|div|li|tr)>', '\n', c); c = re.sub(r'<[^>]+>', '', c)
    c = html.unescape(c).replace('\xa0', ' ')
    return [l.strip() for l in c.split('\n') if l.strip() and not l.strip().lower().startswith('foto:')]
def main(src, out):
    root = ET.parse(src).getroot(); res = []
    for e in root.findall('a:entry', NS):
        if e.find('b:type', NS).text != 'POST' or e.find('b:status', NS).text != 'LIVE': continue
        c = e.find('a:content', NS).text or ''
        img = re.search(r'<img[^>]+src="([^"]+)"', c)
        res.append({'title': e.find('a:title', NS).text, 'path': e.find('b:filename', NS).text,
                    'published': e.find('a:published', NS).text[:10], 'tags': [x.get('term') for x in e.findall('a:category', NS)],
                    'image': img.group(1) if img else None, 'lines': [fix(l) for l in to_lines(c)]})
    res.sort(key=lambda r: (r['published'], r['title']))
    json.dump(res, open(out, 'w'), ensure_ascii=False, indent=1); print(len(res), 'oppskrifter ->', out)
if __name__ == '__main__': main(sys.argv[1], sys.argv[2])
