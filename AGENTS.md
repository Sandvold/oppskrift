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
