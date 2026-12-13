# Retningslinjer for agenter (Oppskrift)

Kristoffer jobber med flere agenter (Claude og Antigravity/Gemini) i samme repo, samtidig med seg selv. Svar og kommentarer på norsk.

## Gren: alle jobber rett på `main`
- Ingen egne `dev`-grener (`claude-dev`, `gemini-dev` og lignende finnes ikke). Commit og push rett til `main`. Går noe i stykker, reverterer vi etterpå.
- Kortlevd gren bare for store eller risikable endringer. Merge og slett den samme dag.
- Når Kristoffer har sagt «bygg» eller «publiser»: merk versjonen med en tag (for eksempel `v1.1`).

## Parallelt arbeid
1. **Hent først:** `git pull --rebase --autostash origin main` før du begynner og igjen rett før du committer og pusher.
2. **Én agent per fil om gangen.** To agenter redigerer aldri samme fil samtidig. Er du usikker, hent og les siste commits, eller spør Kristoffer.
3. **Små, hyppige commits** med tydelig melding om hva og hvorfor. Push så snart en bit er ferdig.
4. **Ikke overskriv andres arbeid:** aldri `git push --force`, `git reset --hard` eller `git checkout .` på filer du ikke selv har endret. Ved konflikt: les begge sidene og slå dem sammen.
5. **Hold deg til oppgaven:** ikke formater om eller omstrukturer filer du ikke trenger å røre.
6. **Delte ting** (database, konfigurasjon, innloggingsoppsett, nye pakker): skriv det i commit-meldingen og si fra til Kristoffer, siden det kan kreve nytt bygg eller deploy.
7. **Utgivelser og alt som koster penger eller byggkreditter** (bygg, innsending til butikk, deploy): ikke start uten at Kristoffer sier ja.
8. **Hemmeligheter:** aldri lim inn, les opp eller commit nøkler, tokens, passord eller nøkkelfiler (`.env`, `.p8`, `.jks`, tjenestekontoer).
9. **Verifiser før du sier ferdig:** kjør tester/bygg som finnes, sjekk at `git status` er ren og at pushen gikk gjennom (`git ls-remote origin main` mot `git rev-parse HEAD`).

## Prosjektspesifikt (Oppskrift – `oppskrift.sandvold.as`)
- **Byggkommando:** `python build.py` (eller `python3 build.py` i CI) bygger statisk side til `dist/` (kun Python-standardbibliotek, Python 3.11+ kompatibelt). Bruk `python build.py --preview` for lokal forhåndsvisning i `dist-preview/`.
- **Hva som utløser bygg/deploy:** Hver push til `main` (samt nattlig cron kl. 04:00 UTC) kjører `.github/workflows/build.yml`, som henter ferske stjernevurderinger til `data/ratings.json`, bygger `dist/` og publiserer direkte til GitHub Pages (`oppskrift.sandvold.as`).
- **Delte filer som påvirker hele siden:** `build.py`, `data/`-formatet (`recipes.json`, `en.json`, `fest.json`, `site.json`, `images.json`, `seo.json`), `src/app.js`, `src/style.css`, `.github/workflows/build.yml` og `CNAME`.
- **Database / stjernevurdering:** Ligger helt isolert i Supabase-prosjektet *Min hage* (`public.oppskrift_ratings` med lukket RLS + RPC-ene `oppskrift_get_ratings` og `oppskrift_rate_recipe`). Rør aldri andre tabeller i det prosjektet.
- **Annonser og samtykke:** AdSense-slotter og GA4 konfigureres i `data/site.json`. Samtykke styres av Googles sertifiserte CMP i AdSense (ingen egen banner). `.ad-slot` må bruke `display: block` + inline `style="display:block"` på `<ins class="adsbygoogle">` (ikke `display: flex`).
- **RSS / Pinterest:** `build.py` genererer både `/feed.xml` (norsk) og `/en/feed.xml` (engelsk, filtrert med `EN_FEED_SINCE` for å unngå duplikater).

