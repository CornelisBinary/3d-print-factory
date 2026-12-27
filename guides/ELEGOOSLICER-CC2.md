# ElegooSlicer · Centauri Carbon 2

Deze guide gaat over het bedienen van de slicer. De waarden per profiel staan in `gedeeld/instellingen.py`.

## Grenzen voor deze gebruiker

- De maxima voor infill, wanden, huidlagen per zijde en lijnbreedte staan in `MAX_SETTINGS` in `gedeeld/instellingen.py`. Ga er nooit overheen; zet de infill dus ook nooit op 100%. Kies lager als het ontwerp dat toelaat.
- Een gesloten CAD-vorm kan dus een deels gevulde binnenkant hebben. Maak eerst de geometrie sterker op belaste plekken, zonder de goedgekeurde passing te wijzigen.

## Printer en materiaal

- Gebruik ElegooSlicer met het ingebouwde machineprofiel **Centauri Carbon 2** en de nozzle die er echt op zit. Neem geen instellingen van een andere Centauri over.
- Neem bedzijde en materiaalslot over uit het gebruikte printerproject.
- Kies het PLA-profiel dat bij de spoel past. Zijn spoel en kalibratie onbekend, begin dan met Generic PLA. Houd de maximale volumetrische flow aan tot een gekalibreerd profiel iets anders aantoont. De maximumsnelheid van de printer is geen flowwaarde.

## Profiel kiezen

| Onderdeel | Profiel |
| --- | --- |
| Figuur met overhang | `FIGURE_TREE_SUPPORT` |
| Plat, belast deel zonder steun | `FLAT_STRONG` |
| Iets anders | het sjabloon uit `referentie/`; leg afwijkingen vast als nieuw profiel |

Neem een profiel niet blind over: vorm, gebruik en acceptatiecriteria bepalen de keuze. Beide profielen zijn gesliced, nog niet geprint.

## Klaarzetten

1. Gebruik de opgeslagen project-3MF als bron en laat die intact. `gedeeld/slicerproject.py` zet een profiel in de kopie. Houd een neutrale CAD-3MF apart.
2. Gebruik goedgekeurde meshes in mm en in de printstand. Controleer per onderdeel dat het op het bed staat, binnen het printgebied past en geen ongewenste steun, tweede kleur of ander materiaal heeft.
3. Slice met dezelfde slicerversie en noteer totale tijd en materiaal. Bij een tijdslimiet meet je de hele plaat en verander je eerst alleen het noodzakelijke proces.
4. Bekijk in de laagweergave de eerste laag, huidlagen, bruggen, steun en belaste delen. De opdrachtregel geeft geen waarschuwingen; `figurensets/slicen.py` meet daarom in de G-code.
5. Lever een project-3MF met meshes, plaatsing en instellingen. Noteer slicerversie, printer, nozzle, materiaal, tijd en waarschuwingen. Lever geen G-code als een project volstaat en stuur niets naar de printer.
6. De gebruiker opent het project, kiest **Plaat slicen** en vergelijkt tijd en lagen met de notitie. Een schatting is geen gemeten printtijd; test passing en sterkte van een nieuw ontwerp met een print.

Los slicen in PowerShell, alleen met tijdelijke G-code:

```powershell
$uit = New-Item -ItemType Directory -Force "$env:TEMP\slice-meting"
Start-Process 'C:\Program Files\ElegooSlicer\elegoo-slicer.exe' -Wait -ArgumentList "--slice 0 --outputdir `"$uit`" `"C:\pad\naar\project.3mf`""
Select-String "$uit\plate_1.gcode" -Pattern 'estimated printing time|total filament used'
```
