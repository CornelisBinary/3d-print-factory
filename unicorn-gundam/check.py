"""Acceptance check for a Unicorn Gundam build, based on PROJECT.md and not on unicorn.py.

Usage: python check.py <folder with Unicorn-Gundam.step, .stl and -CC2.3mf>
The first version in referentie/ is the reference for bed contact, volume and the V-fin.
"""

import json
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree

import cadquery as cq
import numpy as np
import trimesh
from scipy.spatial import cKDTree

REFERENCE = Path(__file__).resolve().parent / "referentie"
NAME = "Unicorn-Gundam"

LOW_CORNER = (-52.4, -22.7, 0.0)
HIGH_CORNER = (52.4, 23.4, 103.4)
BOUNDS_TOLERANCE = 0.05
SIZE = (104.8, 46.1, 103.4)
SIZE_TOLERANCE = 0.05
MESH_VOLUME_TOLERANCE = 0.0001
BED_TOLERANCE = 1.0  # mm2
MAX_VOLUME_CHANGE = 0.05
BED = 256.0
FLAT = 0.001  # mm; coordinates closer than this count as equal

OPENING_THRESHOLD = 0.5
SCAN_STEP = 0.05

# name: (view, point in detail, points beside it, depth range, opening axis, opening range) in mm.
# Points are (X, Z) for voor and achter, and (Y, Z) for zij.
DETAILS = {
    "Borstsleuf onder": ("voor", (16, 43.93), [(16, 42.53), (16, 45.4)], (1.3, 1.8), "h", (1.2, 1.6)),
    "Borstsleuf midden": ("voor", (16, 47.03), [(16, 45.5), (16, 48.5)], (1.3, 1.8), "h", (1.2, 1.6)),
    "Borstsleuf boven": ("voor", (16, 50.13), [(16, 48.6), (16, 51.6)], (1.3, 1.8), "h", (1.2, 1.6)),
    "Naad borstplaat": ("voor", (24.7, 47), [(23.2, 47), (26.2, 47)], (0.8, 1.3), "b", (0.8, 1.3)),
    "V-groef cockpit": ("voor", (3, 49.02), [(3, 47.2), (3, 50.8)], (1.3, 1.8), "h", (1.0, 1.6)),
    "Oog, spleet onder wenkbrauw": ("voor", (6, 74.45), [(6, 72.9)], (1.5, 3.0), "h", (0.8, 1.6)),
    "Oog, spleet boven wang": ("voor", (5, 70.9), [(5, 72.4)], (1.5, 3.0), "h", (1.0, 2.0)),
    "Maskersleuf boven": ("voor", (3.4, 67.97), [(3.4, 67.05), (3.4, 68.9)], (1.3, 1.9), "h", (0.95, 1.3)),
    "Maskersleuf onder": ("voor", (3.4, 65.65), [(3.4, 64.9), (3.4, 66.5)], (1.3, 1.9), "h", (0.95, 1.3)),
    "Schoudersleuf": ("voor", (38, 50.3), [(38, 48.9), (38, 51.7)], (1.3, 1.8), "h", (1.2, 1.6)),
    "Schouderring": ("voor", (40, 58.1), [(40, 57.3)], (0.8, 1.6), None, None),
    "Schouderzijsleuf onder": ("zij", (0, 49.3), [(0, 47.9), (0, 50.7)], (1.3, 1.8), "h", (1.2, 1.6)),
    "Schouderzijsleuf boven": ("zij", (0, 52.3), [(0, 50.9), (0, 53.7)], (1.3, 1.8), "h", (1.2, 1.6)),
    "Oorvak": ("zij", (2, 74), [(-2.4, 74), (6, 74)], (0.8, 1.3), "h", (6, 9)),
    "Taillegroef achter": ("achter", (0, 24.5), [(0, 23.7)], (0.5, 1.3), None, None),
    "Taillegroef zij": ("zij", (0, 24.5), [(0, 23.7)], (0.4, 1.3), None, None),
    "Ruglijn": ("achter", (9.5, 31), [(8.3, 31), (10.7, 31)], (0.8, 1.3), "b", (0.8, 1.3)),
    "Helmring achter": ("achter", (4.5, 72.7), [(4.5, 71.9)], (0.7, 1.3), None, None),
    "Helmlijn achter": ("achter", (6.9, 79), [(5.7, 79), (8.1, 79)], (0.8, 1.3), "b", (0.8, 1.3)),
    "Rugzaksleuf onder": ("achter", (0, 45.1), [(0, 43.7), (0, 46.7)], (1.3, 1.8), "h", (1.2, 1.6)),
    "Rugzaksleuf midden": ("achter", (0, 48.3), [(0, 46.9), (0, 49.9)], (1.3, 1.8), "h", (1.2, 1.6)),
    "Rugzaksleuf boven": ("achter", (0, 51.5), [(0, 50.1), (0, 53.1)], (1.3, 1.8), "h", (1.2, 1.6)),
    "Stuwergroef": ("achter", (17, 51.9), [(17, 51.1)], (0.8, 1.6), None, None),
}

