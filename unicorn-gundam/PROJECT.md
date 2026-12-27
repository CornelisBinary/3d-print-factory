# Projectblad: RX-0 Unicorn Gundam

## Doel en gebruik

- Onderdeel: gestileerde buste van de RX-0 Unicorn Gundam in Destroy Mode, één printdeel op eigen sokkel.
- Functie: siermodel, geen belasting of passing.
- Maakmethode: FDM op de Centauri Carbon 2, 0,4 mm-nozzle, Generic PLA, één kleur.
- Opdracht 2026-12-26: het model bijwerken naar een net, afgewerkt ontwerp, zoals bij de Dodge Viper.
- Niet in scope: losse of beweegbare onderdelen, meerkleurenprint, exacte schaalgetrouwheid.

## Eisen en aannames

| Onderwerp | Afspraak of waarde | Eis / aanname / open vraag |
| --- | --- | --- |
| Eenheden en oriëntatie | mm; gezicht op Y−, onderkant op Z = 0, midden op X = 0 | Eis (bestaand model) |
| Buitenmaten | 104,8 × 46,1 × 103,4 mm, ± 0,05 mm in CAD | Eis |
| Opbouw | Eén solid, één kleur, eigen sokkel | Eis |
| Printstand | Rechtop; bedcontact niet kleiner dan de eerste versie (1904 mm²) | Eis |
| Slicerinstellingen | 0,16 mm laaghoogte, 3 wanden, 12% gyroid, automatische boomsteunen | Eis (bestaand slicerproject) |
| V-vin | Nergens zwakker dan de eerste versie | Eis |
| Steun en printtijd | In dezelfde orde als de eerste versie | Eis |
| "Dezelfde orde" | Hoogstens 10% meer tijd en materiaal | Aanname |
| Sleuven | 1,4 mm hoog, 1,5 mm diep; maskersleuven 1,1 mm hoog, 1,6 mm diep | Aanname |
| Paneellijnen | 1,0 mm breed en 1,0 mm diep: ruim twee lijnbreedtes van 0,4 mm | Aanname |
| Punt van de V-vin | Stompe punt, minstens 1,2 mm breed (drie lijnbreedtes) | Aanname |

## Acceptatie en oplevering

`check.py` toetst deze criteria zonder `unicorn.py` of de parameters daaruit te gebruiken. De eerste
versie in `referentie/` is de meetlat en blijft ongewijzigd.

| Criterium | Hoe controleren? | Verwachte uitkomst |
| --- | --- | --- |
| CAD-geometrie | STEP opnieuw inlezen | Eén geldige solid, buitenmaten binnen 0,05 mm, grenzen X ± 52,4, Y −22,7 tot 23,4, Z 0 tot 103,4, elk binnen 0,05 mm |
| Printmesh | STL opnieuw inlezen | Gesloten, één deel, dezelfde grenzen binnen 0,05 mm, volume binnen 0,01% van STEP |
| Bedcontact | Oppervlak van de driehoeken op Z = 0 | Minstens dat van de referentie (− 1 mm²) |
| Volume | STEP tegen de referentie | Binnen 5% |
| Details | Zie "Details meten" | Diepte en opening binnen de tabel, links en rechts |
| V-vin | Zie "V-vin meten" | Doorsnede minstens gelijk aan de referentie, stompe punt |
| Slicerproject | 3MF opnieuw inlezen | Zelfde mesh als de STL, op het bed, binnen 256 × 256 mm |
| Slicerinstellingen | 3MF opnieuw inlezen | Zie "Slicerinstellingen" |
| Negatieve controle | `check.py referentie` | Moet falen op alle details met "ja" in de laatste kolom en op de punt van de V-vin |
| Slicer | `build.py --slice` | Slicet zonder fouten, hoogstens 10% meer dan de referentie (3 u 19 min 24 s en 58,25 g, dezelfde slicer op deze pc) |
| Proefprint | Fysiek | Nog niet uitgevoerd |

### Details meten

Meet met rechte stralen op de STL. Alle punten in mm.

