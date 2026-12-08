# Bildestil for oppskriftene (Gemini)

Bildene lages manuelt i Gemini og godkjennes av Kristoffer før de legges inn. De er KI-genererte, ikke bilder av retten.

## Mal for forespørsel (bytt ut feltene i klammer)

Lag et realistisk matfoto i 16:9 av [RETTENS NAVN]: [KORT BESKRIVELSE AV HVA SOM LIGGER PÅ TALLERKENEN, fra ingredienslisten].

Stil: fotografert litt ovenfra og fra siden, naturlig dagslys fra et vindu til høyre, myke skygger. Retten ligger på en håndlaget, lys keramikktallerken med små flekker (for bakst: i en rustikk form). Underlaget er et gammelt, værslitt tre-bord. Til venstre ligger en brettet lin-serviett i beige/gråbrun, og et par sølvbestikk av gammel type ligger ved siden av. Nær kanten kan det stå en liten skål med en av komponentene. Lyse, jordnære farger (sand, krem, grågrønn), litt grunn dybdeskarphet, ingen tekst, ingen hender, ingen logo.

## Etter at bildet er laget
1. Lagre originalen (bredformat, ca. 1376 × 768).
2. Skaler til `src/img/<navn>-1200.jpg` og `src/img/<navn>-640.jpg` (JPEG, kvalitet ca. 82).
3. Legg `slug → <navn>` i `data/images.json`, bygg og push.

## Steg-for-steg-bilder i Barnekokeboken (konsistensregler)
- **Format og plassering:** 4:3 liggende (`800 × 600`, JPEG kvalitet ~82, ca. 50–90 KB) i `src/img/barn/<navn>-<steg>.jpg`. Ingen tekst, tall, etiketter eller logoer.
- **Fast kjøkken og utstyr (skal aldri bytte utseende i en oppskrift):**
  - **Underlag og lys:** Lys, varm eikebenk, naturlig dagslys fra vindu på siden, ryddig nordisk kjøkken.
  - **Bakebolle:** Stor, matt kremhvit keramikkbolle (glatt uten mønster).
  - **Kjele:** Ren kjele i børstet rustfritt stål med rett stålskaft.
  - **Ildfast form / bakeform:** Mørk grå/antrasitt rektangulær form (20 × 30 cm) kledd med lyst bakepapir.
  - **Redskaper:** Stålvisp, lys grå/sage silikon-slikkepott med treskaft, enkel lys eikefjøl, metallsil og beige lin-grytekluter.
- **Referansebilde-kjede (obligatorisk):**
  1. Generer **Steg 1** først (oversikt med alt utstyret: bolle, form, kjele, redskaper på benken).
  2. Send alltid **Steg 1-bildet som referansebilde** (og eventuelt forrige steg for kontinuitet i bolle/form) når Steg 2..N genereres, med tydelig krav om å gjenbruke **nøyaktig samme** bolle, ildfaste form, kjele, benkeplate og lys.
- **Visuell kontroll før push:** Inspiser alle steg-bildene i serien mot hverandre før commit. Hvis bolle, form eller kjøkken skifter farge eller fasong, generer steget på nytt.
