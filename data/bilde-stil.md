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
- **Format og plassering:** 4:3 liggende (`800 × 600`, JPEG kvalitet ~82, ca. 50–90 KB) i `src/img/barn/<navn>-<steg>.jpg`. Ingen tekst, tall, etiketter, hender med feil anatomi eller logoer.
- **Fast miljø og stil (samme som resten av bloggen – aldri moderne hvit benk eller fliser):**
  - **Overflaten:** Gammelt, værbitt og rustikt trebord (grove treplanker med tydelig trestruktur, kvister og mørk patina).
  - **Bakgrunnen:** Varm, dempet og helt ute av fokus (*shallow depth of field*) – ingen skarpe moderne kjøkkendetaljer, fliser eller hvite benkeplater.
  - **Lyset:** Mykt, diffust naturlig dagslys fra et vindu på siden, myke skygger, aldri hardt taklys eller studiolys.
  - **Fast utstyr og servise:** Samme store, rustikke spettete kremhvite keramikkbolle, små spettete skåler, sammenbrettet beige/naturfarget lin-klede, rustikk trefjøl, mørk grå/antrasitt rustikk bakeform (20 × 30 cm) / mørkt stekebrett med beige bakepapir, stålvisp, tresleiv/slikkepott og enkle lin-grytekluter.
- **Fast stilblokk for prompter:**
  > `Editorial food photography of [BESKRIV STEGET], using rustic speckled cream ceramic stoneware, set on a weathered, aged wooden table with visible wood grain, knots, and dark patina. Soft natural diffused daylight coming from a side window, creating gentle highlights and soft natural shadows. Shallow depth of field with sharp focus on the food and tools in the foreground and a soft, warm, out-of-focus background with no modern kitchen appliances, white countertops, tiles, or studio lighting. Minimalist tactile styling with a folded natural linen cloth.`
- **Referansebilde-kjede (obligatorisk):**
  1. Generer **Steg 1** først (oversikt med bollen, formen og redskapene på det værbitte trebordet).
  2. Send alltid **Steg 1-bildet som referansebilde** når Steg 2..N genereres, med eksplisitt krav om å gjenbruke **nøyaktig samme** spettete keramikkbolle, bakeform/stekebrett, trebord, lin-klede og lys.
- **Visuell kontroll før push:** Sjekk alle steg-bildene i serien mot hverandre før commit. Hvis bolle, form eller bordflate skifter utseende, generer steget på nytt.
