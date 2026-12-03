# Retningslinjer for agenter (Oppskrift)

Kristoffer jobber med flere agenter i dette repoet (Claude og Antigravity) samtidig med seg selv. Svar og kommentarer på norsk.

## Parallelt arbeid
1. **Hent først:** kjør `git pull --rebase --autostash` før du begynner og igjen rett før du committer. Ikke jobb videre på en gammel kopi.
2. **Små, ofte commits** med tydelig melding om hva som er endret og hvorfor. Commit og push så snart en bit er ferdig, så andre ser endringen.
3. **Ikke overskriv andres arbeid:** aldri `git push --force`, `git reset --hard` eller `git checkout .` på filer du ikke selv har endret. Ved konflikt: les begge sidene og slå dem sammen, ikke velg en side blindt.
4. **Hold deg til oppgaven din:** ikke formater om eller omstrukturer filer du ikke trenger å røre (det lager konflikter for den andre agenten).
5. **Delte ting:** Endringer i `data/`-formatet, `build.py`, GitHub Actions og domene/DNS (CNAME) påvirker hele siden. Skriv det i commit-meldingen og si fra til Kristoffer.
6. **Utgivelser:** Publisering av siden (oppskrift.sandvold.as). Ikke start dem uten at Kristoffer sier ja.
7. **Hemmeligheter:** aldri lim inn eller commit nøkler, tokens, passord eller nøkkelfiler (.env, .p8, .jks, tjenestekontoer). Se dem ikke og skriv dem ikke ut.
8. **Verifiser før du sier ferdig:** kjør tester/bygg som finnes, og sjekk at `git status` er ren og at push gikk gjennom (`git ls-remote origin HEAD` mot `git rev-parse HEAD`).