FIN_X = 9.0
FIN_HEIGHTS = (90, 96, 102)
FIN_AREA_TOLERANCE = 0.001  # mm2; STL stores 32-bit coordinates, so equal fins differ by about 0.0001
TIP_HEIGHT = 103.0
TIP_WIDTH = 1.2
TIP_THICKNESS = 3.0

PROJECT_SETTINGS = {
    "printer_settings_id": lambda v: "Centauri Carbon 2" in v,
    "nozzle_diameter": lambda v: v[0] == "0.4",
    "layer_height": lambda v: v == "0.16",
    "wall_loops": lambda v: v == "3",
    "sparse_infill_density": lambda v: v == "12%",
    "sparse_infill_pattern": lambda v: v == "gyroid",
    "enable_support": lambda v: v == "1",
    "support_type": lambda v: v == "tree(auto)",
    "filament_type": lambda v: v[0] == "PLA",
    "filament_settings_id": lambda v: v[0].startswith("Generic PLA"),
}


class MeasurementError(Exception):
    """The files do not allow this measurement, so the criterion is not met."""


def ray_triangles(mesh):
    """Corner and edge vectors per triangle, computed once for all rays."""
    a, b, c = (mesh.triangles[:, i] for i in range(3))
    return a, b - a, c - a


def first_hit(triangles, origin, direction):
    """Distance along the ray to the nearest triangle (Moller-Trumbore)."""
    direction = np.asarray(direction, float)
    a, e1, e2 = triangles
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
    if not hits.size:
        raise MeasurementError(f"straal vanaf {tuple(round(float(x), 2) for x in origin)} mist het model")
    return hits.min()


def view_ray(view, side, point):
    """Return origin and direction; side -1 is the mirrored measurement."""
    across, z = point
    if view == "zij":
        return (80 * side, across, z), (-side, 0, 0)
    if view == "voor":
        return (across * side, -60, z), (0, 1, 0)
    return (across * side, 60, z), (0, -1, 0)


def measure_detail(triangles, side, view, inside, beside, axis, widest):
    """Return depth and opening; the opening is None without an axis."""
    def distance(point):
        return first_hit(triangles, *view_ray(view, side, point))

    surface = np.mean([distance(p) for p in beside])
    depth = distance(inside) - surface
    if axis is None:
        return depth, None
    if depth < OPENING_THRESHOLD:
        return depth, 0.0
    step = np.array((0, SCAN_STEP) if axis == "h" else (SCAN_STEP, 0))
    opening = 0.0
    for way in (1, -1):
        count = 1
        # Past the widest allowed opening the detail is rejected anyway, so the scan can stop there.
        while count * SCAN_STEP <= widest + 1 and distance(inside + way * count * step) - surface >= OPENING_THRESHOLD:
            count += 1
        opening += (count - 0.5) * SCAN_STEP
    return depth, opening


def bed_area(mesh):
    return mesh.area_faces[(np.abs(mesh.triangles[:, :, 2]) < FLAT).all(axis=1)].sum()


def fin_outline(mesh, side, height):
    """Outline segments (X, Y) of a horizontal section and the outward X direction of each; side -1 is mirrored."""
    segments, faces = trimesh.intersections.mesh_plane(mesh, (0, 0, 1), (0, 0, height), return_faces=True)
    return segments[:, :, :2] * (side, 1), np.sign(mesh.face_normals[faces, 0]) * side


