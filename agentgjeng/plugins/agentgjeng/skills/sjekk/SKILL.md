---
name: sjekk
description: Verifiserer endringer som allerede er gjort (av brukeren, en annen agent eller en tidligere økt) med testeren og kodegransker, og gir en rapport med bevis. Retter ingenting uten å spørre. Bruk når brukeren vil vite om noe faktisk virker - "sjekk dette", "virker det?", "test endringene", "verify", "QA" - eller for å kjøre UI-sjekken på Macen etter en skyøkt.
argument-hint: "[hva som skal virke, eller tom for å utlede det fra endringene]"
---

# Agentgjeng: sjekk

Samme verifisering som i `/agentgjeng:bygg`, men på endringer som allerede finnes. Du bygger ikke, du finner ut om det virker.

Hva som skal sjekkes: $ARGUMENTS

1. **Finn endringene.** Det er ikke-committede endringer, eller grenen mot hovedgrenen (`git merge-base HEAD origin/main`, eventuelt `master`). Finnes det en nylig kjøring i `.agentgjeng/` med `ikke_verifisert`-kriterier (for eksempel «krever Mac»), og brukeren ikke sier noe annet: sjekk de kriteriene.
2. **Start kjøringen:** `agentgjeng-status start "Sjekk: <kort>" --sti sjekk`. Er base noe annet enn HEAD, skriv riktig base inn i `status.json` (feltet `base`).
3. **Kriterier.** Fra brukerens beskrivelse, PR-teksten, commit-meldingene eller en tidligere `kontrakt.md`. Registrer dem med `agentgjeng-status kriterium ny`. Er det uklart hva endringen skal gjøre, spør. Gjett ikke.
4. **Deterministiske sjekker.** Prosjektets test, typesjekk, lint og bygg, og så `agentgjeng-testvakt`. Ta med resultatet.
5. **Verifiser.** `agentgjeng-status sett verifiserer`. Start `testeren` og `kodegransker` samtidig i én melding, med kjøringsmappa og nøytrale oppdrag (se bygg-skillen, steg 4).
6. **Rapport.** Skriv `rapport.md` etter malen i bygg-skillens `referanser/rapport-mal.md` og kjør `agentgjeng-status sett ferdig`. Svar brukeren med tabellen over kriterier og bevis, og funnene, alvorligste først.
7. **Spør** om du skal rette funnene. Sier brukeren ja, rett dem som i bygg-skillen, steg 5.

## På Macen

Når Mac- eller iOS-UI ikke kunne sjekkes i skyen, er denne skillen veien videre: kjør den lokalt i repoet. Testeren bruker da `xcodebuild test` med UI-testene, eller XcodeBuildMCP om det er installert, og tar skjermbilder fra appen.
