# Projectblad: figurensets CASE 42 en VEERWEG

## Doel en gebruik

- Twaalf losse minifiguren naar de tekeningen en `omschrijving.txt` in `referentie/` (niet wijzigen). Twee sets van zes.
- Decoratief, zonder belasting. PLA, Centauri Carbon 2, nozzle 0,4 mm.
- Niet in scope: kleur, merklogo's en merknamen op de auto.

## Eisen en aannames

| Onderwerp | Afspraak | Soort |
| --- | --- | --- |
| Eenheden en stand | mm; voorkant naar -Y, onderkant op z = 0, montagestand is printstand | eis |
| Mensfiguren | 60 mm van zool tot kruin, plus een rond voetje van 2 mm: 62 mm totaal | eis; voetje is een keuze naar de tekening |
| DK | iets groter: ongeveer 66 mm plus voetje, dus schaal 1,1 | keuze |
| Auto | ongeveer 75 mm lang | eis |
| Fable in de doos | ongeveer 47 mm hoog, doos 40 x 27 x 23 mm | keuze naar de overzichtstekening |
| Witte raaf | ongeveer 40 mm lang, 28 mm hoog met voetje | keuze naar de overzichtstekening |
| Doos van november | doos 22 x 15 x 13,5 mm; kleinste figuur | keuze naar de overzichtstekening |
| Een lichaam | elk figuur is een solid met het attribuut eraan vast; alleen de vier paar schoenen van DK zijn los | eis |
| Schoenpassing DK | been als ronde pen, 0,15 mm speling per zijde, gelijk voor alle paren | aanname, met een proefprint te testen |
| Kleine details | 0,8 mm of meer breed en diep; vrije delen ongeveer 2 mm of dikker | eis; haargroeven lopen aan de uiteinden smal uit |
| Printinstelling | laag 0,16 mm, boomsteun toegestaan | eis |

## Bestanden en functies

| Bestand | Inhoud |
| --- | --- |
| `bouwstenen.py` | hoofd, haar, lijf, schoenen en reliëf; bestaande namen, argumenten en uitkomsten blijven gelijk |
| `case42.py`, `veerweg.py`, `auto.py` | de figuren; elk met `FIGUREN = {bestandsnaam: functie zonder argumenten die een solid teruggeeft}` |
| `vorm.py` | vormfase: `vorm.py <module> [figuur ...] --beeld <naam>` schrijft STL en beeld naar `build/vorm/` |
| `beeld.py` | overzichtsbeeld van STL-bestanden |
| `build.py` | oplevering naar `build/run-.../` |
| `check.py` | acceptatiecontrole van een run |

- `case42.h_figure(attributen, rechterhand, linkerhand)` maakt h met pony en hoodie, ook voor VEERWEG. Attributen zijn vormen met de zolen op z = 0; het voetje komt er daarna onder.
- `bouwstenen.figure(...)` voegt samen en zet het voetje op z = 0. Een figuur van 60 mm wordt dus 62 mm.
- Bestandsnamen in `FIGUREN` zijn kleine letters, cijfers en streepjes, zonder extensie.

## Acceptatie en oplevering

| Criterium | Controle | Uitkomst |
| --- | --- | --- |
| CAD | geldig, een solid per figuur | ja |
| STL | opnieuw ingelezen: gesloten, juiste hoogte, vlak op het bed | ja |
| Slicerproject | laag 0,16 mm, steun aan, CC2, PLA | ja |
| Slicen | elk bestand een keer | tijd en grammen, geen fout |

- Per figuur STL, STEP en slicer-3MF; per set een plaat-3MF; `LEESMIJ.txt` met bestanden, tijd en grammen.
- Geen 3D-booleans in de controle. Een zware taak tegelijk, op prioriteit BelowNormal en binnen het gedeelde slot.

- Bouwen: `.venv\Scripts\python.exe -B gedeeld\reken.py figurensets\build.py <case42|veerweg|alles> [figuur ...] --slice` (Python 3.12, CadQuery 2.8.0, ElegooSlicer 1.5.3.5).
- `slicen.py` meet in de G-code tijd, gewicht, bedgrenzen, overlap en delen zonder steun, omdat ElegooSlicer via de opdrachtregel geen waarschuwingen geeft.
