"""Measure the exported files against the agreed numbers in PROJECT.md; knows nothing of klip.py.

    .venv\\Scripts\\python.exe -B pettenklip\\check.py <runmap>
"""

import json
import math
import sys
import zipfile
from pathlib import Path

import cadquery as cq
import numpy as np
import trimesh
from shapely.geometry import LineString, Point, box
from shapely.ops import unary_union

BRIM, CAP_N, FRICTION, E = (2.5, 4.5), 0.981, 0.3, 3000    # mm, N, PLA on fabric (assumed), MPa
MAX_STRAIN, MIN_FACTOR = 0.005, 2
RAIL, MIN_LIFT, BED, PITCH = 30, 10, 240, 50
PUSH = 15    # N, a firm hand on the outermost clamp
# Assumed cap: brim 70 mm long and 30 g, crown 70 g; centre of mass from the brim edge.
CAP_COM = (42, -130)


def outline(mesh, height=None):
    """Cross-section parallel to the bed, by default halfway up the plate."""
    height = mesh.bounds[:, 2].mean() if height is None else height
    flat, _ = mesh.section([0, 0, 1], [0, 0, height]).to_2D(trimesh.transformations.translation_matrix([0, 0, -height]))
    return unary_union(flat.polygons_full)


def spans(shape, y):
    cut = shape.intersection(LineString([(-500, y), (500, y)]))
    return sorted((g.bounds[0], g.bounds[2]) for g in getattr(cut, "geoms", [cut]) if g.length > 0)


def bending(distance, thickness, width):
    """Deflection per N at the bump and the peak strain per N of a tapered cantilever."""
    step = distance[1] - distance[0]
    return (np.sum(distance ** 2 / (E * width * thickness ** 3 / 12)) * step,
            np.max(6 * distance / (E * width * thickness ** 2)))


def clamps(shape, width, count):
    """One dict per clamp. Finger and jaw alternate along the bar, finger first."""
    low = shape.bounds[1]
    levels = np.arange(low + .6, low + 80, .25)
    rows = []
    for y in levels:
        row = spans(shape, y)
        if len(row) != 2 * count:
            break
        rows.append(row)
    if len(rows) < 40:
        raise ValueError(f"geen {count} open klemmen")
    rows, levels = np.array(rows), levels[:len(rows)]
    found = []
    for i in range(count):
        finger, jaw = rows[:, 2 * i], rows[:, 2 * i + 1]
        gap = jaw[:, 0] - finger[:, 1]
        bump = int(np.argmin(np.where(levels < low + 15, gap, 99)))
        wall = jaw[bump, 0]
        stop = next(j for j in range(bump, len(levels)) if jaw[j, 0] < wall - 2)
        above = slice(bump, None)
        distance = levels[above] - levels[bump]
        soft, strain = bending(distance, (finger[:, 1] - finger[:, 0])[above], width)
        stiff, _ = bending(distance, np.minimum(jaw[:, 1] - wall, jaw[:, 1] - jaw[:, 0])[above], width)
        force = [(t - gap[bump]) / (soft + stiff) for t in BRIM]
        found.append(dict(x=wall, stop=levels[stop], grip=gap[bump], mouth=gap[0], pocket=gap[stop - 2], depth=levels[stop] - levels[bump],
                          force=force, strain=force[1] * strain, factor=2 * FRICTION * force[0] / CAP_N))
    return found


def rail(shape):
    """Hanging point of the rail and how far the clip must be lifted before it can leave."""
    top = shape.bounds[3]
    x = np.mean([p[0] for p in shape.exterior.coords if p[1] > top - .05])
    free = box(-300, -300, 500, 300).difference(shape.buffer(RAIL / 2))
    y = next((y for y in np.arange(top, top - 60, -.1) if free.contains(Point(x, y))), None)
    if y is None:
        raise ValueError("stang past niet in de haak")
    for lift in np.arange(1, 80, .5):
        reach = free.intersection(box(-300, y - lift, 500, y + .1))
        part = next(p for p in getattr(reach, "geoms", [reach]) if p.contains(Point(x, y)))
        if part.bounds[0] < -290 or part.bounds[2] > 490:
            return (x, y + RAIL / 2), lift
    raise ValueError("stang kan niet in de haak")


def bar(shape, width, found, hook_x):
    """Sag of the left end with five caps, and sag and strain when a hand pushes there."""
    middle = (found[0]["x"] + found[1]["x"]) / 2
    column = shape.intersection(LineString([(middle, -500), (middle, 500)]))
    inertia = width * column.length ** 3 / 12
    arms = [hook_x + RAIL / 2 - c["x"] for c in found if c["x"] < hook_x]
    far = max(arms)
    sag = sum(CAP_N * a ** 2 * (3 * far - a) for a in arms) / (6 * E * inertia)
    return column.length, sag, PUSH * far ** 3 / (3 * E * inertia), PUSH * far * column.length / 2 / inertia / E


