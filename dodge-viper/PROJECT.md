# Projectblad: Dodge Viper GTS

## Doel en gebruik

- Onderdeel: vereenvoudigd schaalmodel van een Dodge Viper GTS, één printdeel met vaste wielen.
- Functie: siermodel, geen belasting of passing.
- Maakmethode: FDM op de Centauri Carbon 2, 0,4 mm-nozzle, Generic PLA.
- Niet in scope: draaiende wielen, losse onderdelen, meerkleurenprint, exacte schaalgetrouwheid.

## Eisen en aannames

| Onderwerp | Afspraak of waarde | Eis / aanname / open vraag |
| --- | --- | --- |
| Eenheden en oriëntatie | mm; neus op X−, onderkant op Z = 0 | Eis (bestaand model) |
| Buitenmaten | 92 × 39 × 23 mm, ± 0,05 mm in CAD | Eis (bestaand model) |
| Printstand | Plat op het bed, zonder steunen; bedcontact blijft gelijk | Eis (bestaand model) |
| Strepen, ruiten en deurnaden | 0,4 tot 0,5 mm verdiept (minstens twee lagen van 0,20 mm) | Aanname |
| Zijventilatie en grille | 1,2 mm verdiept | Aanname |
| Achterlichten / kentekenvlak | 0,8 / 0,6 mm verdiept | Aanname |
| Velgen | Vijf spaken van 1,2 mm breed | Aanname |

## Acceptatie en oplevering

`check.py` toetst deze criteria zonder de parameters uit `viper.py` te gebruiken. De eerste
versie in `referentie/` is de meetlat en blijft ongewijzigd. De STL, STEP en preview naast dit blad zijn de actuele versie.

| Criterium | Hoe controleren? | Verwachte uitkomst |
| --- | --- | --- |
| CAD-geometrie | STEP opnieuw inlezen | Eén geldige solid, buitenmaten binnen 0,05 mm |
| Printmesh | STL opnieuw inlezen | Gesloten, één deel, volume binnen 0,1% van STEP |
| Details | Diepte meten tegen de referentie, waar van toepassing links en rechts | Binnen de grenzen in `check.py` |
| Slicerproject | 3MF opnieuw inlezen | Zelfde mesh, op het bed, instellingen ongewijzigd |
| Negatieve controle | `python check.py referentie` | Moet falen op de twaalf details |
| Slicer | `python build.py --slice` | Slicet zonder fouten; tijd en materiaal in `slicer.txt` |
| Proefprint | Fysiek | Nog niet uitgevoerd |

- Uitvoer: STEP, STL, slicerproject-3MF en preview in `build/run-<datum-tijd>/`, of met `--naam proefprint` in `build/run-<datum-tijd>-proefprint/`.
- Buildopdracht en versies: zie `LEESMIJ.txt`.
- De spaken worden alleen visueel in de preview beoordeeld, niet gemeten.
- Besluit 2026-12-26: de versie met details vervangt de eerste versie als actuele export.
- Besluit 2026-12-26: slicerprojecten (3MF) staan alleen in de map van hun build, niet in de projectmap. De 3MF in `referentie/` is alleen de bron voor de slicerinstellingen.
- `build.py` vervangt de actuele exports niet zelf. Kopieer STL, STEP en preview pas na goedkeuring.

## Indeling volgens DDD-lite

| Rol | Bestand | Kent wel | Kent niet |
| --- | --- | --- | --- |
| Eisen | `PROJECT.md` | Afspraken en aannames | Code |
| Geometrie | `viper.py` | Ontwerpmaten en CAD-vormen | Bestanden, slicer, printer |
| Export | `../gedeeld/export.py` | STL, STEP, 3MF, preview, slicer | Ontwerpmaten |
| Volgorde | `build.py`, met `../gedeeld/run.py` voor de uitvoermap | Bouwen, exporteren, controleren, bundelen | Vormen en bestandsformaten |
| Acceptatie | `check.py` | Eisen en referentie | Parameters uit `viper.py` |

Er is bewust geen `domain`-module: het model heeft geen berekende passing of gedeelde rekenregels.