def fin_area(mesh, side, height):
    """Section area at |X| > 9 and Y < 0, as the integral over Y of the width beyond |X| = 9."""
    area = 0.0
    for ((x0, y0), (x1, y1)), outward in zip(*fin_outline(mesh, side, height)):
        if y0 == y1:
            continue
        cuts = [0.0, 1.0]
        cuts += [s for s in (y0 / (y0 - y1), (FIN_X - x0) / (x1 - x0) if x0 != x1 else 0.0) if 0 < s < 1]
        cuts.sort()
        for start, end in zip(cuts, cuts[1:]):
            middle = (start + end) / 2
            if y0 + middle * (y1 - y0) < 0:
                width = max(x0 + middle * (x1 - x0) - FIN_X, 0)
                area += outward * width * abs(y1 - y0) * (end - start)
    if area <= 0:
        raise MeasurementError(f"lege doorsnede op Z = {height}, kant X {'+' if side > 0 else '-'}")
    return area


def tip_size(mesh, side):
    points = fin_outline(mesh, side, TIP_HEIGHT)[0].reshape(-1, 2)
    points = points[(points[:, 0] > FIN_X) & (points[:, 1] < 0)]
    if not len(points):
        raise MeasurementError(f"lege doorsnede op Z = {TIP_HEIGHT:g}, kant X {'+' if side > 0 else '-'}")
    return np.ptp(points, axis=0)


def read_step(path):
    shapes = cq.importers.importStep(str(path)).vals()
    solids = [s for shape in shapes for s in shape.Solids()]
    if not solids:
        raise MeasurementError("STEP bevat geen solid")
    loose = sum(len(s.Faces()) for s in shapes) - sum(len(s.Faces()) for s in solids)
    return solids, loose


def read_stl(path):
    mesh = trimesh.load(path, file_type="stl", force="mesh")
    if not len(mesh.faces):
        raise MeasurementError("STL bevat geen driehoeken")
    return mesh


def transform(text):
    values = [float(v) for v in (text or "1 0 0 0 1 0 0 0 1 0 0 0").split()]
    return np.reshape(values[:9], (3, 3)), np.array(values[9:])


def one(found, what):
    found = list(found)
    if len(found) != 1:
        raise MeasurementError(f"3MF bevat {len(found)} keer {what}, verwacht 1")
    return found[0]


def read_project(path):
    """Return the placed mesh, the project settings and the per-object settings of a project 3MF."""
    ns = {"m": "http://schemas.microsoft.com/3dmanufacturing/core/2015/02"}
    with zipfile.ZipFile(path) as archive:
        source = one((n for n in archive.namelist() if n.startswith("3D/Objects/")), "een meshbestand")
        root = ElementTree.fromstring(archive.read(source))
        model = ElementTree.fromstring(archive.read("3D/3dmodel.model"))
        settings = json.loads(archive.read("Metadata/project_settings.config"))
        objects = ElementTree.fromstring(archive.read("Metadata/model_settings.config"))
    if {root.get("unit"), model.get("unit")} != {"millimeter"}:
        raise MeasurementError("3MF is niet in millimeters")
    mesh = one(root.iterfind(".//m:mesh", ns), "een mesh")
    vertices = np.array([[float(v.get(k)) for k in "xyz"] for v in mesh.iterfind(".//m:vertex", ns)])
    faces = [[int(t.get(k)) for k in ("v1", "v2", "v3")] for t in mesh.iterfind(".//m:triangle", ns)]
    placements = (one(model.iterfind(".//m:component", ns), "een component"),
                  one(model.iterfind("m:build/m:item", ns), "een geplaatst object"))
    for element in placements:
        rotation, shift = transform(element.get("transform"))
        vertices = vertices @ rotation + shift
    return trimesh.Trimesh(vertices, faces), settings, objects


def mesh_difference(mesh, other):
    """Largest distance between matching triangle centres, after moving both to the origin."""
    a, b = (m.triangles_center - m.bounds[0] for m in (mesh, other))
    return max(cKDTree(a).query(b)[0].max(), cKDTree(b).query(a)[0].max())


