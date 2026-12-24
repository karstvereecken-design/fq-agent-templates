"""Test van de controle: elke soort geheim moet rood zijn, gewone tekst groen. python3 controle/test_check.py
De testwaarden zijn verzonnen en worden pas hier samengesteld, zodat er geen herkenbare sleutel in de repo staat."""
import pathlib
import subprocess
import sys
import tempfile

CHECK = pathlib.Path(__file__).with_name("check.py")
GOED = "---\nname: proef\ndescription: 'Een proef met genoeg tekst erin.'\n---\n\n## Klaar als\n- Het klopt.\n"
N = "1234567890"
ROOD = {
    "dienst": "s" + "k-" + "abcd" + N + "efgh", "github": "gh" + "p_" + "Ab" + N * 3, "jwt": "ey" + "Jhbgciabcd.ey" + "Jzdwiabcd", "pem": "-----BEGIN " + "PRIVATE KEY-----", "wachtwoord": "Wacht" + "woord: zomer2026",
    "link": "postgres://" + "ik:geheim1" + "@db.example.com", "lang": "a1" * 20, "kluis": "op:" + "//kluis/item", "uuid": "0a1b2c3d-" + "1111-2222-3333-444455556666", "iban": "BE68 " + "5390 0754 7034", "onderneming": "0123." + "456.789",
    "gsm": "0470 " + "12 34 56", "internationaal": "+32 470 " + "12 34 56", "mail": "jan" + "@bedrijf.be", "document": "https://docs." + "google.com/document/d/x", "pad": "/Us" + "ers/iemand/map", "onzichtbaar": "tekst" + "\u200b" + "tekst",
}
GROEN = ["Mail naar naam@example.com.", "Elke maandag om 07:00, 24 dec 2026.", "Zet je sleutel in de instellingen van je AI-tool.", "Een bedrijf met 20 tot 200 werknemers.", "Token: <jouw token>", "Zie https://fifthquarter.be voor meer."]


def draai(tekst="", extra=None):
    with tempfile.TemporaryDirectory() as t:
        f = pathlib.Path(t) / "skills/proef/SKILL.md"; f.parent.mkdir(parents=True); f.write_text(GOED + tekst + "\n", encoding="utf-8")
        if extra: g = pathlib.Path(t) / extra; g.parent.mkdir(parents=True, exist_ok=True); g.write_text("x", encoding="utf-8")
        return subprocess.run([sys.executable, str(CHECK), t], capture_output=True, text=True)


mis = []
for naam, waarde in ROOD.items():
    r = draai("Zie " + waarde)
    if r.returncode == 0: mis.append("niet gevonden: " + naam)
    if waarde in r.stdout: mis.append("waarde staat in het log: " + naam)
mis += ["ten onrechte rood: " + z for z in GROEN if draai(z).returncode]
mis += ["bestand toegelaten: " + b for b in ("skills/proef/export.csv", "skills/proef/run.sh", ".env.local", "notities.md") if draai(extra=b).returncode == 0]
print("\n".join(mis) or f"Goed: {len(ROOD)} soorten rood, {len(GROEN)} zinnen groen.")
sys.exit(1 if mis else 0)
