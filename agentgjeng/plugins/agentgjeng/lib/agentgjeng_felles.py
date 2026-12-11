"""Felles logikk for agentgjeng: finne kjøringer, lese og validere status.json.

Brukes av bin/agentgjeng-status og hooks/stoppvakt.py. Bare standardbiblioteket.
"""

import hashlib
import json
import os
import re
import subprocess
from datetime import datetime, timezone

MAPPE = ".agentgjeng"

# Statuser en kjøring kan ha.
AKTIVE = ("planlegger", "bygger", "verifiserer", "retter")
PAUSE = ("venter",)
SLUTT = ("ferdig", "avbrutt")
ALLE_STATUSER = AKTIVE + PAUSE + SLUTT

# Statuser et akseptkriterium kan ha.
KRITERIE_STATUSER = ("ukjent", "bestått", "feilet", "ikke_verifisert")

# Testfiler: brukes av testvakta, og holdes utenfor kodefingeravtrykket slik at
# testeren kan skrive nye tester uten at tidligere bevis blir ugyldige.
TESTFIL = re.compile(
    r"(^|/)(tests?|__tests__|spec|specs|e2e|playwright|cypress|UITests|[A-Za-z0-9_]+Tests)/"
    r"|\.(test|spec|e2e)\.[cm]?[jt]sx?$"
    r"|(^|/)test_[^/]+\.py$|_test\.py$|_test\.go$|Tests?\.swift$|_spec\.rb$|Test\.(java|kt)$"
)

# Etter så mange timer uten oppdatering regnes en kjøring som forlatt,
# og stoppvakta lar den være.
FORELDET_TIMER = 12


def naa():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def git_rot(start):
    try:
        ut = subprocess.run(
            ["git", "rev-parse", "--show-toplevel"],
            cwd=start, capture_output=True, text=True, timeout=10,
        )
        if ut.returncode == 0 and ut.stdout.strip():
            return ut.stdout.strip()
    except (OSError, subprocess.SubprocessError):
        pass
    return None


def finn_rot(start=None):
    """Mappa som har (eller skal ha) .agentgjeng: git-roten, ellers start."""
    start = os.path.abspath(start or os.getcwd())
    return git_rot(start) or start


def kjoringer(rot):
    """Alle kjøringer i rot, nyeste først, som (navn, sti, status-dict)."""
    base = os.path.join(rot, MAPPE)
    if not os.path.isdir(base):
        return []
    ut = []
    for navn in os.listdir(base):
        fil = os.path.join(base, navn, "status.json")
        if not os.path.isfile(fil):
            continue
        try:
            with open(fil, encoding="utf-8") as f:
                data = json.load(f)
        except (OSError, ValueError):
            data = {"status": "ødelagt", "kriterier": []}
        ut.append((navn, os.path.join(base, navn), data))
    ut.sort(key=lambda t: t[2].get("opprettet", "") or t[0], reverse=True)
    return ut


def hent_kjoring(rot, navn=None, okt=None):
    """Den angitte kjøringen, ellers den nyeste i denne økta, ellers den nyeste."""
    alle = kjoringer(rot)
    if navn:
        for k in alle:
            if k[0] == navn:
                return k
        return None
    if okt:
        for k in alle:
            if k[2].get("okt") == okt:
                return k
    return alle[0] if alle else None


def lagre(sti, data):
    data["oppdatert"] = naa()
    fil = os.path.join(sti, "status.json")
    tmp = fil + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")
    os.replace(tmp, fil)


def timer_siden(iso):
    try:
        t = datetime.fromisoformat(iso)
    except (TypeError, ValueError):
        return 10 ** 6
    if t.tzinfo is None:
        t = t.replace(tzinfo=timezone.utc)
    return (datetime.now(timezone.utc) - t).total_seconds() / 3600


