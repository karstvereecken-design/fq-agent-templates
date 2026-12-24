# Meebouwen

## Zo doe je een voorstel
1. Maak een fork en een branch.
2. Kopieer het juiste bestand uit `_template/`.
   - Agent: `agents/<categorie>/<naam>/agent.md` en `install.md`.
   - Skill: `skills/<naam>/SKILL.md`.
3. Draai de controle: `python3 controle/check.py`.
4. Open een pull request. Een mens van Fifth Quarter leest het na en merget.

## Wat hier nooit in komt

| Niet | Wel |
|---|---|
| Een sleutel, token of wachtwoord, ook geen oude of verlopen | "Zet je sleutel in de instellingen van je AI-tool" |
| De naam van een klant, lead of collega | "Een maakbedrijf met 40 werknemers" |
| Een e-mailadres, telefoonnummer of rekeningnummer | `naam@example.com` |
| Een link naar een document, bord, database of privérepo | De naam van het soort document |
| Prijzen, marges of cijfers van een bedrijf | Een verzonnen voorbeeld, met "verzonnen" erbij |
| Tekst van iemand anders | Je eigen woorden |

Mappen met sjablonen bevatten alleen markdown. Geen scripts, exports of schermafbeeldingen.

## Wat de controle doet
- Ze zoekt sleutels, wachtwoorden, adressen, nummers, interne links en lokale paden.
- Ze kijkt na of elk bestand de vaste vorm heeft en of elke genoemde skill bestaat.
- Ze herkent geen klantnaam en geen bedrijfsgeheim in gewone taal. Dat kijk jij na, en daarna de mens die merget.

Zet de controle aan vóór elke commit: `git config core.hooksPath .githooks`

## Toch een geheim gedeeld?
Trek de sleutel eerst in, wissen volstaat niet. Volg daarna [SECURITY.md](SECURITY.md).

## Goede sjablonen
- Eén agent, één resultaat. Eén skill, één soort werk.
- "Klaar als" is iets wat je kan nakijken.
- Versturen, betalen, publiceren en wissen ligt altijd bij een mens.
- Gewone taal, korte zinnen.
