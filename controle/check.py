"""Controle van deze openbare repo: geen geheimen, geen persoonsgegevens, vaste vorm.

python3 controle/check.py [map]     Alleen de standaardbibliotheek. Stopt met 1 als er iets mis is.
De melding noemt het bestand, de regel en de soort, nooit de gevonden waarde: het log van GitHub is openbaar.
"""
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parents[1]).resolve()
# Buiten deze lijst mag er niets bij. In agents/, skills/ en _template/ staat alleen markdown.
VAST = {"README.md", "CONTRIBUTING.md", "SECURITY.md", "LICENSE", ".gitignore", ".githooks/pre-commit", "controle/check.py", "controle/test_check.py",
        ".github/CODEOWNERS", ".github/pull_request_template.md", ".github/workflows/controle.yml"}
SJABLOON = re.compile(r"(agents/[a-z0-9-]+/[a-z0-9-]+/(agent|install)\.md|skills/[a-z0-9-]+/SKILL\.md|_template/[A-Za-z]+\.md)")

GEHEIM = [
    ("sleutel van een dienst", r"\b(sk|pk|rk|xox[abeprs]|gh[opusr]|github_pat|glpat|npm|shpat|hf|apify_api|sbp|whsec|SG|AIza|ya29|gtk|ejk|figd|ntn|secret)[-_.][A-Za-z0-9_\-]{12,}|\bAIza[\w-]{30,}|\b(AKIA|ASIA)[A-Z0-9]{16}\b"),
    ("JWT", r"\beyJ[\w-]{8,}\.[\w-]{8,}"),
    ("private sleutel", r"-----BEGIN [A-Z ]*PRIVATE KEY"),
    ("wachtwoord of sleutel met waarde", r"(?i)\b(wachtwoord|password|passwd|secret|token|api[_ -]?key|apikey|sleutel|client_secret)\b[\"'`*]*\s*[:=]\s*[\"'`]?(?!<)[^\s\"'`<]*\d[^\s\"'`<]*"),
    ("wachtwoord in een link", r"\b[a-z][a-z0-9+.-]*://[^\s/:@]+:[^\s/@]+@"),
    ("lange code", r"\b(?=[A-Za-z0-9_-]*\d)(?=[A-Za-z0-9_-]*[A-Za-z])[A-Za-z0-9_]{32,}\b"),
    ("verwijzing naar een kluis", r"\bop://"),
    ("id van een record", r"\b[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}\b"),
    ("rekeningnummer", r"\b[A-Z]{2}\d{2}(?: ?\d{4}){3}\b"),
    ("ondernemingsnummer", r"\b(BE ?)?[01]\d{3}\.\d{3}\.\d{3}\b"),
    ("telefoonnummer", r"(?<![\w.])(\+|00)\d{2}[ ./()-]?\d(?:[ ./()-]?\d){6,}|(?<![\w.])0\d{1,3}[ ./-]\d{2,3}(?:[ ./-]?\d{2}){2,3}\b"),
    ("intern document of omgeving", r"(?i)\b(docs|drive|sheets)\.google\.com|\bnotion\.(so|site)\b|\.supabase\.co\b|\.slack\.com\b|hooks\.[a-z]+\.com|\.vercel\.app\b|claude\.ai/(artifact|chat|share)"),
    ("lokaal pad of adres", r"/Users/\w|/home/\w|[A-Z]:\\Users|\b(10|127|192\.168|172\.(1[6-9]|2\d|3[01]))(\.\d{1,3}){2,3}\b|\blocalhost:\d"),
]
MAIL = re.compile(r"[\w.+-]+@([\w-]+(?:\.[\w-]+)+)")
MAIL_OK = {"example.com", "example.org", "voorbeeld.be"}


def bestanden():
    try:
        uit = subprocess.run(["git", "-C", str(ROOT), "ls-files", "-co", "--exclude-standard", "-z"], capture_output=True, check=True).stdout.decode()
        return sorted(p for p in uit.split("\0") if p and ((ROOT / p).exists() or (ROOT / p).is_symlink()))
    except (OSError, subprocess.CalledProcessError):
        return sorted(p.relative_to(ROOT).as_posix() for p in ROOT.rglob("*") if p.is_file() and ".git" not in p.relative_to(ROOT).parts)


