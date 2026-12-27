# Design rules

Sizes and margins for every design in PLA with a 0.4 mm nozzle. A requirement in `PROJECT.md` comes first. Print settings are in `shared/settings.py`, checks in [CHECKING.md](CHECKING.md).

Status: **printed**, **sliced**, **calculated** or **assumed**. The Kamper sturgeon has been printed successfully, but no measurements were recorded, so not a single value here is proven. Change a value only after a test piece, and note the measurement with it.

## Think it through first

- Walk through the use step by step: putting in, holding, taking out, also with all neighbours in place.
- Fix the height with and without base. Add both up beforehand.
- After scaling, recalculate every clearance and thinnest size. Do not scale the fits themselves along.
- Put a quick sketch next to the drawing before you build details.

## Clearance

| Fit | Per side | Status |
| --- | --- | --- |
| Pin in hole, pressed on by hand (figure DK, pin 4.4 mm) | 0.15 mm | assumed |
| Lid that you glue in place (sturgeon) | 0.1 mm, so 0.2 mm on the diameter | assumed |
| Hinge printed assembled (sturgeon) | design 0.4 mm, at least 0.35 mm | assumed |

Always state whether a clearance is per side or on the diameter. Print a small test piece first for a new fit.

## Thickness and width

| Part | Minimum | Status |
| --- | --- | --- |
| Detail, wide and deep | 0.8 mm (two lines) | assumed |
| Recess in a top face | two layers deep | assumed |
| Free-standing part that sticks out | 2 mm; recalculate this per part | assumed |

- **Measuring error:** the check subtracts its measuring error. So draw at least 0.05 mm thicker than the minimum, for example 2.05 mm.
- **Whole lines:** with line 0.45 mm and layer 0.2 mm, the spacing next to each outer line is 0.45 mm and between inner lines about 0.41 mm. Eight lines are therefore about 3.40 mm wide, not 3.60 mm. Status: spacing sliced, width calculated.
- **Solid:** with four walls, the finger of an earlier clip design was solid up to about 4 mm thick. Where it got wider, loose infill appeared in it. Status: sliced. Always check loaded parts in the layer view.

## Joining shapes

- Let parts overlap. Exactly touching gives cavities, edges with four faces and a broken mesh.
- Do not let a groove end exactly on an edge.
- Use as few points per curve as possible and check the deviation. A measurement is in [WORKING-EFFICIENTLY.md](WORKING-EFFICIENTLY.md).

## Overhang and support

- Without support: keep sloping faces at least 40° above the bed. Status: assumed.
- With tree support: consider beforehand whether you can still remove the support near thin parts.
- No support may end up in a hinge or hole that is printed assembled.

## Springs and clamps

- **Hard rule:** do not hold a load with a part that stays bent; PLA relaxes. Use gravity, shape or a screw. A spring is only for snapping in or out, and must be unloaded in rest.
- Strain in PLA at most 0.5% during that short moment, at the thickest size that has to go in. Status: the limit is assumed, the strain is calculated.
- Calculate with E = 3000 MPa and friction 0.3. Status: assumed.
- For a clamp, verify a holding capacity of at least twice the service load under the least favourable credible conditions. Do not count preload from a permanently deflected PLA spring.
