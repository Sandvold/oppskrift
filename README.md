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

## Analytics og annonser
Konfig ligger i `data/site.json`: `ga_id` (Google Analytics 4, formatet `G-XXXXXXXXXX`; tom = ingen analytics) og `adsense` (publisher-ID). Skriptene lastes med Google Consent Mode v2 (alt nektet til besøkende godtar i banneren). Før annonser vises i EU/EØS krever Google en sertifisert samtykkeløsning (CMP): slå på «Personvern og meldinger» i AdSense. Slå også på Auto-annonser i AdSense for domenet.

## Publisering (GitHub Pages)
`.github/workflows/build.yml` bygger siden og publiserer `dist/` til GitHub Pages ved hver push til main. Slå på under Settings → Pages → Source: **GitHub Actions**. Domenet settes via `CNAME`. Siden `.htaccess` ikke virker på Pages, får gamle Blogger-adresser (`/search/label/...`) små videresendingssider i stedet.
