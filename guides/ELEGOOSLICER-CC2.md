# ElegooSlicer · Centauri Carbon 2

This guide is about operating the slicer. The values per profile are in `shared/settings.py`.

## Agreed limits

- The maxima for infill, walls, skin layers per side and line width are in `MAX_SETTINGS` in `shared/settings.py`. Never exceed them; so never set the infill to 100% either. Choose lower if the design allows it.
- A closed CAD shape can therefore have a partly filled inside. First make the geometry stronger at loaded places, without changing the approved fit.

## Printer and material

- Use ElegooSlicer with the built-in machine profile **Centauri Carbon 2** and the nozzle that is really on it. Do not take over settings from another Centauri.
- Take the bed side and material slot from the printer project used.
- Choose the PLA profile that matches the spool. If spool and calibration are unknown, start with Generic PLA. Keep the maximum volumetric flow until a calibrated profile shows otherwise. The maximum speed of the printer is not a flow value.

## Choosing a profile

| Part | Profile |
| --- | --- |
| Figure with overhang | `FIGURE_TREE_SUPPORT` |
| Flat, loaded part without support | `FLAT_STRONG` |
| Something else | the template from `templates/`; record deviations as a new profile |

Do not take over a profile blindly: shape, use and acceptance criteria decide the choice. Both profiles are sliced, not printed yet.

## Preparing

1. Use the saved project 3MF as the source and leave it intact. `shared/slicer_project.py` puts a profile in the copy. Keep a neutral CAD 3MF separate.
2. Use approved meshes in mm and in the print position. Check for each part that it stands on the bed, fits within the print area and has no unwanted support, second colour or other material.
3. Slice with the same slicer version and note total time and material. With a time limit, measure the whole plate and first change only the necessary process.
4. In the layer view, look at the first layer, skin layers, bridges, support and loaded parts. The command line gives no warnings; `shared/slice_check.py` therefore measures in the G-code.
5. Deliver a project 3MF with meshes, placement and settings. Note slicer version, printer, nozzle, material, time and warnings. Do not deliver G-code if a project is enough, and send nothing to the printer.
6. The user opens the project, chooses **Slice plate** and compares time and layers with the note. An estimate is not a measured print time; test the fit and strength of a new design with a print.

Slicing separately in PowerShell, only with temporary G-code:

```powershell
$out = New-Item -ItemType Directory -Force "$env:TEMP\slice-check"
Start-Process 'C:\Program Files\ElegooSlicer\elegoo-slicer.exe' -Wait -ArgumentList "--slice 0 --outputdir `"$out`" `"C:\path\to\project.3mf`""
Select-String "$out\plate_1.gcode" -Pattern 'estimated printing time|total filament used'
```
