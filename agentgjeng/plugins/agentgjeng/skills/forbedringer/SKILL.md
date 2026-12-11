---
name: forbedringer
description: Foreslår de viktigste forbedringene i et repo eller et område av det - brukeropplevelse, robusthet, ytelse, sikkerhet, vedlikehold - rangert og begrunnet med konkrete funn i koden, høyst fem. Bygger ingenting uten ja. Bruk når brukeren spør "hva bør vi forbedre", "hva mangler", "gi meg forslag", "hva er neste steg" for en app eller kodebase.
argument-hint: "[område, f.eks. innlogging eller src/editor]"
---

# Agentgjeng: forbedringer

Område: $ARGUMENTS (tomt betyr hele repoet, med vekt på det som er endret mest den siste måneden: `git log --since=1.month --name-only`).

1. **Få oversikt selv** (kort): README, CLAUDE.md, mappestruktur, nylige commits, åpne TODO/FIXME (`grep -rn "TODO\|FIXME"`). Har repoet en verify-skill og appen kan startes, kjør `agentgjeng-ui-sjekk` på hovedsidene. Det gir konkrete funn om det brukeren faktisk ser.
2. **Start to `forbedrer` samtidig, i én melding** (subagent_type `agentgjeng:forbedrer`), med hver sin linse:
   - **Produkt og brukeropplevelse:** hva en bruker støter på, hva som mangler i flytene, hva som er tregt eller uklart.
   - **Teknisk:** robusthet, sikkerhet, ytelse, og tester som mangler på risikable steder.
   Gi begge området og det du fant i steg 1. En kjøringsmappe trengs ikke her.
3. **Slå sammen.** Fjern duplikater og generelle råd. Ranger etter effekt delt på innsats. Behold **høyst fem**.
4. **Svar** med en nummerert liste: tittel, hvorfor (med fil:linje eller skjermbilde), effekt og innsats. Avslutt med «Vil du at jeg tar noen av disse? Da kjører jeg dem gjennom /agentgjeng:bygg.» Har brukeren et oppgaveverktøy koblet til, tilby å legge dem inn der i stedet. Gjør det bare hvis brukeren sier ja.
