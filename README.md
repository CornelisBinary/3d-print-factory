# CAT · Werkruimte voor CAD/CadQuery

Deze werkmap staat op Windows in `C:\coding\factory`. Met **CAT** bedoelen we de werkmap; CadQuery is de gebruikelijke modelleermethode, geen vereiste als de opdracht iets anders nodig heeft.

- [AGENTS.md](AGENTS.md) bevat de gedeelde regels voor Droid en Workstreams.
- [templates/PROJECT.md](templates/PROJECT.md) is het startblad voor een nieuwe opdracht.
- [kamper-steur](kamper-steur/PROJECT.md) is het voorbeeld met scharnieren en meerdere delen; [dodge-viper](dodge-viper/PROJECT.md) en [unicorn-gundam](unicorn-gundam/PROJECT.md) zijn de voorbeelden uit één stuk, de laatste met boomsteunen.
- [figurensets](figurensets/PROJECT.md) heeft boomsteun en meerdere figuren per plaat; [pettenklip](pettenklip/PROJECT.md) is een belast, verend deel.
- [examples](examples) bevat kant-en-klare printbestanden van de pettenklip, de figurensets en de kamper-steur. Nieuwe builds komen in `build/` en gaan niet mee naar Git.

| Zoek je | Kijk in |
| --- | --- |
| Maten en marges voor elk ontwerp | [ONTWERPREGELS.md](guides/ONTWERPREGELS.md) |
| Printprofielen en STL-nauwkeurigheid | [instellingen.py](gedeeld/instellingen.py) |
| Wat je controleert en hoe precies dat is | [CONTROLEREN.md](guides/CONTROLEREN.md) |
| ElegooSlicer bedienen | [ELEGOOSLICER-CC2.md](guides/ELEGOOSLICER-CC2.md) |
| Rekenen, agents en tokens | [SNEL-EN-ZUINIG.md](guides/SNEL-EN-ZUINIG.md) |

## Windows inrichten

Je hebt eenmalig `uv` en de vastgelegde Python-pakketten nodig. Open PowerShell in de hoofdmap:

```powershell
winget install --id astral-sh.uv -e --scope user
# Open hierna een nieuw PowerShell-venster, zodat uv gevonden wordt.
uv venv --python 3.12 .venv
uv pip install --python .venv\Scripts\python.exe -r requirements.txt
```

- Start scripts altijd met `.venv\Scripts\python.exe`. Het losse commando `python` kan op deze computer naar Python 2.7 verwijzen en werkt niet met CadQuery.
- `requirements.txt` legt alle versies vast, waaronder CadQuery 2.8.0. Activeren van de omgeving is niet nodig.
- Controleer de installatie met `.venv\Scripts\python.exe -B gedeeld\voorcheck.py --zelftest`.
- Voor printprojecten is ElegooSlicer nodig, hier versie 1.5.3.5 in `C:\Program Files\ElegooSlicer`.
- Bouw en controleer een project vanuit `dodge-viper`, `kamper-steur` of `unicorn-gundam` met `..\.venv\Scripts\python.exe build.py --slice`.

## Nieuwe opdracht starten

1. Maak in de hoofdmap één map voor de opdracht. Kopieer het projectblad daarheen als `PROJECT.md` en vul eerst de eisen, aannames en meetbare criteria in.
2. Maak alleen wat de opdracht nodig heeft: meestal een model, een controlebestand en een korte README met de buildopdracht. Voeg een apart buildscript toe als er meerdere uitvoerstappen zijn. Laat `build/` weg zolang er geen gegenereerde bestanden zijn. Slicerprojecten (3MF) staan alleen in de map van hun build.
3. Bouw zware projecten via `gedeeld/reken.py`; zie [SNEL-EN-ZUINIG.md](guides/SNEL-EN-ZUINIG.md).

## Alleen op de remote computer

Dit geldt niet voor Windows. De werkmap heet daar `/home/factory-user/cat`. De lagerloze draaitafel staat daar in `../turntable`; dat is een voorbeeld van een gevalideerde build, geen bron voor maten of toleranties.

Bouw via SSH op die computer, met vastgelegde versies. Download alleen de relevante uitvoer via WinSCP/SCP. Start een Workstream daar in `/home/factory-user/cat` en verwijs naar de opdrachtmap. Als je direct in een submap start, noem `/home/factory-user/cat/AGENTS.md` ook expliciet in de opdracht. Bijvoorbeeld:

> Volg `/home/factory-user/cat/AGENTS.md` en het `PROJECT.md` van deze opdracht. Gebruik de bestaande computer. Bouw en controleer alleen wat is afgesproken. Rapporteer de gemeten resultaten, de uitvoermap en wat nog fysiek moet worden getest.

De map kan ook gewoon via SSH worden gebruikt; Git, cloudsetup en een nieuw Workstream zijn niet nodig om uit te voeren.

## Wat DDD-lite hier betekent

DDD-lite houdt de woorden en ontwerpregels uit de opdracht dicht bij de broncode. Het is geen verplichte mappenstructuur.

| Situatie | Aanpak |
| --- | --- |
| Eén onderdeel of een eenvoudige set | Houd de parameters en geometrie in één modelmodule. Houd de acceptatiecontrole daarbuiten. |
| Meerdere onderdelen, berekende passing of varianten | Benoem ontwerpbegrippen en isoleer de rekenregels die meerdere onderdelen delen. Zet CAD-opbouw in een eigen module zodra dat de regels eenvoudiger testbaar maakt. |
| Terugkerende productie of meerdere uitvoerformaten | Een buildopdracht stuurt modelleren, exporteren en opnieuw inlezen aan. De STL/STEP/3MF-exporters verzorgen bestanden en kennen geen ontwerpbeslissingen. Voorbeeld: [`dodge-viper`](dodge-viper/PROJECT.md). |

Voorbeeld: bij een pen en gat is **diametrale speling** het verschil tussen hun diameters; **radiale speling** is daarvan de helft. Leg vast welke speling de gebruiker bedoelt, bereken en toets die onafhankelijk, en verander de nominale maten niet stilzwijgend om een controle groen te krijgen.
