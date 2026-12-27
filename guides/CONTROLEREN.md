# Controleren

Doel: goed na één schets, één volledige build en hoogstens één correctiebuild. Maten en marges voor het ontwerp staan in [ONTWERPREGELS.md](ONTWERPREGELS.md), printwaarden in `gedeeld/instellingen.py`.

## Volgorde, van goedkoop naar duur

Ga pas door als alles in de rij klopt. Verzamel eerst alle fouten en herstel ze samen.

| Moment | Dit moet kloppen |
| --- | --- |
| 1. Voor het tekenen | Pakketten werken: `voorcheck.py --zelftest` is goed. Eisen staan als getal met onder- en bovengrens in `PROJECT.md`. Gebruik is stap voor stap doordacht. Hoogte, dunste delen en spelingen zijn nagerekend, ook na schalen. |
| 2. Na de schets | Vorm klopt naast de tekening, van voren en van achteren. Geen dunne steeltjes of losse delen. |
| 3. Na de STL | `voorcheck.py` met de maten uit `PROJECT.md` is goed. Kritische passingen zijn gemeten in een doorsnede. |
| 4. Voor het slicen | `voorcheck.py` met `--step`, `--project` en `--profiel` is goed. De keten is getest met het kleinste onderdeel. |
| 5. Na het slicen | Binnen het bed, niets zwevend, geen overlap (`slicen.py`). Belaste delen zijn massief in de laagweergave. Tijd en gewicht zijn genoteerd. |

```powershell
.venv\Scripts\python.exe -B gedeeld\voorcheck.py vorm.stl --z 61:63 --contact 20 --wand 2 --step vorm.step --project vorm.3mf --profiel FLAT_STRONG
```

Wat je weglaat, meldt hij als "niet gekeurd". Alleen de STL duurt ongeveer 2 s, met STEP 4 tot 12 s. Met `--project` toetst hij ook de grenzen uit `MAX_SETTINGS`, ook per los object. Voor een plaat met meer vormen gebruik je de controle van het project.

## Rekenen met de meetfout

Een eis is pas gehaald als de meting **na aftrek van de meetfout** nog voldoet. Bij `9,9:10,1` en meetfout 0,05 mm moet de meting dus tussen 9,95 en 10,05 liggen. Ontwerp daarom minstens 0,05 mm binnen elke grens.

| Meting in de STL | Gemeten fout | Reken met |
| --- | --- | --- |
| Gat, per straal: rond 10 / 30 / 60 mm | 0,002 / 0,007 / 0,013 mm te klein | 0,025 mm |
| Speling pen in gat, pen tot 12 mm rond | 0,003 mm te klein | 0,025 mm per vlak |
| Buitenmaat van bol, torus en spline | tot 0,011 mm te klein | 0,05 mm |
| Wanddikte van plaat, staaf, buis en schil | tot 0,002 mm te dun | 0,025 mm |
| Volume | tot 0,26% | 0,5% |
| Contactvlak op het bed, rond 3 tot 60 mm | 0,06% te klein | 1% |

- Bron: proefvormen met bekende maat, 27-12-2026, op `STL_DELIVERY`. "Reken met" is de ingestelde STL-tolerantie, dus de bovengrens. Bij volume en contactvlak is het een ruimere, gekozen grens.
- Schetsen zijn grover: speling tot 0,008 mm (`STL_SKETCH`) en 0,023 mm (`STL_SKETCH_CAR`) te klein. Keur een passing dus op de opleverbare STL.
- Dit is alleen de fout van het meten. **De afwijking van de printer is onbekend** en staat hier niet in. Speling 0,15 mm in de STL zegt nog niet dat het past.

## Tweede meting per module

Alleen voor kritische maten, en altijd langs een andere weg.

Verschillen CAD en STL? Zoek de plek eerst met doorsneden en test daar hoogstens 200 punten in de exacte CAD-vorm, nooit een dichte puntenwolk. Zet een tijdgrens op het script. Bij H&R kostte dat 5 s in plaats van ruim 4 minuten. Daar was de STL goed en de STEP plaatselijk fout, terwijl `isValid()` niets meldde.

| Module | Meet | Tweede meting | Marge | Valkuil |
| --- | --- | --- | --- | --- |
| CadQuery / OCP | maat, volume, geldigheid | STL opnieuw ingelezen | 0,03 mm per vlak, 0,5% volume | Na een STL-export is `BoundingBox()` tot 0,16 mm te groot; meet op `shape.copy()`. `isValid()` ziet niet elke fout. |
| trimesh | dicht, delen, maat, contact, wanddikte | CAD-maat en volume | zie boven | Driehoek zonder oppervlak is geen gat. Doorsnede vraagt `networkx`, met gaten ook `rtree`; 3MF vraagt `networkx` en `lxml`; stralen vragen `embreex`. |
| shapely | gat, speling en breedte in een doorsnede | nominale maat uit `PROJECT.md`, of doorsnede van de STEP | 0,025 mm per vlak | Eén doorsnede ziet alleen die hoogte. Snijd niet precies op een vlak. |
| vtk | beeld, afstand tussen twee vormen | shapely op dezelfde hoogte | 0,05 mm | Een beeld is geen meting. |
| numpy / scipy | rekenwerk, raster van de lagen | met de hand narekenen op een eenvoudige vorm | raster 0,4 mm | Een raster ziet niets kleiner dan zijn cel. |
| ElegooSlicer | tijd, gewicht, lagen | `slicen.py` leest de G-code | bed 0 mm, zwevend 0,8 mm | De opdrachtregel geeft geen waarschuwingen. Tijd is een schatting. |

## Wat voorcheck niet ziet

- **Wanddikte bij gebeeldhouwde vormen.** De meting klopt, maar telt ook uitlopende haargroeven en ribbels mee. Gebruik `--wand` daarom als keuring bij technische vormen. Laat hem bij figuren weg: dan is het een melding met plaats, en reken je vrije delen zelf na. Is de dunne plek kleiner dan 1 mm², dan is het alleen een "let op"; kijk die plek zelf na. Een punt of wig (vlakken meer dan 30° uit elkaar) telt niet mee.
- **Een klein plaatselijk verschil tussen CAD en STL** onder 0,5% van het volume.
- **Of de vorm klopt, te printen is of past.** Daarvoor zijn de schets, de laagweergave en een proefprint.