- Richting **voor**: vanaf Y = −60 in +Y; punten zijn (X, Z). Richting **achter**: vanaf Y = 60 in −Y; punten zijn (X, Z).
- Richting **zij**: vanaf X = 80 in −X; punten zijn (Y, Z). Voor de andere kant vanaf X = −80 in +X.
- **Diepte** = afstand tot het punt in het detail, min het gemiddelde van de afstanden tot de punten ernaast.
- **Opening** = lengte van het aaneengesloten stuk rond het meetpunt dat minstens 0,5 mm dieper ligt dan dat
  gemiddelde. Meet in Z (h) of in X (b), in stappen van hoogstens 0,05 mm.
- Herhaal voor en achter met −X, tenzij X = 0.

| Detail | Richting | In detail | Ernaast | Diepte min–max | Opening min–max | Faalt in referentie |
| --- | --- | --- | --- | --- | --- | --- |
| Borstsleuf onder | voor | 16; 43,93 | 16; 42,53 en 16; 45,4 | 1,3–1,8 | h 1,2–1,6 | nee |
| Borstsleuf midden | voor | 16; 47,03 | 16; 45,5 en 16; 48,5 | 1,3–1,8 | h 1,2–1,6 | ja |
| Borstsleuf boven | voor | 16; 50,13 | 16; 48,6 en 16; 51,6 | 1,3–1,8 | h 1,2–1,6 | ja |
| Naad borstplaat | voor | 24,7; 47 | 23,2; 47 en 26,2; 47 | 0,8–1,3 | b 0,8–1,3 | ja |
| V-groef cockpit | voor | 3; 49,02 | 3; 47,2 en 3; 50,8 | 1,3–1,8 | h 1,0–1,6 | ja |
| Oog, spleet onder wenkbrauw | voor | 6; 74,45 | 6; 72,9 | 1,5–3,0 | h 0,8–1,6 | ja |
| Oog, spleet boven wang | voor | 5; 70,9 | 5; 72,4 | 1,5–3,0 | h 1,0–2,0 | ja |
| Maskersleuf boven | voor | 3,4; 67,97 | 3,4; 67,05 en 3,4; 68,9 | 1,3–1,9 | h 0,95–1,3 | ja |
| Maskersleuf onder | voor | 3,4; 65,65 | 3,4; 64,9 en 3,4; 66,5 | 1,3–1,9 | h 0,95–1,3 | ja |
| Schoudersleuf | voor | 38; 50,3 | 38; 48,9 en 38; 51,7 | 1,3–1,8 | h 1,2–1,6 | ja |
| Schouderring | voor | 40; 58,1 | 40; 57,3 | 0,8–1,6 | geen eis | ja |
| Schouderzijsleuf onder | zij | 0; 49,3 | 0; 47,9 en 0; 50,7 | 1,3–1,8 | h 1,2–1,6 | ja |
| Schouderzijsleuf boven | zij | 0; 52,3 | 0; 50,9 en 0; 53,7 | 1,3–1,8 | h 1,2–1,6 | ja |
| Oorvak | zij | 2; 74 | −2,4; 74 en 6; 74 | 0,8–1,3 | h 6–9 | ja |
| Taillegroef achter | achter | 0; 24,5 | 0; 23,7 | 0,5–1,3 | geen eis | ja |
| Taillegroef zij | zij | 0; 24,5 | 0; 23,7 | 0,4–1,3 | geen eis | ja |
| Ruglijn | achter | 9,5; 31 | 8,3; 31 en 10,7; 31 | 0,8–1,3 | b 0,8–1,3 | ja |
| Helmring achter | achter | 4,5; 72,7 | 4,5; 71,9 | 0,7–1,3 | geen eis | ja |
| Helmlijn achter | achter | 6,9; 79 | 5,7; 79 en 8,1; 79 | 0,8–1,3 | b 0,8–1,3 | ja |
| Rugzaksleuf onder | achter | 0; 45,1 | 0; 43,7 en 0; 46,7 | 1,3–1,8 | h 1,2–1,6 | nee |
| Rugzaksleuf midden | achter | 0; 48,3 | 0; 46,9 en 0; 49,9 | 1,3–1,8 | h 1,2–1,6 | nee |
| Rugzaksleuf boven | achter | 0; 51,5 | 0; 50,1 en 0; 53,1 | 1,3–1,8 | h 1,2–1,6 | nee |
| Stuwergroef | achter | 17; 51,9 | 17; 51,1 | 0,8–1,6 | geen eis | ja |

