# Bildestil for oppskriftene (Gemini)

Bildene lages manuelt i Gemini og godkjennes av Kristoffer før de legges inn. De er KI-genererte, ikke bilder av retten.

## Mal for forespørsel (bytt ut feltene i klammer)

Lag et realistisk matfoto i 16:9 av [RETTENS NAVN]: [KORT BESKRIVELSE AV HVA SOM LIGGER PÅ TALLERKENEN, fra ingredienslisten].

Stil: fotografert litt ovenfra og fra siden, naturlig dagslys fra et vindu til høyre, myke skygger. Retten ligger på en håndlaget, lys keramikktallerken med små flekker (for bakst: i en rustikk form). Underlaget er et gammelt, værslitt tre-bord. Til venstre ligger en brettet lin-serviett i beige/gråbrun, og et par sølvbestikk av gammel type ligger ved siden av. Nær kanten kan det stå en liten skål med en av komponentene. Lyse, jordnære farger (sand, krem, grågrønn), litt grunn dybdeskarphet, ingen tekst, ingen hender, ingen logo.

## Etter at bildet er laget
1. Lagre originalen (bredformat, ca. 1376 × 768).
2. Skaler til `src/img/<navn>-1200.jpg` og `src/img/<navn>-640.jpg` (JPEG, kvalitet ca. 82).
3. Legg `slug → <navn>` i `data/images.json`, bygg og push.
