# Mal for rapport.md

Skriv kort. Rapporten er for en travel utvikler som vil vite om de kan stole på resultatet uten å teste selv.

```markdown
# Rapport: <oppgave>

**Resultat:** Ferdig og verifisert | Ferdig, men delvis verifisert | Ikke ferdig
**Sti:** full | lett – **Retterunder:** <n>

## Hva er gjort
<2-4 setninger. Hvilke filer og hvilken oppførsel som er endret.>

## Akseptkriterier
| | Kriterium | Bevis |
|---|---|---|
| ✅ | K1 <tekst> | `<kommando>` → <utdrag>; bevis/<fil>.png viser <hva> |
| ⚠️ | K2 <tekst> | Ikke verifisert: <grunn>. Slik sjekkes det: <kommando/steg> |
| ❌ | K3 <tekst> | Feiler: <hva som skjer> |

## Sjekker
- Tester: `<kommando>` → <x passed, y failed>
- Typesjekk/lint/bygg: `<kommando>` → <resultat>
- UI-røyktest: `agentgjeng-ui-sjekk ...` → <feil/advarsler>
- Testvakt: <0 røde / funn og forklaring på hvert>

## Funn fra granskning og testing
- <funn> → rettet i <fil> | avvist fordi <grunn>

## Ikke verifisert
- <hva, hvorfor, og hva som skal til>

## Forslag (ikke gjort)
1. <tittel> – <hvorfor> – effekt <h/m/l>, innsats <l/m/s>
```

Regler:
- Hvert ✅ må ha bevis som en annen kan sjekke: en kommando med utdrag, eller en skjermbildesti og hva den viser.
- «Tester passerer» uten kommando og tall er ikke bevis.
- Er noe ikke sjekket, står det under «Ikke verifisert». Det skal aldri gjemmes i teksten.
