---
name: bygg
description: Bygger en funksjon eller retter en feil med et lag av agenter (planlegger, testeren, kodegransker, forbedrer), og leverer bare med bevis på at det virker for en ekte bruker. Bruk når brukeren ber om å lage, bygge, legge til, endre eller fikse noe i kode som endrer oppførsel, særlig UI ("lag", "fiks", "legg til", "implement", "fix bug", "build feature"). Ikke for spørsmål, dokumentasjon, ren omdøping eller små tekstendringer.
argument-hint: <hva som skal lages eller fikses>
---

# Agentgjeng: bygg

Du leder et lite lag. **Du er den eneste som skriver produksjonskode.** De andre leser, tester og foreslår, i hver sin ferske kontekst, slik at ingen godkjenner sitt eget arbeid. Oppgaven er ikke ferdig når koden er skrevet. Den er ferdig når hvert akseptkriterium har bevis, eller en ærlig grunn til at det ikke har det.

Verktøyene `agentgjeng-status`, `agentgjeng-testvakt`, `agentgjeng-kommandoer` og `agentgjeng-ui-sjekk` ligger i pluginens `bin/` og er på PATH. Finnes de ikke der, ligger de i `../../bin/` fra denne skillens mappe. Stoppvakta (en Stop-hook) hindrer deg i å avslutte en aktiv kjøring uten bevis.

Oppgave: $ARGUMENTS

## 0. Forbered

1. Les CLAUDE.md og `.claude/skills/verify/SKILL.md` hvis den finnes (hvordan appen bygges, startes og testes). Mangler den, kjør `agentgjeng-kommandoer`, og nevn til slutt at `/agentgjeng:oppsett` lager den.
2. Velg sti:
   - **Lett:** liten og avgrenset endring (omtrent 1-3 filer), ingen ny skjerm eller flyt, ingen endring i datamodell, lav risiko.
   - **Full:** alt annet, og alltid når noe nytt skal fungere i et UI.
   Er du i tvil, velg full.
3. `agentgjeng-status start "<oppgaven med dine ord>" --sti full|lett`. Merk deg mappa den skriver ut.

## 1. Kontrakt

**Full:** start agenten `planlegger` (subagent_type `agentgjeng:planlegger`) med oppgaven, kjøringsmappa og det du vet om hvordan appen startes. Den skriver `kontrakt.md` og registrerer kriteriene.
- Vis brukeren kriteriene som en kort liste.
- Har planleggeren reelle åpne spørsmål, eller er oppgaven stor (mer enn omtrent en dags arbeid): kjør `agentgjeng-status sett venter`, still spørsmålene og avslutt turen. Ellers fortsetter du uten å vente.

**Lett:** skriv 1-3 kriterier selv, med `agentgjeng-status kriterium ny --tekst ... --sjekk ...`.

Et godt kriterium er observerbar oppførsel med en konkret sjekk: «Etter Lagre og omlasting står endringen der. Sjekk: e2e».

## 2. Bygg

`agentgjeng-status sett bygger`

- **Full, med UI:** start `testeren` **i forgrunnen** (`run_in_background: false`) med oppdraget «skriv e2e-testene for kriteriene nå, før koden finnes, og kjør dem så de feiler». Vent til den er ferdig før du bygger. Agenter i bakgrunnen kan ikke be om tillatelse til å kjøre kommandoer, så testeren må gå i forgrunnen. Testene er da skrevet av noen andre enn deg, mot kontrakten. Du får ikke endre dem for å få grønt. Mener du en test er feil, skriv det i rapporten og la testeren avgjøre i verifiseringen.
- Skriv enhetstester for logikk først, og se dem feile, når prosjektet har et testoppsett.
- Følg mønstrene i kodebasen. Koble alt helt fram: ekte API-kall og lagring, ikke mock eller hardkodede data. Ha med feil-, laste- og tom-tilstand. Ingen TODO-stubber.

## 3. Deterministiske sjekker

Kjør prosjektets kommandoer for test, typesjekk, lint og bygg (fra verify-skillen eller `agentgjeng-kommandoer`). Kjør deretter `agentgjeng-testvakt`. Alt må være grønt, eller hvert testvakt-funn forklart, før du går videre. Rett og kjør på nytt.

## 4. Uavhengig verifisering

`agentgjeng-status sett verifiserer`

Start disse **samtidig, i én melding**, i forgrunnen (`run_in_background: false`):

- `testeren` (subagent_type `agentgjeng:testeren`): gi den kjøringsmappa og hvordan appen startes. Den kjører appen og e2e-testene, kjører `agentgjeng-ui-sjekk`, prøver å knekke funksjonen og setter status med bevis på hvert kriterium. **Hopp over** bare når endringen verken berører UI eller oppførsel som kan kjøres. Da kjører du selv testene og setter kriteriene med kommando og utdrag som bevis.
- `kodegransker` (subagent_type `agentgjeng:kodegransker`): gi den kjøringsmappa. Den leser diffen mot base og kontrakten.

Skriv nøytrale oppdrag: hva som skal sjekkes og hvor ting ligger. **Ikke** skriv at det virker, hva du tror er riktig, eller din egen oppsummering. Da blir sjekken svakere.

Havner agentene i bakgrunnen og du må avslutte turen mens de jobber: kjør `agentgjeng-status sett venter` først, og `sett verifiserer` igjen når du fortsetter.

## 5. Rett

Har testeren eller granskeren funnet feil:

1. `agentgjeng-status runde` og `agentgjeng-status sett retter`
2. Vurder hvert funn. Rett de som er ekte. Avvis falske funn med en kort begrunnelse i rapporten. Ikke rett alt bare fordi det ble nevnt.
3. Kjør steg 3 på nytt. Kjør på nytt bare de verifiseringene som berøres av rettelsen (oftest testeren på de kriteriene som feilet).

Beviset er knyttet til koden. Endrer du produksjonskode etter at et kriterium ble satt til bestått, regnes beviset som utdatert. `sett ferdig` nekter da til sjekken er kjørt på nytt og beviset registrert igjen. Nye testfiler gjør ikke beviset ugyldig.

**Høyst 3 runder.** Er det fortsatt feil etter det, stopp. Sett kriteriene som `feilet` med grunn, og rapporter ærlig. Ikke fortsett i det uendelige, og ikke kall det ferdig.

## 6. Forbedringer (bare full sti)

Start `forbedrer` (subagent_type `agentgjeng:forbedrer`) med kjøringsmappa. Den gir høyst tre forslag. **Ikke bygg dem.** De går til brukeren som valg. Foreslår den en lærdom til CLAUDE.md, ta den med som et eget forslag.

## 7. Rapport og ferdig

1. Skriv `rapport.md` i kjøringsmappa etter malen i [referanser/rapport-mal.md](referanser/rapport-mal.md).
2. `agentgjeng-status sett ferdig`. Den nekter hvis noe kriterium mangler bevis eller grunn, eller hvis rapporten mangler. Rett det den sier.
3. Svar brukeren kort, med bevis og ikke påstander:
   - én setning om hva som er gjort
   - tabellen med kriterier: ✅ bestått / ❌ feilet / ⚠️ ikke verifisert, og bevis (kommando og resultat, eller skjermbilde)
   - det som ikke er verifisert, og hva som skal til (for eksempel «kjør `/agentgjeng:sjekk` på Macen»)
   - forslagene, nummerert, med spørsmålet «Vil du at jeg tar noen av disse?»

`.agentgjeng/` er lagt i `.git/info/exclude` og blir ikke committet. E2E-testene som testeren skrev i repoet, skal committes sammen med koden. Følg ellers brukerens vanlige git-praksis.