def judge(shape, width, count):
    """Return (errors, clamps, rail) for one outline."""
    errors = []
    try:
        found = clamps(shape, width, count)
        hang = rail(shape) if count > 1 else None
    except (ValueError, StopIteration) as problem:
        return [str(problem)], [], None
    for i, c in enumerate(found, 1):
        errors += [f"klem {i}: {text}" for ok, text in (
            (c["strain"] <= MAX_STRAIN, f"rek {c['strain']:.2%}"), (c["factor"] >= MIN_FACTOR, f"gripfactor {c['factor']:.2f}"),
            (0 < c["grip"] < BRIM[0], "bobbel klemt niet"), (c["mouth"] > BRIM[1] + 1, "mond te smal"),
            (c["pocket"] > BRIM[1] + .3, "ruimte te smal")) if not ok]
    if any(abs(b["x"] - a["x"] - PITCH) > .5 for a, b in zip(found, found[1:])):
        errors.append(f"klemafstand niet {PITCH} mm")
    if hang and hang[1] < MIN_LIFT:
        errors.append("haak te ondiep")
    if max(shape.bounds[2] - shape.bounds[0], shape.bounds[3] - shape.bounds[1]) > BED:
        errors.append("te groot")
    return errors, found, hang


def check(run):
    good, reference = True, {}
    for name, count in (("pettenklip", 5), ("proefstuk", 1)):
        mesh = trimesh.load(run / f"{name}.stl")
        shape, width = outline(mesh), mesh.extents[2]
        errors, found, hang = judge(shape, width, count)
        solids = cq.importers.importStep(str(run / f"{name}.step")).solids().vals()
        if not mesh.is_watertight or mesh.body_count != 1 or len(solids) != 1 or not solids[0].isValid():
            errors.append("geen gesloten enkele vorm")
        elif abs(solids[0].Volume() / mesh.volume - 1) > .005:
            errors.append("STEP wijkt af van STL")
        project = run / f"{name}.3mf"
        settings = json.loads(zipfile.ZipFile(project).read("Metadata/project_settings.config"))
        if not np.allclose(trimesh.load(project, force="mesh").extents, mesh.extents, atol=.01):
            errors.append("3MF heeft andere maat")
        if settings["enable_support"] != "0" or settings["layer_height"] != "0.2":
            errors.append("3MF heeft verkeerde instellingen")
        print(f"{name}: {' x '.join(f'{v:.1f}' for v in mesh.extents)} mm", "FOUT: " + "; ".join(errors) if errors else "goed")
        good &= not errors
        if found:
            c = found[-1]
            print(f"  klem: opening {c['grip']:.2f}, mond {c['mouth']:.1f}, ruimte {c['pocket']:.1f}, diepte {c['depth']:.1f} mm; "
                  f"kracht {c['force'][0]:.1f} tot {c['force'][1]:.1f} N, rek {c['strain']:.2%}, gripfactor {c['factor']:.2f}")
            reference[name] = [c[k] for k in ("grip", "mouth", "pocket", "depth", "strain")]
        if hang:
            (x, y), lift = hang
            part = mesh.volume * 1.24e-6 * 9.81
            print(f"  stang {RAIL} mm past; eraf na {lift:.0f} mm optillen")
            for label, used in (("leeg", []), ("vol", found), ("alleen links", found[:1]), ("alleen rechts", found[-1:])):
                loads = [(part, *mesh.center_mass[:2])] + [(CAP_N, c["x"] - 2 + CAP_COM[0], c["stop"] + CAP_COM[1]) for c in used]
                total = sum(l[0] for l in loads)
                dx, dy = (sum(l[0] * l[i] for l in loads) / total for i in (1, 2))
                print(f"  scheefstand {label}: {math.degrees(math.atan2(dx - x, y - dy)):+.1f} graden (plus = rechts omlaag)")
            height, sag, pushed, strain = bar(shape, width, found, x)
            print(f"  balk {height:.1f} mm hoog: zakt {sag:.1f} mm met vijf petten; bij {PUSH} N op de buitenste klem {pushed:.1f} mm, rek {strain:.2%}")
            middle = found[2]
            wrong = shape.union(box(middle["x"] - 6, middle["stop"] - 30, middle["x"] + 1, middle["stop"]))
            reasons = judge(wrong, width, count)[0]
            rejected = bool(reasons)
            print("  foute vorm met dichte middelste klem:", f"afgekeurd, goed ({reasons[0]})" if rejected else "NIET afgekeurd, FOUT")
            good &= rejected
    if len(reference) == 2 and not np.allclose(*reference.values(), atol=.03):
        print("FOUT: klem van het proefstuk is anders")
        good = False
    return good


if __name__ == "__main__":
    sys.exit(0 if check(Path(sys.argv[1])) else 1)