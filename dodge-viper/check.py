"""Acceptance check for a Dodge Viper build, based on PROJECT.md and not on viper.py.

Usage: python check.py <folder with Dodge-Viper.step, .stl and -CC2.3mf>
The first version in referentie/ is the reference for size and detail depth.
"""

import json
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree

import cadquery as cq
import numpy as np
import trimesh

REFERENCE = Path(__file__).resolve().parent / "referentie"
SIZE = (92.0, 39.0, 23.0)
SIZE_TOLERANCE = 0.05

# name: (ray origin, ray direction, minimum depth, maximum depth) in mm, against the reference.
DETAILS = {
    "streep motorkap": ((-20, 2.5, 40), (0, 0, -1), 0.35, 0.6),
    "streep dak": ((8, 2.5, 40), (0, 0, -1), 0.35, 0.6),
    "streep achterklep": ((40, 2.5, 40), (0, 0, -1), 0.35, 0.6),
    "voorruit": ((-6, 5, 40), (0, 0, -1), 0.35, 0.7),
    "achterruit": ((24, 5, 40), (0, 0, -1), 0.35, 0.7),
    "zijruit": ((5, 40, 17.5), (0, -1, 0), 0.35, 0.7),
    "achterste zijruit": ((17, 40, 17), (0, -1, 0), 0.35, 0.7),
    "zijventilatie": ((-15, 40, 7.5), (0, -1, 0), 1.0, 1.5),
    "deurnaad": ((-7.7, 40, 6), (0, -1, 0), 0.3, 0.6),
    "grille": ((-80, 3, 2.5), (1, 0, 0), 1.0, 1.5),
    "achterlicht": ((80, 9.5, 8), (-1, 0, 0), 0.6, 1.0),
    "kentekenvlak": ((80, 1, 4), (-1, 0, 0), 0.4, 0.8),
}


def first_hit(mesh, origin, direction):
    """Distance along the ray to the nearest triangle (Moller-Trumbore)."""
    direction = np.asarray(direction, float)
    a, b, c = (mesh.triangles[:, i] for i in range(3))
    e1, e2 = b - a, c - a
    p = np.cross(direction, e2)
    det = np.einsum("ij,ij->i", e1, p)
    ok = np.abs(det) > 1e-12
    inv = np.divide(1.0, det, out=np.zeros_like(det), where=ok)
    t = np.asarray(origin, float) - a
    u = np.einsum("ij,ij->i", t, p) * inv
    q = np.cross(t, e1)
    v = (q @ direction) * inv
    distance = np.einsum("ij,ij->i", e2, q) * inv
    hits = distance[ok & (u >= -1e-9) & (v >= -1e-9) & (u + v <= 1 + 1e-9) & (distance > 0)]
    return hits.min() if hits.size else np.inf


def read_project_mesh(path):
    """Return the placed mesh and the slicer settings of a project 3MF."""
    ns = {"m": "http://schemas.microsoft.com/3dmanufacturing/core/2015/02"}
    with zipfile.ZipFile(path) as archive:
        objects = [n for n in archive.namelist() if n.startswith("3D/Objects/")]
        assert len(objects) == 1, "3MF moet precies een mesh bevatten"
        mesh = ElementTree.fromstring(archive.read(objects[0]))
        model = ElementTree.fromstring(archive.read("3D/3dmodel.model"))
        settings = json.loads(archive.read("Metadata/project_settings.config"))
    assert mesh.get("unit") == "millimeter"
    vertices = [[float(v.get(k)) for k in "xyz"] for v in mesh.iterfind(".//m:vertex", ns)]
    faces = [[int(t.get(k)) for k in ("v1", "v2", "v3")] for t in mesh.iterfind(".//m:triangle", ns)]
    placement = [float(v) for v in model.find("m:build/m:item", ns).get("transform").split()]
    vertices = np.asarray(vertices) @ np.reshape(placement[:9], (3, 3)) + placement[9:]
    return trimesh.Trimesh(vertices, faces), settings


def check(folder):
    folder = Path(folder)
    results = []

    def report(name, ok, measured):
        results.append(bool(ok))
        print(f"{'OK  ' if ok else 'FOUT'} {name}: {measured}")

    solid = cq.importers.importStep(str(folder / "Dodge-Viper.step")).val()
    box = solid.BoundingBox()
    size = (box.xlen, box.ylen, box.zlen)
    report("STEP is een geldige solid", solid.isValid() and len(solid.Solids()) == 1,
           f"{len(solid.Solids())} solid(s)")
    report("STEP buitenmaten", np.allclose(size, SIZE, atol=SIZE_TOLERANCE), np.round(size, 3))

    mesh = trimesh.load(folder / "Dodge-Viper.stl")
    parts = len(mesh.split(only_watertight=False))
    report("STL is gesloten en uit een deel", mesh.is_watertight and mesh.is_winding_consistent and parts == 1,
           f"{len(mesh.faces)} driehoeken, {parts} deel/delen")
    report("STL buitenmaten", np.allclose(mesh.extents, SIZE, atol=SIZE_TOLERANCE), mesh.extents.round(3))
    deviation = abs(mesh.volume / solid.Volume() - 1)
    report("STL-volume gelijk aan STEP", deviation < 0.001, f"{mesh.volume:.1f} mm3, afwijking {deviation:.4%}")

    reference = trimesh.load(REFERENCE / "Dodge-Viper.stl")

    def bed_area(m):
        return m.area_faces[(np.abs(m.triangles[:, :, 2]) < 0.001).all(axis=1)].sum()

    report("Bedcontact niet kleiner dan referentie", bed_area(mesh) >= bed_area(reference) - 1,
           f"{bed_area(mesh):.0f} mm2 tegen {bed_area(reference):.0f} mm2")

    for name, (origin, direction, low, high) in DETAILS.items():
        sides = [1, -1] if origin[1] else [1]
        depths = []
        for side in sides:
            o = (origin[0], origin[1] * side, origin[2])
            d = (direction[0], direction[1] * side, direction[2])
            depths.append(first_hit(mesh, o, d) - first_hit(reference, o, d))
        report(f"Diepte {name}", all(low <= v <= high for v in depths),
               " / ".join(f"{v:.2f}" for v in depths) + " mm")

    placed, settings = read_project_mesh(folder / "Dodge-Viper-CC2.3mf")
    report("3MF-mesh gelijk aan STL", placed.is_watertight and len(placed.faces) == len(mesh.faces)
           and np.allclose(placed.extents, mesh.extents, atol=0.001)
           and abs(placed.volume - mesh.volume) < 1, f"{len(placed.faces)} driehoeken, {placed.extents.round(3)}")
    report("3MF staat op het bed", abs(placed.bounds[0][2]) < 0.001
           and (placed.bounds[0][:2] > 0).all() and (placed.bounds[1][:2] < 256).all(), placed.bounds.round(2).tolist())
    used = (settings["printer_settings_id"], settings["nozzle_diameter"][0], settings["layer_height"],
            settings["wall_loops"], settings["sparse_infill_density"], settings["enable_support"])
    report("3MF-instellingen", "Centauri Carbon 2" in used[0] and used[1:] == ("0.4", "0.2", "3", "12%", "0"), used)

    print(f"{sum(results)}/{len(results)} controles geslaagd")
    return all(results)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    sys.exit(0 if check(sys.argv[1]) else 1)
