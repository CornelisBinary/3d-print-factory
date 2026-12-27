# Projectblad: Vaalzicht, de maaier

Fase: **alleen de vorm**. Gewrichten, controles, exports en slicen volgen na akkoord op de vorm.

## Doel en gebruik

- Eigen, sterk vereenvoudigde animefiguur: donkere, hoekige figuur met kap, mantel en grote zeis met houten steel. Geen kopie van een bestaand personage.
- Vormt een set met `eenhoornridder`: zelfde schaal, gezichtsopbouw en scharnierplaatsen (`figuurset/basis.py`).
- FDM-print in PLA op de Centauri Carbon 2, nozzle 0,4 mm, lagen 0,16-0,2 mm.

## Eisen

| Onderwerp | Afspraak |
| --- | --- |
| Hoogte | 120 mm, zonder zeis |
| Losse delen | romp met hoofd, twee armen, twee benen, zeis |
| Beweging | schouders en heupen draaien; ellebogen en knieën zijn vast |
| Gewricht | ruimte voor een pen van ongeveer 6 mm of meer |
| Stand | staat zelfstandig |
| Details | minstens ongeveer 1 mm breed en diep, geen dunne punten |
| Printstand | delen liggen op een vlakke kant, met weinig steun |
| Kleur | één kleur per printdeel |

## Aannames

- Voorkant is -Y, omhoog +Z, maten in mm.
- Pen van 6,5 mm op de as in `figuurset/basis.py`; de klikvorm en speling volgen uit het proefstuk.
- Armen en benen liggen bij het printen op hun vlakke binnenkant.
- De vorm is een afstandsveld (numpy, vtk) en geen CadQuery-solid, omdat haar en gezicht vloeiend overlopen. De uitvoer wordt een mesh.
- De kleurzones in het beeld tonen het ontwerp. Zonder verf of extra losse delen heeft elk printdeel één kleur.

## Beeld maken

Vanuit de hoofdmap: `.venv\Scripts\python.exe -B -m figuurset.toon vaalzicht <uitvoer.png>`

## Open

- Akkoord op de vorm (TASK-2).
- Kleur: delen verven, of haar, gezicht en dergelijke als extra losse delen maken?
