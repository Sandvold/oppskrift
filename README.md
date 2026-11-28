# oppskrift.sandvold.as

Statisk oppskriftsside bygget fra `data/recipes.json` med `build.py` (kun Python-standardbibliotek, ingen avhengigheter).

## Bygge
```
python3 build.py            # produksjon -> dist/
python3 build.py --preview  # lokal forhåndsvisning -> dist-preview/ (lenker til index.html)
```

## Legge til en oppskrift
Legg et objekt i `data/recipes.json` med: `slug` (f.eks. `2026/12/min-oppskrift`), `title`, `published`, `tags`, `image`, `time`, `minutes`, `servings`, `note`, `groups` (`name` + `items`) og `steps`. Tittel på formen «Tittel (undertittel)» deles automatisk. Kategori settes ut fra tags. Kjør `build.py`.

## URL-er
Eksisterende oppskrifter beholder sine gamle Blogger-stier (`/2021/04/carnitas.html`) så Google-treff ikke går tapt. `/search/label/...` videresendes (301) til kategoriside via `.htaccess`.

## Å gjøre senere
- Deploy til cPanel (FTP via GitHub Actions eller cPanel Git), og flytte DNS fra Blogger.
- Bytte ut bilder som er hotlinket fra Blogger/andre sider med egne.
- Erstatte gammel Universal Analytics.
- `src/ads.txt` er kopiert fra bloggen.
