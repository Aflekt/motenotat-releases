# Agentgjeng

En Claude Code-plugin som gjør at kodeoppgaver ender med **bevis på at det virker**, ikke bare kode som ser riktig ut.

Claude skriver koden selv. Et lag av agenter med fersk kontekst sjekker arbeidet: en planlegger, en tester, en kodegransker og en forbedrer. Ingen godkjenner sitt eget arbeid. En stoppvakt hindrer Claude i å si «ferdig» før hvert akseptkriterium har bevis, eller en ærlig grunn til at det mangler.

## Hvorfor

Agenter sier ofte at de er ferdige når de ikke er det, og de vurderer sitt eget arbeid for snilt. Anthropic så det samme da de bygde lange kodeagenter. Claude merket funksjoner som ferdige etter enhetstester, uten å teste dem som en bruker. Det som hjalp mest var å la agenten teste i en ekte nettleser, og å la en egen, skeptisk agent gjøre kontrollen. Kilder og tall står i research-rapporten.

## Slik virker det

```
/agentgjeng:bygg <oppgave>

 0  Forbered      leser verify-oppskriften, velger lett eller full sti
 1  Kontrakt      planlegger → målbare akseptkriterier med sjekk (K1..Kn)
 2  Bygg          du (Claude) skriver koden; testeren skriver e2e-testene først
 3  Sjekker       test, typesjekk, lint, bygg + testvakt (svekkede tester?)
 4  Verifisering  testeren (kjører appen, klikker, skjermbilder)  ┐ samtidig,
                  kodegransker (diff mot base, bare bekreftede feil)┘ fersk kontekst
 5  Rett          høyst 3 runder, så ærlig rapport
 6  Forbedringer  forbedrer → høyst 3 forslag, bygges ikke uten ja
 7  Rapport       tabell med ✅/❌/⚠️ og bevis per kriterium
```

| Del | Hva |
|---|---|
| `skills/bygg` | Hele flyten over. Starter av seg selv når du ber Claude lage eller fikse noe. |
| `skills/sjekk` | Bare verifisering av endringer som finnes (dine, en annen agents, eller UI-sjekk på Macen etter en skyøkt). |
| `skills/oppsett` | Én gang per repo: finner og prøver kommandoene, og skriver `.claude/skills/verify/SKILL.md`. |
| `skills/forbedringer` | Høyst fem rangerte, begrunnede forslag for et repo eller område. |
| `agents/planlegger` | Skriver kontrakten. |
| `agents/testeren` | Uavhengig QA: e2e-tester, nettleser eller simulator, prøver å knekke det. |
| `agents/kodegransker` | Leser diffen mot base. Kan ikke endre filer. Rapporterer bare bekreftede funn. |
| `agents/forbedrer` | Konkrete forbedringer utover oppgaven. |
| `hooks/stoppvakt.py` | Stop-hook: Claude kan ikke avslutte en aktiv kjøring uten bevis. |
| `bin/agentgjeng-status` | Kjørestatus og kriterier (`.agentgjeng/<kjøring>/status.json`). Beviset knyttes til et fingeravtrykk av koden, så en endring etter verifisering gjør beviset ugyldig. |
| `bin/agentgjeng-ui-sjekk` | Røyktest i Chromium på PC- og mobilbredde: JS-feil, feilede kall, ødelagte bilder, «undefined/NaN», hengende spinnere, skjermbilder. |
| `bin/agentgjeng-testvakt` | Finner slettede eller svekkede tester, `skip`/`only` og snarveier for testmiljøet i produksjonskode. |
| `bin/agentgjeng-kommandoer` | Finner bygg-, test- og startkommandoer (Node, Python, Xcode/Swift, Go, Rust, Make). |

## Installere

Pluginen ligger i en *marketplace* (dette repoet). Den installeres én gang per maskin, og én gang på claude.ai for skyøkter.

**På Macen (CLI, desktop, VS Code):**
```
/plugin marketplace add Aflekt/agentgjeng
/plugin install agentgjeng@agentgjeng
```
Installer i user scope, så gjelder den i alle repoer.

