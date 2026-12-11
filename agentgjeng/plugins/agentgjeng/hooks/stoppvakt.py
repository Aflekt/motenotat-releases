#!/usr/bin/env python3
"""Stoppvakt: Stop-hook som hindrer Claude i å avslutte en agentgjeng-kjøring
uten bevis.

Gjør ingenting (og koster nesten ingenting) i repoer uten .agentgjeng/.
Blokkerer (exit 2) bare når en kjøring i denne økta
  - står som aktiv (planlegger, bygger, verifiserer, retter), eller
  - står som ferdig uten at hvert kriterium har bevis eller grunn og rapport.
Slipper uansett etter 3 blokkeringer på rad, så den aldri låser økta.
"""

import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.realpath(__file__)), "..", "lib"))

MAKS_BLOKKERINGER = 3


def main():
    try:
        inn = json.load(sys.stdin)
    except ValueError:
        return 0
    cwd = inn.get("cwd") or os.getcwd()

    # Billig tidlig utgang: ingen .agentgjeng i cwd eller oppover til git-roten.
    d = os.path.abspath(cwd)
    funnet = False
    while True:
        if os.path.isdir(os.path.join(d, ".agentgjeng")):
            funnet = True
            break
        if os.path.exists(os.path.join(d, ".git")) or os.path.dirname(d) == d:
            break
        d = os.path.dirname(d)
    if not funnet:
        return 0

    import agentgjeng_felles as F

    okt = inn.get("session_id") or ""
    meldinger = []
    blokkert_sti = None
    for navn, sti, data in F.kjoringer(d):
        eier = data.get("okt") or ""
        if eier and okt and eier != okt:
            continue  # en annen økt sin kjøring
        if F.timer_siden(data.get("oppdatert") or data.get("opprettet")) > F.FORELDET_TIMER:
            continue
        status = data.get("status")
        if status in F.AKTIVE:
            meldinger.append(
                f"Agentgjeng-kjøringen {navn} står som «{status}», og er ikke ferdig verifisert. "
                "Fortsett med neste steg i bygg-skillen. "
                "Venter du på agenter i bakgrunnen eller på svar fra brukeren, kjør "
                "`agentgjeng-status sett venter` og avslutt turen. "
                "Må du gi opp, kjør `agentgjeng-status sett avbrutt --grunn \"...\"` "
                "og si ærlig til brukeren hva som ikke er verifisert."
            )
            blokkert_sti = sti
        elif status == "ferdig":
            p = F.problemer_ved_ferdig(sti, data, sjekk_kode=False)
            if p:
                meldinger.append(
                    f"Agentgjeng-kjøringen {navn} står som ferdig, men mangler bevis:\n  - "
                    + "\n  - ".join(p)
                )
                blokkert_sti = sti
        if meldinger:
            break  # én kjøring om gangen holder

    if not meldinger:
        return 0

    teller_fil = os.path.join(blokkert_sti, ".stoppvakt-teller")
    teller = 0
    if inn.get("stop_hook_active"):
        try:
            teller = int(open(teller_fil).read().strip() or 0)
        except (OSError, ValueError):
            teller = 0
    teller += 1
    try:
        with open(teller_fil, "w") as f:
            f.write(str(teller))
    except OSError:
        pass

    if teller > MAKS_BLOKKERINGER:
        print(json.dumps({
            "systemMessage": "Stoppvakt slapp etter flere forsøk: agentgjeng-kjøringen er "
                             "ikke ferdig verifisert. Si det tydelig til brukeren."
        }, ensure_ascii=False))
        return 0

    print("\n\n".join(meldinger), file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