def report_bounds(report, name, low, high):
    report(f"{name} grenzen", np.allclose([low, high], [LOW_CORNER, HIGH_CORNER], rtol=0, atol=BOUNDS_TOLERANCE),
           f"X {low[0]:.2f} tot {high[0]:.2f}, Y {low[1]:.2f} tot {high[1]:.2f}, Z {low[2]:.2f} tot {high[2]:.2f}")


def check_step(report, step):
    solids, loose = step
    report("STEP is een geldige solid", len(solids) == 1 and not loose and solids[0].isValid(),
           f"{len(solids)} solid(s), {loose} losse vlakken, geldig: {all(s.isValid() for s in solids)}")
    box = cq.Compound.makeCompound(solids).BoundingBox()
    low, high = (box.xmin, box.ymin, box.zmin), (box.xmax, box.ymax, box.zmax)
    size = np.subtract(high, low)
    report("STEP buitenmaten", np.allclose(size, SIZE, rtol=0, atol=SIZE_TOLERANCE), size.round(3))
    report_bounds(report, "STEP", low, high)


def check_volume(report, step, reference_step):
    volume, reference = (sum(s.Volume() for s in part[0]) for part in (step, reference_step))
    report("Volume tegen referentie", abs(volume / reference - 1) <= MAX_VOLUME_CHANGE,
           f"{volume:.0f} mm3 tegen {reference:.0f} mm3 ({volume / reference - 1:+.2%})")


def check_mesh(report, mesh):
    parts = len(mesh.split(only_watertight=False))
    report("STL is gesloten en uit een deel", mesh.is_watertight and mesh.is_winding_consistent and parts == 1,
           f"{len(mesh.faces)} driehoeken, {parts} deel/delen, gesloten: {mesh.is_watertight}")
    report_bounds(report, "STL", *mesh.bounds)


def check_mesh_volume(report, mesh, step):
    volume = sum(s.Volume() for s in step[0])
    deviation = abs(mesh.volume / volume - 1)
    report("STL-volume gelijk aan STEP", deviation < MESH_VOLUME_TOLERANCE,
           f"{mesh.volume:.1f} mm3, afwijking {deviation:.4%}")


def check_bed(report, mesh, reference_mesh):
    area, reference = bed_area(mesh), bed_area(reference_mesh)
    report("Bedcontact niet kleiner dan referentie", area >= reference - BED_TOLERANCE,
           f"{area:.0f} mm2 tegen {reference:.0f} mm2")


def check_details(report, mesh):
    triangles = ray_triangles(mesh)
    for name, (view, inside, beside, depth_range, axis, opening_range) in DETAILS.items():
        sides = (1, -1) if view == "zij" or inside[0] else (1,)
        ok, measured = True, []
        for side in sides:
            try:
                depth, opening = measure_detail(triangles, side, view, inside, beside, axis, opening_range and opening_range[1])
            except MeasurementError as error:
                ok = False
                measured.append(f"niet te meten, {error}")
                continue
            ok &= depth_range[0] <= depth <= depth_range[1]
            text = f"diepte {depth:.2f}"
            if axis:
                ok &= opening_range[0] <= opening <= opening_range[1]
                text += f" {axis} {opening:.2f}"
            measured.append(text)
        wanted = f"diepte {depth_range[0]}-{depth_range[1]}"
        if axis:
            wanted += f" {axis} {opening_range[0]}-{opening_range[1]}"
        report(f"Detail {name}", ok, " / ".join(measured) + f" mm (eis {wanted})")


def check_fin(report, mesh, reference_mesh):
    for height in FIN_HEIGHTS:
        try:
            pairs = [(fin_area(mesh, side, height), fin_area(reference_mesh, side, height)) for side in (1, -1)]
        except MeasurementError as error:
            report(f"V-vin doorsnede Z = {height}", False, f"niet te meten, {error}")
            continue
        report(f"V-vin doorsnede Z = {height}", all(a >= b - FIN_AREA_TOLERANCE for a, b in pairs),
               " / ".join(f"{a:.2f} tegen {b:.2f}" for a, b in pairs) + " mm2")


