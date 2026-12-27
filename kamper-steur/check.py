"""Acceptance check for the Kampen sturgeon, based on PROJECT.md and not on steur.py.

Usage: python check.py <folder with Kamper-Steur.step, .stl and -CC2.3mf>
"""

import json
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree

import cadquery as cq
import numpy as np
import trimesh

LENGTH = 120.0
HINGE_X = (40, 64, 85)
MIN_GAP = 0.35
SWING = 30
TOUCH = 0.01  # mm3; below this an overlap is numerical noise


def overlap(a, b):
    return a.intersect(b).Volume()


def turned(solid, x, angle):
    return solid.rotate(cq.Vector(x, 0, 0), cq.Vector(x, 0, 1), angle)


def posed(links, angles):
    """Turn every link behind a hinge, starting at the tail."""
    links = list(links)
    for i in reversed(range(len(HINGE_X))):
        links[i + 1:] = [turned(link, HINGE_X[i], angles[i]) for link in links[i + 1:]]
    return links


def worst_overlap(links):
    return max(overlap(a, b) for i, a in enumerate(links) for b in links[i + 1:])


def read_project(path):
    ns = {"m": "http://schemas.microsoft.com/3dmanufacturing/core/2015/02"}
    with zipfile.ZipFile(path) as archive:
        objects = [n for n in archive.namelist() if n.startswith("3D/Objects/")]
        assert len(objects) == 1, "3MF moet precies een mesh bevatten"
        root = ElementTree.fromstring(archive.read(objects[0]))
        model = ElementTree.fromstring(archive.read("3D/3dmodel.model"))
        settings = json.loads(archive.read("Metadata/project_settings.config"))
    assert root.get("unit") == "millimeter"
    vertices = np.array([[float(v.get(k)) for k in "xyz"] for v in root.iterfind(".//m:vertex", ns)])
    faces = [[int(t.get(k)) for k in ("v1", "v2", "v3")] for t in root.iterfind(".//m:triangle", ns)]
    placement = [float(v) for v in model.find("m:build/m:item", ns).get("transform").split()]
    return trimesh.Trimesh(vertices @ np.reshape(placement[:9], (3, 3)) + placement[9:], faces), settings


