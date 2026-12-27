# Snel en zuinig werken

De werkwijze: rekenen, agents en tokens. Pas een regel hier aan en herhaal hem niet elders. Zet er alleen een regel bij als een meting of een fout daar aanleiding toe geeft.

## Rekenen

- Start zware builds, renders en slices via `.venv\Scripts\python.exe -B gedeeld\reken.py script.py argumenten`. Die regelt de wachtrij, prioriteit, kernen en geheugengrens. De grenzen staan bovenin dat bestand.
- Bouw alleen wat is gewijzigd en verzamel eerst alle correcties voor dat onderdeel.
- Bekijk vormen in een schets (`vorm.py --schets`). Maak een beeld van een STL die er al is.
- Bouw pas STEP, 3MF en slice als de vorm definitief is. Test de keten eerst met het kleinste onderdeel.

## Modelleren

- Bewaar dure bouwstenen met `@stored` uit `figurensets/bouwstenen.py`. Een wijziging in de code of maten maakt vanzelf een nieuwe versie.
- Volg de [ontwerpregels](ONTWERPREGELS.md) voordat je bouwt. Dat scheelt de meeste extra builds.
- Neem de STL-nauwkeurigheid uit `gedeeld/instellingen.py`.
- Krijgt gedeelde code een nieuwe optie? Houd het oude gedrag als standaard, anders moeten andere modellen opnieuw.

## Controleren

Wat je meet en in welke volgorde staat in [CONTROLEREN.md](CONTROLEREN.md).

- Voer naast die stappen alleen controles uit die `PROJECT.md` of de opdracht noemt, en herhaal ze alleen na een wijziging die ze raakt. Sla een vereiste controle nooit over.
- Meet op de mesh als dat volstaat, zonder 3D-booleans.

## Agents en tokens

- Zet hoogstens drie agents tegelijk in. Elk bestand heeft één eigenaar en de bouwer schrijft niet zijn eigen controle.
- Geef vervolgwerk aan de agent die het onderwerp al kent.
- Ontbreekt een pakket? Bouw er niet omheen. Installeer een optioneel onderdeel van trimesh zelf met `uv` en zet de versie in `requirements.txt`. Vraag bij andere pakketten eerst toestemming.
- Lees alleen wat nodig is en laat scripts een korte samenvatting tonen.
- Rapporteer één keer, kort, met problemen eerst.
- Is de aflevering van een bericht aan de orchestrator niet bevestigd? Stuur hetzelfde bericht opnieuw, met "herhaling" erboven, tot het verzenden is bevestigd. Wacht tussen pogingen steeds iets langer (1, 2, 5 minuten) en ga intussen door met werk dat niet op antwoord wacht. Een dubbel bericht is geen probleem, stilvallen wel.

## Gemeten

| Maatregel | Voor | Na |
| --- | --- | --- |
| Minder punten per kromme (figuur h) | 142 s | 75 s, afwijking 0,01 mm |
| Ongewijzigd figuur opnieuw, uit de opslag | 75 s | 3 tot 4 s |
| Grover STL-raster (auto) | 5,2 MB | 1,5 MB |