**I skyøkter (claude.ai/code og mobil):** plugins du installerer lokalt, blir ikke med i skyen. Gå til **claude.ai/customize/plugins**, legg til marketplacen `Aflekt/agentgjeng` (eller last opp pluginen), og start en ny økt.

**Per repo (anbefalt):** kjør `/agentgjeng:oppsett`. Den skriver `.claude/skills/verify/SKILL.md` i repoet. Det gir testeren en prøvd oppskrift på hvordan appen startes, og Claude Code kjører den automatisk før hver commit. Fordi den ligger i repoet, virker den også i skyøkter.

Krav: `python3` (finnes på Mac med Xcode-verktøyene), og `node` med Playwright for UI-sjekk (`npm i -D @playwright/test && npx playwright install chromium` i webprosjekter). `axe-core` i prosjektet gir en bedre tilgjengelighetssjekk.

## Tillatelser

Testeren må kunne starte appen og kjøre tester. Uten tillatelse til det kan gjengen bare lese koden. Da setter den kriteriene som «ikke verifisert» og ber om tilgang, i stedet for å late som. Det så vi i prøvekjøringen.

- **Lokalt:** legg verktøyene til som tillatte i `~/.claude/settings.json`, sammen med test- og startkommandoene du bruker:
  ```json
  { "permissions": { "allow": [
      "Bash(agentgjeng-status:*)", "Bash(agentgjeng-testvakt:*)",
      "Bash(agentgjeng-kommandoer:*)", "Bash(agentgjeng-ui-sjekk:*)",
      "Bash(npm test:*)", "Bash(npm run:*)", "Bash(npx playwright:*)"
  ] } }
  ```
- **I skyøkter:** allow-regler fra repoet lastes ikke der. Bruk auto-modus, som godkjenner trygge kommandoer selv.

## Bruke

```
/agentgjeng:bygg Legg til eksport av referat til PDF
/agentgjeng:sjekk                      # verifiser det som er endret
/agentgjeng:sjekk K3 og K4 på Macen    # det som ikke kunne sjekkes i skyen
/agentgjeng:forbedringer innlogging
```

Du kan også bare skrive «lag …» eller «fiks …». `bygg` starter av seg selv for endringer i oppførsel. Små endringer går en lett sti: ingen planlegger og ingen forbedrer, men alltid bevis.

## Mac-apper

macOS- og iOS-UI kan bare bygges og testes på en Mac. I en skyøkt markerer testeren slike kriterier som «ikke verifisert: krever Mac» i stedet for å gjette. Kjør `/agentgjeng:sjekk` lokalt etterpå. Da bruker testeren `xcodebuild test` med UI-testene (XCUITest), eller XcodeBuildMCP om du har den.

## Kostnad

Flere agenter betyr flere tokens. Anthropic oppgir omtrent 15 ganger så mange tokens for oppsett med flere agenter som for vanlig chat. Derfor finnes den lette stien. Derfor er det bare én agent som skriver kode, og forbedreren kjører på Sonnet. Erfaringer fra andre rammeverk viser at mange granskere ikke finner mer enn én god. Her er det derfor én granskning og én tester.

## Tilpasse

- Strengere eller løsere stoppvakt: `MAKS_BLOKKERINGER` i `hooks/stoppvakt.py`.
- Egen stil på forslag: `agents/forbedrer.md`.
- Egne regler for granskning: legg dem i repoets CLAUDE.md. Granskeren leser den.

## Begrensninger

- Stoppvakta er et rekkverk, ikke et fengsel. Claude kan sette status `venter` eller `avbrutt`, men må da si hvorfor.
- `agentgjeng-ui-sjekk` fanger feil på siden, men ikke om funksjonen gjør det rette. Det er e2e-testene og testerens utforsking til for.
- Kjøres agentene i bakgrunnen, må Claude sette status `venter` før turen avsluttes. Det står i skillen.