def kode_hash(rot, base):
    """Fingeravtrykk av produksjonskoden slik den er nå, i forhold til base.

    Endrer seg når en fil som ikke er en testfil endres, legges til eller slettes.
    Brukes til å oppdage at koden er endret etter at et kriterium ble verifisert.
    """
    if not base or not git_rot(rot):
        return None
    try:
        endret = subprocess.run(["git", "diff", "--name-only", base], cwd=rot,
                                capture_output=True, text=True, timeout=30).stdout.split("\n")
        nye = subprocess.run(["git", "ls-files", "--others", "--exclude-standard"], cwd=rot,
                             capture_output=True, text=True, timeout=30).stdout.split("\n")
    except (OSError, subprocess.SubprocessError):
        return None
    h = hashlib.sha256()
    for f in sorted(set(x for x in endret + nye if x)):
        if f.startswith(MAPPE + "/") or TESTFIL.search(f):
            continue
        h.update(f.encode() + b"\0")
        try:
            with open(os.path.join(rot, f), "rb") as fh:
                h.update(hashlib.sha256(fh.read()).digest())
        except OSError:
            h.update(b"<slettet>")
    return h.hexdigest()[:16]


def problemer_ved_ferdig(sti, data, sjekk_kode=True):
    """Det som mangler før en kjøring kan kalles ferdig. Tom liste = i orden.

    sjekk_kode: sjekk også at koden ikke er endret etter at kriteriene ble
    verifisert. Stoppvakta slår dette av for kjøringer som allerede er ferdige,
    så videre arbeid i samme økt ikke blokkeres.
    """
    p = []
    naa_hash = None
    if sjekk_kode:
        naa_hash = kode_hash(os.path.dirname(os.path.dirname(os.path.abspath(sti))), data.get("base"))
    krit = data.get("kriterier") or []
    if not krit:
        p.append("Ingen akseptkriterier er registrert. Legg dem inn med "
                 "`agentgjeng-status kriterium ny --tekst ... --sjekk ...`.")
    for k in krit:
        kid = k.get("id", "?")
        st = k.get("status", "ukjent")
        if st == "ukjent":
            p.append(f"{kid} er ikke sjekket ({k.get('tekst', '')[:60]}).")
        elif st == "bestått" and not (k.get("bevis") or "").strip():
            p.append(f"{kid} står som bestått uten bevis. Legg inn kommando og "
                     "utdrag, eller sti til skjermbilde, med --bevis.")
        elif st == "bestått" and naa_hash and k.get("kode") and k["kode"] != naa_hash:
            p.append(f"{kid} ble verifisert før siste kodeendring. Koden er endret etter "
                     "at beviset ble tatt, så sjekken må kjøres på nytt og beviset registreres igjen.")
        elif st in ("feilet", "ikke_verifisert") and not (k.get("grunn") or "").strip():
            p.append(f"{kid} står som {st} uten grunn. Legg inn --grunn.")
    rapport = os.path.join(sti, "rapport.md")
    if not os.path.isfile(rapport) or os.path.getsize(rapport) < 40:
        p.append(f"Rapporten mangler: skriv {os.path.relpath(rapport)} "
                 "(mal i bygg-skillens referanser/rapport-mal.md).")
    return p


def sikre_ignorert(rot):
    """Legg .agentgjeng/ i .git/info/exclude, så den aldri blir committet."""
    git_dir = os.path.join(rot, ".git")
    if not os.path.isdir(git_dir):
        return
    info = os.path.join(git_dir, "info")
    os.makedirs(info, exist_ok=True)
    fil = os.path.join(info, "exclude")
    linje = f"/{MAPPE}/"
    try:
        eksisterende = open(fil, encoding="utf-8").read() if os.path.exists(fil) else ""
    except OSError:
        return
    if linje not in eksisterende.split("\n"):
        with open(fil, "a", encoding="utf-8") as f:
            if eksisterende and not eksisterende.endswith("\n"):
                f.write("\n")
            f.write(f"# agentgjeng: kjørestatus og bevis\n{linje}\n")
