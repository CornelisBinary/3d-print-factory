# CAT: CAD/CadQuery-werkruimte

Deze richtlijnen gelden voor alle opdrachten onder `cat/`. Werk in de map van de betreffende opdracht. Een specifiekere `AGENTS.md` mag projectdetails toevoegen, maar mag zonder toestemming de goedgekeurde eisen of controles niet afzwakken.

## Van opdracht naar ontwerp

- Leg eerst doel, gebruik, maakmethode, eenheden, kritische maten, spelingen en acceptatiecriteria vast. Scheid eisen van aannames. Vraag vooraf naar ontbrekende informatie die de passing, veiligheid of maakbaarheid verandert. Vraag vóór een wijziging van goedgekeurde maten of toleranties.
- Gebruik de termen uit de opdracht voor de onderdelen en passing. Houd ontwerpmaten op één plek in de bron; onafhankelijke acceptatietests gebruiken de overeengekomen eisen als meetlat, niet dezelfde parameters als verwachte uitkomst.
- Houd bij belangrijke geometrie- of passingwijzigingen ontwerp en acceptatiecontrole gescheiden. Als er twee agents zijn, bouwt de eerste het model en krijgt de tweede alleen de eisen en functie-interface. De CAD-agent wijzigt de onafhankelijke controles niet. Leg twijfel over een controle voor en stop na drie mislukte volledige validatiepogingen, tenzij de gebruiker vooraf een andere grens afspreekt.

## DDD-lite: splitsen wanneer het helpt

- Begin klein: één modelmodule is genoeg zolang de ontwerpregels en het resultaat in één oogopslag te volgen zijn.
- Zodra berekeningen of varianten hergebruikt worden, geef ontwerpbegrippen zoals passing, speling, wanddikte en referentievlak een expliciete naam. Gebruik kleine onveranderlijke dataclasses alleen als er meerdere bij elkaar horende waarden of invarianten zijn.
- Splits pas verder bij meerdere onderdelen met eigen regels, herhaalde bouwstappen of meerdere exportformaten: `domain` voor eisen en rekenregels zonder bestandstoegang, `geometry` voor de CAD-vormen, `build` voor de volgorde en `export` voor bestandsformaten. Afhankelijkheden wijzen naar binnen: de regels kennen geen CadQuery, exporter, slicer, CLI of printer. Laat eenvoudige projecten niet alle lagen aanmaken. `dodge-viper` is het voorbeeld: `viper.py` (geometry), `build.py` en een losse `check.py`, zonder `domain`.
- Deel code tussen projecten pas wanneer minstens twee bestaande projecten aantoonbaar dezelfde regel of handeling nodig hebben. `gedeeld/` bevat geen ontwerpmaten van een project. Zoek na een wijziging daar op welke projecten de module importeren en controleer die allemaal; `export.py` en `run.py` worden door alle vijf gebruikt. Geen DI-container, eventbus, repositorylaag of algemeen CAD-framework als daar geen concrete reden voor is.

## Meten, optimaliseren en opleveren

- Meet de afgesproken eigenschappen: bijvoorbeeld geldige solids, afmetingen, spelingen, contact en interferentie in de relevante standen. Controleer de opleverbestanden door ze opnieuw in te lezen. Voeg bij kritieke passing waar mogelijk een negatieve controle toe, bijvoorbeeld een gevuld gat dat de test moet afkeuren.
- Optimaliseer tegen een gemeten uitgangssituatie op dezelfde invoer en binnen dezelfde nauwkeurigheid. Controleer opnieuw wat de wijziging raakt. Rapporteer geen versnelling of verbetering zonder bewijs. Houd CAD-metingen, slicergedrag en fysieke print- of belastingtests uit elkaar.
- Leg voor herhaalbare opdrachten de exacte buildopdracht, toolversies en uitvoermap vast. Houd bron en gegenereerde bestanden gescheiden. Bundel alleen gecontroleerde uitvoer in een nieuwe `build/run-…/`; mislukte builds vervangen geen geslaagde uitvoer. Een naam achter de datum en tijd mag, bijvoorbeeld `build/run-…-proefprint/`.
- Bewaar slicerprojecten (3MF) alleen in de map van de build waar ze bij horen. Een ongewijzigde 3MF in `referentie/` mag als bron voor slicerinstellingen dienen. Bestanden die de gebruiker in de slicer heeft opgeslagen zijn gebruikerswerk: overschrijf of verwijder ze niet.
- Gebruik bij numerieke 3D-printontwerpen millimeters als uitgangspunt, tenzij de opdracht anders bepaalt. Scheid montagestand en printstand als dat nodig is. Gebruik voor gevraagde neutrale 3MF-uitvoer Core 3MF zonder printerprofiel en controleer schaal, mesh en oriëntatie. Pas een passing aan op basis van een proefstuk en nieuwe metingen, niet op basis van het uiterlijk.
- Volg voor het tekenen de [ontwerpregels](guides/ONTWERPREGELS.md) en controleer volgens [CONTROLEREN.md](guides/CONTROLEREN.md). Printprofielen en STL-nauwkeurigheid staan alleen in `gedeeld/instellingen.py`.
- Volg [Snel en zuinig werken](guides/SNEL-EN-ZUINIG.md) bij builds, renders, slices en het verdelen van werk over agents.
- Lees voor printopdrachten op de Centauri Carbon 2 [de ElegooSlicer-richtlijn](guides/ELEGOOSLICER-CC2.md). Lever zo nodig een afzonderlijk slicerproject met de gemeten instellingen, naast de neutrale CAD-exports.
- Gebruik op Windows `.venv\Scripts\python.exe` uit de hoofdmap, niet het losse commando `python`. De inrichting staat in [README.md](README.md).
- Werk standaard lokaal op de bestaande computer (Windows of remote). SCP/WinSCP is voor bestandsoverdracht. Start geen printer, upload, Git-publicatie, nieuwe cloudomgeving of wijziging aan remote toegang zonder uitdrukkelijke toestemming.

Gebruik [README.md](README.md) voor onboarding en [het projectblad](templates/PROJECT.md) om de eisen van een nieuwe opdracht vast te leggen.