## Sjekkliste for nye festmenyer (SEO og struktur)
Når du lager eller oppdaterer en festmeny i `data/fest.json`:
1. **Søkbar tittel og beskrivelse i `FEST_SEO` (`build.py`):** Legg alltid inn både `nb` og `en` i `FEST_SEO` med riktig sesong/anledning (f.eks. *høstmeny*, *vårmeny*, *nyttårsmeny*, *tapasmeny*, *17. mai-meny*) + *«N retter med vin og preppeliste»* (N = faktisk antall retter, f.eks. 5 eller 7). Hold `<title>` under ~60 tegn og `meta description` under 155 tegn. Ikke gjett sesong — bruk sesongen menyen faktisk er laget for.
2. **Bilder på alle rettene:** Hver rett må ha `-640.jpg` og `-1200.jpg` i `src/img/` og `image` satt i `data/fest.json` (`image` er påkrevd for Googles `Recipe` Rich Results).
3. **Dato for JSON-LD:** Sett `"published": "YYYY-MM-DD"` på menyen i `data/fest.json` så alle rettene får riktig `datePublished` i `Recipe` JSON-LD.
4. **Vinmeny + Preppeliste på begge språk:** Fyll alltid ut `wine` på hver rett og `prep` (`days`, `before`, `during`) på både `nb` og `en`. `build.py` rendrer både `#vinmeny` og `#preppeliste` fullt synlig i HTML (aldri `hidden`).
5. **Intern lenking (`blog`):** Hvis en rett også finnes som egen oppskrift i `data/recipes.json`, legg slug-en inn i `blog` på retten i `data/fest.json`. Da setter `build.py` automatisk riktig `canonical` og viser `.fest-banner`-lenken fra oppskriftssiden til festmenyen.
6. **Nyttig `note` (unngå tynt innhold):** Skriv 2–4 korte, konkrete setninger per rett (råvaretips, erstatninger, forberedelse/timing) på både `nb` og `en`.
7. **Flaskeforslag utløper etter 6 måneder:** Vintype i `wine` er permanent. Konkrete flasker (`bottle` på hver rett: produsent, vin og omtrentlig pris i formatet `Navn (ca. 450 kr)`, aldri årgang) er valgfritt og krever `bottles_checked: "ÅÅÅÅ-MM-DD"` på menyen, datoen flaskene sist ble sjekket mot vinmonopolet.no. `build.py` viser dem bare i 183 dager etter denne datoen. Etter det forsvinner de fra siden, og de må sjekkes på nytt og datoen oppdateres. Prisen er hentet fra vinmonopolet.no på `bottles_checked`-datoen. Se aldri `bottle` som erstatning for `wine`.
8. **Verifiser før push:** Kjør `python build.py` (Python 3.11+ kompatibelt) og sjekk at alle rettene har bilde og gyldig `Recipe` JSON-LD.

## Barnekokebok (`/barn/`)
- Barneoppskrifter ligger i `data/barn.json` (slug → `level`, `help`, `intro`, `tools`, `steps` på `nb` og `en`) og må også finnes i `data/recipes.json`. Annonser (AdSense) på `/barn/` og barnesidene er kun tillatt med barnebehandling: `ad_slot(..., child=True)` setter `data-tag-for-age-treatment="child"` (TFAT, ingen personlig tilpasset reklame). Maks én annonse per side, under oppskriften/listen, aldri ved knapper, timere eller i steg-for-steg-visningen.
- **Kun for barn:** Sier Kristoffer at en oppskrift bare er for barn, sett `"only": true` på oppskriften i `data/barn.json`. Da vises den bare i Barnekokebok: ikke i `/feed.xml` og `/en/feed.xml` (RSS/Pinterest), forside, kategorier, søk, kokebok, relaterte oppskrifter eller vanlig sitemap-oppføring, og den vanlige oppskriftssiden bygges ikke. `/barn/<slug>.html` er da indekserbar, med egen `Recipe` JSON-LD og står i sitemap.
- Uten `only` er det en vanlig oppskrift med knappen «Barnevisning»: den er med i feed, forside og kokebok som alle andre. `/barn/<slug>.html` er likevel en egen, indekserbar side (egen tittel «<oppskrift> for barn», egen `Recipe` JSON-LD, canonical til seg selv og i sitemap), siden den har egne barnetekster og steg. Barnesidene skal være søkbare, men aldri vises på forsiden eller i feed.
- Ikke sett `"only": true` med mindre Kristoffer har sagt at oppskriften kun er for barn. Ikke lag Pinterest-pins for den (de lages automatisk i bygget, men brukes ikke i feeden).
- **Steg-bilder for barn:** Følg alltid konsistensreglene i `data/bilde-stil.md` (samme bolle, form, kjele og benkeplate gjennom hele oppskriften; bruk Steg 1 som referansebilde for Steg 2..N og sjekk bildene visuelt før push).