def check(folder):
    folder = Path(folder)
    results = []

    def report(name, ok, measured):
        results.append(bool(ok))
        print(f"{'OK  ' if ok else 'FOUT'} {name}: {measured}")

    solids = cq.importers.importStep(str(folder / "Kamper-Steur.step")).solids().vals()
    report("STEP bevat 6 geldige solids", len(solids) == 6 and all(s.isValid() for s in solids), len(solids))
    if len(solids) != 6:
        return False
    # The bell and lid lie beside the fish; the links follow from snout to tail.
    links = sorted((s for s in solids if s.BoundingBox().ymax > 0), key=lambda s: s.BoundingBox().xmin)
    loose = sorted((s for s in solids if s.BoundingBox().ymax <= 0), key=lambda s: -s.BoundingBox().zmax)
    report("4 schakels, klokje en dekseltje", len(links) == 4 and len(loose) == 2, f"{len(links)} + {len(loose)}")
    if len(links) != 4:
        return False
    low, high = links[0].BoundingBox().xmin, links[-1].BoundingBox().xmax
    report("Lengte", abs(high - low - LENGTH) <= 0.2, f"{high - low:.2f} mm")
    report("Alle delen op het bed", all(abs(s.BoundingBox().zmin) < 0.001 for s in solids),
           [round(abs(s.BoundingBox().zmin), 3) for s in solids])

    gaps = [a.distance(b) for a, b in zip(links, links[1:])]
    report("Speling per scharnier", min(gaps) >= MIN_GAP, " / ".join(f"{g:.2f}" for g in gaps) + " mm")

    for i in range(3):
        worst = max(worst_overlap(posed(links, [a if j == i else 0 for j in range(3)]))
                    for a in range(-SWING, SWING + 1, 10))
        report(f"Scharnier {i + 1} draait {SWING} graden beide kanten op", worst < TOUCH, f"overlap {worst:.3f} mm3")
    combined = [[a * k for k in signs] for signs in ((1, 1, 1), (1, -1, 1)) for a in range(-SWING, SWING + 1, 10)]
    worst = max(worst_overlap(posed(links, angles)) for angles in combined)
    report("Alle scharnieren samen, C- en S-bocht", worst < TOUCH, f"overlap {worst:.3f} mm3")

    for i in range(3):
        held = [overlap(links[i], links[i + 1].translate(cq.Vector(*(2 * d for d in direction))))
                for direction in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))]
        report(f"Scharnier {i + 1} houdt in zes richtingen", min(held) > 0.5, f"minste overlap {min(held):.1f} mm3")

    bell, lid = loose
    box = bell.BoundingBox()
    cx, cy = (box.xmin + box.xmax) / 2, (box.ymin + box.ymax) / 2
    lid_box = lid.BoundingBox()
    # Assembled: flange (1.2 mm) below the mouth, plug inside.
    closed = lid.translate(cq.Vector(cx - (lid_box.xmin + lid_box.xmax) / 2, cy - (lid_box.ymin + lid_box.ymax) / 2, -1.2))
    report("Dekseltje past in klokje", overlap(bell, closed) < TOUCH, f"overlap {overlap(bell, closed):.3f} mm3")
    shifted = closed.translate(cq.Vector(0.2, 0, 0))
    report("Dekseltje zit niet te los", overlap(bell, shifted) > TOUCH, f"overlap bij 0,2 mm verschuiven {overlap(bell, shifted):.3f} mm3")

    def ball(x, y, z):
        return cq.Solid.makeSphere(1.5, cq.Vector(0, 0, 0), angleDegrees1=-90).translate(cq.Vector(cx + x, cy + y, z))

    balls = [ball(3.4 * np.cos(a), 3.4 * np.sin(a), 3.8) for a in np.radians(range(0, 360, 60))]
    clash = max(max(overlap(b, bell), overlap(b, closed)) for b in balls)
    report("Zes kogels van 3 mm passen naast elkaar", clash < TOUCH, f"overlap {clash:.3f} mm3")

    def rod(diameter, angle):
        direction = cq.Vector(np.cos(np.radians(angle)), np.sin(np.radians(angle)), 0)
        return cq.Solid.makeCylinder(diameter / 2, 9, cq.Vector(cx, cy, 5), direction)

    angles = range(0, 360, 5)
    open_at = [a for a in angles if overlap(rod(1.0, a), bell) < TOUCH]
    leaks = [a for a in angles if overlap(rod(1.5, a), bell) < TOUCH]
    report("Klankspleten open, vulling blijft binnen", len(open_at) >= 4 and not leaks, f"open bij {open_at} graden")

    mesh = trimesh.load(folder / "Kamper-Steur.stl")
    parts = mesh.split(only_watertight=False)
    volume = sum(s.Volume() for s in solids)
    report("STL bestaat uit 6 gesloten delen", len(parts) == 6 and all(p.is_watertight for p in parts)
           and abs(mesh.volume / volume - 1) < 0.002, f"{len(parts)} delen, {mesh.volume:.0f} tegen {volume:.0f} mm3")
    # Flat undersides above the bed would need support; short bridges are allowed for in the limit.
    under = (mesh.face_normals[:, 2] < -np.cos(np.radians(40))) & (mesh.triangles[:, :, 2].min(axis=1) > 0.01)
    area = mesh.area_faces[under].sum()
    report("Weinig vlakke overhang", area < 40, f"{area:.1f} mm2")

    placed, settings = read_project(folder / "Kamper-Steur-CC2.3mf")
    report("3MF-mesh gelijk aan STL en op het bed", len(placed.faces) == len(mesh.faces)
           and np.allclose(placed.extents, mesh.extents, atol=0.001) and abs(placed.volume - mesh.volume) < 1
           and abs(placed.bounds[0][2]) < 0.001 and (placed.bounds[0][:2] > 0).all()
           and (placed.bounds[1][:2] < 256).all(), placed.bounds.round(2).tolist())
    used = (settings["printer_settings_id"], settings["nozzle_diameter"][0], settings["layer_height"],
            settings["enable_support"])
    report("3MF-instellingen", "Centauri Carbon 2" in used[0] and used[1:] == ("0.4", "0.2", "0"), used)

    print(f"{sum(results)}/{len(results)} controles geslaagd")
    return all(results)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    sys.exit(0 if check(sys.argv[1]) else 1)
