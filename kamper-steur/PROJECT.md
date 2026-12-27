# Projectblad: Kamper steur

## Doel en gebruik

- Assemblage: beweegbare steur met een belletje, naar de sage van de Kamper steur.
- Functie: siermodel voor volwassenen. Geen speelgoed: het belletje en de vulling zijn klein.
- Maakmethode: FDM op de Centauri Carbon 2, 0,4 mm-nozzle, Generic PLA, zonder steunen.
- Niet in scope: natuurgetrouwe schaal, meerkleurenprint, metalen vulling en ophangringetje (zelf toevoegen).

## Eisen en aannames

| Onderwerp | Afspraak of waarde | Eis / aanname / open vraag |
| --- | --- | --- |
| Eenheden en oriëntatie | mm; snuit op X = 0, staart op X+, buik op Z = 0 | Aanname |
| Lengte | 120 mm, ± 0,2 mm in CAD | Eis |
| Schakels | Maximaal 4; gekozen: 4 schakels met 3 scharnieren | Eis |
| Scharnieren | Verticale as op X = 40, 64 en 85 | Aanname |
| Draaihoek | Minstens 30° naar links en rechts per scharnier | Aanname |
| Speling | Minstens 0,35 mm tussen de schakels in de printstand | Aanname, te toetsen met een proefprint |
| Vasthouden | Schakels kunnen in geen enkele richting los zonder breken | Aanname |
| Belletje | Afsluitbare kamer voor losse stukjes metaal, met klankspleten | Eis |
| Vulling | 4 tot 6 stalen kogeltjes van 3 mm; elk stukje in alle richtingen dikker dan 1,5 mm | Aanname |
| Klank | Moet rinkelen | Eis, alleen fysiek te toetsen |
| Bevestiging | Oog van minstens 3 mm op halsband en belletje, verbonden met ringetje of draad | Aanname |
| Dekseltje | 0,2 mm diametrale speling, met een druppel lijm vastzetten | Aanname |

## Acceptatie en oplevering

`check.py` toetst deze criteria zonder parameters uit `steur.py` te gebruiken.

| Criterium | Hoe controleren? | Verwachte uitkomst |
| --- | --- | --- |
| CAD-geometrie | STEP opnieuw inlezen | 6 geldige solids: 4 schakels, klokje, dekseltje; lengte 120 mm |
| Speling | Kleinste afstand tussen buurschakels | Minstens 0,35 mm |
| Beweging | Elk scharnier en alle scharnieren samen draaien, stappen van 10° | Geen overlap tot en met 30° |
| Vasthouden | Schakel 2 mm verschuiven in zes richtingen | Altijd overlap |
| Belletje | Kogels, klankspleten en dekseltje passen | Kogel van 3 mm past erin, staafje van 1,5 mm past niet door de spleet |
| Printbaarheid | Vlakken flauwer dan 40° boven het bed meten | Minder dan 40 mm² totaal |
| Printmesh en 3MF | STL en 3MF opnieuw inlezen | 6 gesloten delen op het bed, zelfde mesh |
| Slicer | `build.py --slice` | Slicet zonder fouten en zonder steunen |
| Proefprint | Fysiek | Nog niet uitgevoerd |
