# Checking

Goal: right after one sketch, one full build and at most one correction build. Sizes and margins for the design are in [DESIGN-RULES.md](DESIGN-RULES.md), print values in `shared/settings.py`.

## Order, from cheap to expensive

Only continue when everything in the row is right. Collect all faults first and fix them together.

| Moment | This must be right |
| --- | --- |
| 1. Before drawing | Packages work: `precheck.py --selftest` passes. Requirements are numbers with a lower and upper limit in `PROJECT.md`. The use is thought through step by step. Height, thinnest parts and clearances are recalculated, also after scaling. |
| 2. After the sketch | The shape is right next to the drawing, from the front and from the back. No thin stalks or separate parts. |
| 3. After the STL | `precheck.py` with the sizes from `PROJECT.md` passes. Critical fits are measured in a section. |
| 4. Before slicing | `precheck.py` with `--step`, `--project` and `--profile` passes. The chain is tested with the smallest part. |
| 5. After slicing | Within the bed, nothing floating, no overlap (`slice_check.py`). Loaded parts are solid in the layer view. Time and weight are noted. |

```powershell
.venv\Scripts\python.exe -B shared\precheck.py part.stl --z 61:63 --contact 20 --wall 2 --step part.step --project part.3mf --profile FLAT_STRONG
```

What you leave out is reported as "not checked". The STL alone takes about 2 s, with STEP 4 to 12 s. With `--project` it also tests the limits from `MAX_SETTINGS`, also per single object. For a plate with several shapes, use the project's own check.

## Calculating with the measuring error

A requirement is only met if the measurement still complies **after subtracting the measuring error**. With `9.9:10.1` and measuring error 0.05 mm, the measurement must therefore be between 9.95 and 10.05. So design at least 0.05 mm inside every limit.

| Measurement in the STL | Measured error | Calculate with |
| --- | --- | --- |
| Hole, per radius: round 10 / 30 / 60 mm | 0.002 / 0.007 / 0.013 mm too small | 0.025 mm |
| Clearance pin in hole, pin up to 12 mm round | 0.003 mm too small | 0.025 mm per face |
| Outer size of sphere, torus and spline | up to 0.011 mm too small | 0.05 mm |
| Wall thickness of plate, rod, tube and shell | up to 0.002 mm too thin | 0.025 mm |
| Volume | up to 0.26% | 0.5% |
| Contact face on the bed, round 3 to 60 mm | 0.06% too small | 1% |

- Source: test shapes of known size, 27-12-2026, at `STL_DELIVERY`. "Calculate with" is the configured STL tolerance, so the upper limit. For volume and contact face it is a wider, chosen limit.
- Sketches are coarser: clearance up to 0.008 mm (`STL_SKETCH`) and 0.023 mm (`STL_SKETCH_CAR`) too small. So approve a fit on the STL to be delivered.
- This is only the error of measuring. **The deviation of the printer is unknown** and is not included here. Clearance 0.15 mm in the STL does not yet say that it fits.

## Second measurement per module

Only for critical sizes, and always by another route.

Do CAD and STL differ? First find the place with sections and test at most 200 points there in the exact CAD shape, never a dense point cloud. Put a time limit on the script. For the figure H&R this took 5 s instead of more than 4 minutes. There the STL was right and the STEP was locally wrong, while `isValid()` reported nothing.

| Module | Measures | Second measurement | Margin | Pitfall |
| --- | --- | --- | --- | --- |
| CadQuery / OCP | size, volume, validity | STL read in again | 0.03 mm per face, 0.5% volume | After an STL export `BoundingBox()` is up to 0.16 mm too large; measure on `shape.copy()`. `isValid()` does not see every fault. |
| trimesh | closed, parts, size, contact, wall thickness | CAD size and volume | see above | A triangle without area is not a hole. A section needs `networkx`, with holes also `rtree`; 3MF needs `networkx` and `lxml`; rays need `embreex`. |
| shapely | hole, clearance and width in a section | nominal size from `PROJECT.md`, or section of the STEP | 0.025 mm per face | One section only sees that height. Do not cut exactly on a face. |
| vtk | image, distance between two shapes | shapely at the same height | 0.05 mm | An image is not a measurement. |
| numpy / scipy | calculations, grid of the layers | calculate a simple shape by hand | grid 0.4 mm | A grid sees nothing smaller than its cell. |
| ElegooSlicer | time, weight, layers | `slice_check.py` reads the G-code | bed 0 mm, floating 0.8 mm | The command line gives no warnings. Time is an estimate. |

## What precheck does not see

- **Wall thickness of sculpted shapes.** The measurement is right, but also counts tapering hair grooves and ridges. So use `--wall` as an approval test for technical shapes. Leave it out for figures: then it is a note with a position, and you recalculate free-standing parts yourself. If the thin place is smaller than 1 mm², it is only a "note"; check that place yourself. A tip or wedge (faces more than 30° apart) does not count.
- **A small local difference between CAD and STL** below 0.5% of the volume.
- **Whether the shape is right, printable or fits.** That is what the sketch, the layer view and a test print are for.