De taillegroef, ringen en stuwergroef lopen over schuine vlakken. Hun diepte langs de straal wijkt daarom af
van de ontworpen 1,0 mm. "Nee" betekent dat dit detail in de eerste versie al diep genoeg was.

### V-vin meten

- Neem van de STL en de referentie-STL een horizontale doorsnede bij X > 9 en Y < 0 op Z = 90, 96 en 102.
  De oppervlakte is op elke hoogte minstens die van de referentie. Herhaal voor X < −9.
- Op Z = 103 is de vin in X minstens 1,2 mm breed en in Y minstens 3 mm dik. In de referentie is hij daar 0,28 mm breed.

### Slicerinstellingen

Lees `Metadata/project_settings.config` in de 3MF.

| Sleutel | Waarde |
| --- | --- |
| `printer_settings_id` | bevat "Centauri Carbon 2" |
| `nozzle_diameter` | eerste waarde "0.4" |
| `layer_height` | "0.16" |
| `wall_loops` | "3" |
| `sparse_infill_density` / `sparse_infill_pattern` | "12%" / "gyroid" |
| `enable_support` / `support_type` | "1" / "tree(auto)" |
| `filament_type` / `filament_settings_id` | eerste waarde "PLA" / begint met "Generic PLA" |

De mesh in de 3MF is één object op extruder 1.

### Uitvoer en besluiten

- Modelfunctie: `build_bust()` in `unicorn.py`, zonder argumenten; geeft één CadQuery-`Solid`.
- Controlefunctie: `check(map)` in `check.py`; drukt elk resultaat af en geeft `True` of `False`. Los te starten als `check.py <map>`, met afsluitcode 1 bij afkeuring.
- Bestandsnamen: `Unicorn-Gundam.step`, `Unicorn-Gundam.stl`, `Unicorn-Gundam-CC2.3mf`. De preview heet `Unicorn-Gundam-preview.png` en ontstaat pas na de controle; `check.py` eist hem niet.
- Uitvoermap: `build/run-<datum-tijd>/`, of met `--naam proefprint` `build/run-<datum-tijd>-proefprint/`.
- Buildopdracht, vanuit deze map: `..\.venv\Scripts\python.exe -B build.py --slice`. Versies: Python 3.12, CadQuery 2.8.0, ElegooSlicer 1.5.3.5.
- Links en rechts zijn gelijk doordat het model ze spiegelt. De details en de V-vin worden aan beide kanten gemeten.
- Niet gemeten, alleen op beeld beoordeeld: vorm van gezicht, kraag, buikplaten en afschuiningen.
- Besluit 2026-12-26: slicerprojecten (3MF) staan alleen in de map van hun build. De 3MF in `referentie/` is alleen de bron voor de slicerinstellingen.
- Besluit 2026-12-26: het nieuwe ontwerp is goedgekeurd en vervangt de eerste versie. De STL, STEP en preview naast dit blad zijn de actuele versie, uit `build/run-20261226-223326/`.
- `build.py` vervangt de actuele exports niet zelf. Kopieer STL, STEP en preview pas na goedkeuring.

## Indeling volgens DDD-lite

| Rol | Bestand | Kent wel | Kent niet |
| --- | --- | --- | --- |
| Eisen | `PROJECT.md` | Afspraken en aannames | Code |
| Geometrie | `unicorn.py` | Ontwerpmaten en CAD-vormen | Bestanden, slicer, printer |
| Export | `../gedeeld/export.py` | STL, STEP, 3MF, preview, slicer | Ontwerpmaten |
| Volgorde | `build.py`, met `../gedeeld/run.py` voor de uitvoermap | Bouwen, exporteren, controleren, bundelen | Vormen en bestandsformaten |
| Acceptatie | `check.py` | Eisen en referentie | Parameters uit `unicorn.py` |

Er is bewust geen `domain`-module: het model heeft geen berekende passing of gedeelde rekenregels.
