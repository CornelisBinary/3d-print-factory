# 3D print factory

Tools, design rules and examples for designing 3D-printable parts in Python with [CadQuery](https://cadquery.readthedocs.io). A project goes from written requirements to a model, an independent check and a ready-to-slice file for ElegooSlicer. The rules are written so that AI coding agents can follow them too; see [AGENTS.md](AGENTS.md).

> [!IMPORTANT]
> The Kamper sturgeon has been printed successfully, but no settings or measurements of its clearances and hinges were recorded. The other examples are only sliced. Clearances and margins are therefore still assumptions; print a small test piece first.

## Examples

| Figure set Case 42 | Kamper sturgeon |
| --- | --- |
| ![Six small figures, front and back](examples/figure-sets/case42/overview.png) | ![Movable sturgeon with a bell and lid](examples/kamper-sturgeon/preview.png) |

- **Figure sets:** [Case 42](examples/figure-sets/case42) and [Veerweg](examples/figure-sets/veerweg), per figure or as a full plate. Times and weights are in the `README.txt` of each set.
- **Kamper sturgeon:** [a movable fish](examples/kamper-sturgeon) with printed hinges and a bell. [Print file](examples/kamper-sturgeon/Kamper-Steur-CC2.3mf) and [instructions](examples/kamper-sturgeon/README.txt).

The `.3mf` files contain print settings; the `.stl` files contain only the shape.

## What is where

| Folder | Contents |
| --- | --- |
| [`examples/`](examples) | Finished print files with images |
| [`guides/`](guides) | [Design rules](guides/DESIGN-RULES.md), [checking](guides/CHECKING.md), [ElegooSlicer](guides/ELEGOOSLICER-CC2.md) and [working efficiently](guides/WORKING-EFFICIENTLY.md) |
| [`projects/`](projects) | Your own designs; Git ignores them |
| [`shared/`](shared) | Tools for export, checking, slicing and images, plus all print settings |
| [`templates/`](templates) | Empty project sheet and slicer template |

## Set up

These steps are for Windows and PowerShell. You need Git. For slicing you also need ElegooSlicer; version 1.5.3.5 was used here.

```powershell
winget install --id astral-sh.uv -e --scope user
```

Open a new PowerShell window so that `uv` is found, then:

```powershell
git clone https://github.com/CornelisBinary/3dprint-factory.git
cd 3dprint-factory
uv venv --python 3.12 .venv
uv pip install --python .venv\Scripts\python.exe -r requirements.txt
.venv\Scripts\python.exe -B shared\precheck.py --selftest
```

The last line should end with `self-test passed`.

**Linux and macOS** are not tested. The Python path there is `.venv/bin/python`. `shared/run_limited.py` only works on Windows, the slicer path in `shared/export.py` is a Windows path, and `requirements.txt` was recorded on Windows.

## First result

Check an example, including its print settings:

```powershell
.venv\Scripts\python.exe -B shared\precheck.py examples\figure-sets\case42\case42-h.stl --z 61.9:62.1 --project examples\figure-sets\case42\case42-h.3mf --profile FIGURE_TREE_SUPPORT
```

It reports `approved` with the measured size. The notes list thin places, here mostly hair grooves, and what you did not ask it to check. Then open `examples\figure-sets\case42\case42-h.3mf` in ElegooSlicer and choose **Slice plate**.

## Your own project

1. Make a folder and fill in the project sheet: requirements and assumptions first.

   ```powershell
   mkdir projects\my-part
   copy templates\PROJECT.md projects\my-part\PROJECT.md
   ```

2. Save this as `projects\my-part\build.py` and replace the block with your own model:

   ```python
   import sys
   from pathlib import Path

   PROJECT = Path(__file__).resolve().parent
   REPOSITORY = PROJECT.parents[1]
   sys.path.insert(0, str(REPOSITORY / "shared"))

   import cadquery as cq
   from export import export_cad, export_project, slice_project
   from run import new_run, parse_arguments
   from settings import FLAT_STRONG
   from slicer_project import apply_settings

   args = parse_arguments("Build my part")
   part = cq.Workplane().box(40, 20, 5, centered=(True, True, False)).edges("|Z").fillet(3)

   with new_run(PROJECT, args.name) as folder:
       export_cad(part.val(), folder / "part.stl", folder / "part.step")
       export_project(folder / "part.stl", REPOSITORY / "templates" / "CC2-PLA-template.3mf", folder / "part.3mf")
       apply_settings(folder / "part.3mf", FLAT_STRONG)
       if args.slice:
           print(slice_project(folder / "part.3mf"))
   ```

3. Build it and check the newest result. Add `--slice` to the first line for a time and weight estimate from ElegooSlicer.

   ```powershell
   .venv\Scripts\python.exe -B shared\run_limited.py projects\my-part\build.py
   $run = (Get-ChildItem projects\my-part\build -Directory | Sort-Object Name | Select-Object -Last 1).FullName
   .venv\Scripts\python.exe -B shared\precheck.py "$run\part.stl" --x 39.9:40.1 --y 19.9:20.1 --z 4.9:5.1 --step "$run\part.step" --project "$run\part.3mf" --profile FLAT_STRONG
   ```

For critical fits, add a `check.py` that measures the exported files against the requirements in `PROJECT.md`. [CHECKING.md](guides/CHECKING.md) explains how.

## How a project is structured (DDD-lite)

DDD-lite keeps the words and rules of the assignment close to the code. Every kind of decision has one place:

| Layer | Place | Knows nothing about |
| --- | --- | --- |
| Requirements | `PROJECT.md` | code |
| Design rules | [`guides/DESIGN-RULES.md`](guides/DESIGN-RULES.md) | one specific project |
| Print settings | [`shared/settings.py`](shared/settings.py) | CadQuery, files, slicer |
| Geometry | the project's model file | exports, slicer |
| Build and export | the project's `build.py`, with `shared/` | design decisions |
| Independent check | the project's `check.py`, with `shared/precheck.py` | the model's parameters |

Dependencies point inwards: the build uses the geometry, and the geometry uses the rules, never the other way round. The check stands apart and measures the exported files against the requirements. Start with one model file and split only when that makes things clearer; for a simple part, the model can stay in `build.py`.

Name design concepts precisely. For a pin and hole, **diametral clearance** is the difference between their diameters; **radial clearance** is half of that. Record which one is meant, test it independently, and never quietly change a nominal size to make a check pass.

## Printers

Ready to use for one setup: **Elegoo Centauri Carbon 2, 0.4 mm nozzle, PLA, ElegooSlicer 1.5.3.5**.

The STL files are neutral. The 3MF settings, bed size, excluded bed corner and limits belong to this printer. For another printer, change the following; this has not been tested:

- **`templates/CC2-PLA-template.3mf`:** replace it with a project saved in your slicer with one object on the plate. The excluded bed corner is read from this file.
- **`shared/settings.py`:** `NOZZLE`, `TEMPLATE_LINE_WIDTH`, `BED` (a square bed), `PLATE_ROW`, the limits in `MAX_SETTINGS` and the profiles.
- **`shared/export.py`:** `SLICER`, the path of the slicer. A different slicer may also need other command line options and write different G-code comments, which `slice_project` and `shared/slice_check.py` read.

The [design rules](guides/DESIGN-RULES.md) also assume PLA and a 0.4 mm nozzle.