def kop(tekst):
    m = re.match(r"---\n(.*?)\n---\n", tekst, re.S)
    return m.group(1) if m else ""


def controleer():
    fout, namen = [], bestanden()
    for naam in namen:
        p = ROOT / naam
        if p.is_symlink():
            fout.append((naam, 0, "snelkoppeling is niet toegelaten")); continue
        if naam not in VAST and not SJABLOON.fullmatch(naam):
            fout.append((naam, 0, "dit bestand hoort hier niet: alleen agent.md, install.md en SKILL.md op hun vaste plek")); continue
        if p.stat().st_size > 60_000:
            fout.append((naam, 0, "groter dan 60 kB")); continue
        try:
            tekst = p.read_bytes().decode("utf-8")
        except UnicodeDecodeError:
            fout.append((naam, 0, "geen leesbare tekst")); continue
        if naam.startswith("controle/"):
            continue  # de patronen en testwaarden zelf; gitleaks leest deze map wel
        for nr, regel in enumerate(tekst.splitlines(), 1):
            if naam == ".github/workflows/controle.yml":
                regel = re.sub(r"\b[0-9a-f]{40}\b|\b[0-9a-f]{64}\b", "", regel)  # vastgezette versies
            for soort, patroon in GEHEIM:
                if re.search(patroon, regel):
                    fout.append((naam, nr, soort))
            if any(d.lower() not in MAIL_OK for d in MAIL.findall(regel)):
                fout.append((naam, nr, "e-mailadres"))
            if re.search(r"[\u200b-\u200f\u202a-\u202e\u2060-\u2069]", regel):
                fout.append((naam, nr, "onzichtbaar teken"))
        if naam.startswith("_template/"):
            continue
        k = kop(tekst)
        if naam.endswith("/agent.md"):
            for veld in ("naam", "rol", "resultaat", "onderdeel", "versie", "skills", "max_betaald"):
                if not re.search(rf"^{veld}:", k, re.M): fout.append((naam, 0, f"veld {veld} ontbreekt"))
            if not re.search(r"^max_betaald: 0$", k, re.M): fout.append((naam, 0, "max_betaald moet 0 zijn"))
            for deel in ("## Klaar als", "## Vraagt een mens", "## Nooit", "## Wanneer je stopt"):
                if deel not in tekst: fout.append((naam, 0, f"deel {deel[3:]} ontbreekt"))
            m = re.search(r"^skills:\n((?:  - .*\n?)+)", k, re.M)
            for s in re.findall(r"  - (.+)", m.group(1)) if m else []:
                if f"skills/{s.strip()}/SKILL.md" not in namen: fout.append((naam, 0, "een skill in de lijst bestaat niet"))
            if naam.replace("agent.md", "install.md") not in namen: fout.append((naam, 0, "install.md ontbreekt"))
        if naam.endswith("/SKILL.md"):
            if not re.search(rf"^name: {re.escape(naam.split('/')[1])}$", k, re.M): fout.append((naam, 0, "name is niet gelijk aan de map"))
            if not re.search(r"^description: .{20,}", k, re.M): fout.append((naam, 0, "description ontbreekt of is te kort"))
            if "## Klaar als" not in tekst: fout.append((naam, 0, "deel Klaar als ontbreekt"))
        if naam.endswith(".md"):
            for doel in re.findall(r"\]\((?!https?:|#)([^)#]+)\)", tekst):
                if not (p.parent / doel).exists(): fout.append((naam, 0, "een link werkt niet"))
    return namen, fout


if __name__ == "__main__":
    namen, fout = controleer()
    for naam, nr, soort in fout:
        print(f"FOUT  {naam}{':' + str(nr) if nr else ''}  {soort}")
    print(f"{len(namen)} bestanden nagekeken, {len(fout)} fouten.")
    sys.exit(1 if fout else 0)