def check_tip(report, mesh):
    sizes = [tip_size(mesh, side) for side in (1, -1)]
    report("V-vin stompe punt", all(x >= TIP_WIDTH and y >= TIP_THICKNESS for x, y in sizes),
           " / ".join(f"{x:.2f} x {y:.2f}" for x, y in sizes)
           + f" mm op Z = {TIP_HEIGHT:g} (eis {TIP_WIDTH} x {TIP_THICKNESS})")


def check_project_mesh(report, project, mesh):
    placed = project[0]
    difference = mesh_difference(mesh, placed)
    report("3MF-mesh gelijk aan STL", placed.is_watertight and len(placed.faces) == len(mesh.faces)
           and difference < FLAT and abs(placed.volume - mesh.volume) < 1,
           f"{len(placed.faces)} driehoeken, {placed.extents.round(3)}, grootste afwijking {difference:.4f} mm")


def check_placement(report, project):
    low, high = project[0].bounds
    report("3MF staat op het bed", abs(low[2]) < FLAT, f"onderkant Z = {low[2]:.4f}")
    report("3MF binnen het bed", (low[:2] > 0).all() and (high[:2] < BED).all(),
           f"X {low[0]:.1f} tot {high[0]:.1f}, Y {low[1]:.1f} tot {high[1]:.1f}")


def check_settings(report, project):
    settings, objects = project[1:]
    for key, accepts in PROJECT_SETTINGS.items():
        value = settings.get(key)
        report(f"3MF-instelling {key}", bool(value) and accepts(value), value[0] if isinstance(value, list) and value else value)

    found = objects.findall("object")
    parts = [p for o in found for p in o.findall("part")]
    extruders = [m.get("value") for m in objects.iter("metadata") if m.get("key") == "extruder"]
    report("3MF heeft een object op extruder 1", len(found) == len(parts) == 1
           and parts[0].get("subtype") == "normal_part" and set(extruders) == {"1"},
           f"{len(found)} object(en), {len(parts)} deel/delen, extruder {', '.join(extruders) or 'onbekend'}")


def check(folder):
    folder = Path(folder)
    results = []

    def report(name, ok, measured):
        results.append(bool(ok))
        print(f"{'OK  ' if ok else 'FOUT'} {name}: {measured}")

    # Everything is caught on purpose: an unreadable file is a rejection, and the other checks still run.
    def load(name, reader, path):
        try:
            return reader(path)
        except Exception as error:
            report(f"{name} inlezen", False, f"{type(error).__name__}: {error}")
            return None

    def run(name, action, *inputs):
        if any(i is None for i in inputs):
            report(name, False, "niet gemeten, een benodigd bestand is niet ingelezen")
            return
        try:
            action(report, *inputs)
        except Exception as error:
            report(name, False, f"niet te meten, {type(error).__name__}: {error}")

    step = load("STEP", read_step, folder / f"{NAME}.step")
    mesh = load("STL", read_stl, folder / f"{NAME}.stl")
    project = load("3MF", read_project, folder / f"{NAME}-CC2.3mf")
    reference_step = load("Referentie-STEP", read_step, REFERENCE / f"{NAME}.step")
    reference_mesh = load("Referentie-STL", read_stl, REFERENCE / f"{NAME}.stl")

    run("CAD-geometrie", check_step, step)
    run("Volume tegen referentie", check_volume, step, reference_step)
    run("Printmesh", check_mesh, mesh)
    run("STL-volume gelijk aan STEP", check_mesh_volume, mesh, step)
    run("Bedcontact niet kleiner dan referentie", check_bed, mesh, reference_mesh)
    run("Details", check_details, mesh)
    run("V-vin doorsnede", check_fin, mesh, reference_mesh)
    run("V-vin stompe punt", check_tip, mesh)
    run("3MF-mesh gelijk aan STL", check_project_mesh, project, mesh)
    run("3MF-plaatsing", check_placement, project)
    run("3MF-instellingen", check_settings, project)

    print(f"{sum(results)}/{len(results)} controles geslaagd")
    return all(results)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    sys.exit(0 if check(sys.argv[1]) else 1)
