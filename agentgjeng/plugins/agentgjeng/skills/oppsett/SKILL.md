---
name: oppsett
description: Gjør et repo klart for agentgjengen - finner og prøver kommandoene for å bygge, starte og teste appen, og skriver dem i en prosjekt-skill (.claude/skills/verify/SKILL.md) som testeren bruker og som Claude Code kjører før hver commit. Kjøres én gang per repo.
disable-model-invocation: true
---

# Agentgjeng: oppsett av repo

Målet er en oppskrift som er **prøvd**, slik at testeren alltid vet hvordan appen startes og sjekkes. Uten den gjetter agentene, og verifiseringen blir svak.

1. **Kartlegg.** Kjør `agentgjeng-kommandoer`, og les README, CLAUDE.md og CI-oppsettet (`.github/workflows/*`). CI viser ofte de riktige kommandoene.
2. **Prøv hver kommando** for test, typesjekk, lint og bygg. Noter hvor lang tid hver tar, og om den virker her.
3. **Start appen** i bakgrunnen og bekreft at den svarer: `curl -s -o /dev/null -w '%{http_code}' <url>`. Kjør `agentgjeng-ui-sjekk <url> --ut /tmp/agentgjeng-oppsett` én gang, og se på skjermbildet. Stopp appen etterpå.
   - Trenger appen innlogging: finn ut hvordan man får en testbruker (seed-skript, testkonto, auth av i dev). Skriv aldri ekte passord eller nøkler i filen. Henvis til miljøvariabler.
   - Trenger den tjenester (database, API): skriv hvordan de startes (`docker compose up -d`, seed).
   - Mac- eller iOS-app: finn skjema og destinasjon (`xcodebuild -list`), og om det finnes et UI-testmål. Kan du ikke kjøre `xcodebuild` her, skriv kommandoene som «ikke prøvd, krever Mac».
4. **E2E.** Er det en webapp uten Playwright: foreslå å sette det opp (`npm init playwright@latest`, eller `npx playwright init-agents --loop=claude` for Playwrights egne testagenter). Spør før du installerer noe.
5. **Skriv `.claude/skills/verify/SKILL.md`** med denne formen:

```markdown
---
name: verify
description: Bygger, starter og sjekker <appnavn> for å bekrefte at en endring virker. Brukes før commit og av agentgjengens testeren.
---

# Verifisere <appnavn>

## Start
- Avhengigheter: `<kommando>`
- Tjenester: `<kommando>` (hvis noen)
- Appen: `<kommando>` → <url>. Klar når <url> svarer 200 (tar ca. <n> s)
- Innlogging i dev: <hvordan, uten hemmeligheter>

## Sjekker (alle skal være grønne)
- Test: `<kommando>` (<n> s)
- Typesjekk: `<kommando>`
- Lint: `<kommando>`
- Bygg: `<kommando>`
- E2E: `<kommando>`

## Viktige sider/flyter å røyktest
- <url-sti> – <hva som skal virke>

## Plattform
- <f.eks.: macOS-appen bygges og UI-testes bare på Mac: `xcodebuild test -scheme X -destination 'platform=macOS'`>

## Kjente fallgruver
- <ting som ikke er åpenbare>
```

Fordi den ligger som prosjekt-skill med navnet `verify`, kjører Claude Code den før hver commit. Det gjelder ikke endringer som bare er dokumentasjon eller tester. Det virker også i skyøkter, fordi filen ligger i repoet.

6. **Foreslå en linje i CLAUDE.md** (vis den og spør først):
   `Ferdig betyr verifisert: bruk /agentgjeng:bygg for endringer i oppførsel, og si aldri at noe virker uten bevis (kommando og utdata, eller skjermbilde).`
7. **Vis diffen** og spør om du skal committe.
