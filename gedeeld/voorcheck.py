"""Quick check of one exported STL before slicing. All requirements are arguments; there are no project sizes here.

    .venv\\Scripts\\python.exe -B gedeeld\\voorcheck.py vorm.stl --z 61:63 [--x laag:hoog] [--y laag:hoog]
        [--contact mm2] [--wand mm] [--step vorm.step] [--project vorm.3mf --profiel FLAT_STRONG]
    .venv\\Scripts\\python.exe -B gedeeld\\voorcheck.py --zelftest

A limit may be left out (39.5:). Exit code 0 is approved, 1 is rejected. Measuring errors: guides/CONTROLEREN.md.
"""

import argparse
import json
import sys
import tempfile
import time
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

import numpy as np
import trimesh

import instellingen
from instellingen import BED, MAX_SETTINGS, NOZZLE, STL_DELIVERY, PrintProfile

FACET = STL_DELIVERY.tolerance   # a facet lies at most this far from the CAD surface
SIZE_ERROR = 2 * FACET           # a size has two surfaces
AREA_ERROR = 0.01
VOLUME_ERROR = 0.005
ON_BED = 0.02
SAME_MESH = 0.02
RAYS_PER_MM2 = 30
THIN_AREA = 1.0                  # mm2; less is the tip of an edge, not a wall
OPPOSITE = np.cos(np.radians(30))


def load(path):
    """Triangles that use a vertex twice have no area; they are not holes and are dropped."""
    mesh = trimesh.load(path, file_type="stl", force="mesh")
    a, b, c = mesh.faces.T
    mesh.update_faces((a != b) & (b != c) & (a != c))
    if not len(mesh.faces):
        raise ValueError("STL bevat geen driehoeken")
    return mesh


def check_closed(mesh):
    edges, count = np.unique(mesh.edges_sorted, axis=0, return_counts=True)
    place = lambda chosen: "bij " + str(mesh.vertices[edges[chosen][0]].mean(axis=0).round(1).tolist())
    faults = []
    if (count == 1).any():
        faults.append(f"open mesh: {(count == 1).sum()} randen, {place(count == 1)}")
    if (count > 2).any():
        faults.append(f"rand met meer dan twee vlakken: {(count > 2).sum()}, {place(count > 2)}")
    if faults:
        return faults
    if not mesh.is_winding_consistent:
        return ["vlakken wijzen niet dezelfde kant op"]
    parts = trimesh.graph.connected_components(mesh.face_adjacency, nodes=np.arange(len(mesh.faces)))
    signed = np.einsum("ij,ij->i", mesh.triangles[:, 0], np.cross(mesh.triangles[:, 1], mesh.triangles[:, 2])) / 6
    volumes = np.array([signed[part].sum() for part in parts])
    for part in (p for p, v in zip(parts, volumes) if v <= 0):
        faults.append(f"holte binnenin bij {mesh.triangles_center[part].mean(axis=0).round(1).tolist()}")
    if (volumes > 0).sum() != 1:
        faults.append(f"{(volumes > 0).sum()} losse delen")
    return faults


def check_size(mesh, sizes):
    faults = []
    for axis, size, limits in zip("XYZ", mesh.extents, sizes):
        low, high = limits or (None, None)
        if (low is not None and size - SIZE_ERROR < low) or (high is not None and size + SIZE_ERROR > high):
            faults.append(f"maat {axis} is {size:.2f} (meetfout {SIZE_ERROR}), afgesproken {low or ''}:{high or ''}")
    if (mesh.extents[:2] > BED).any():
        faults.append(f"past niet op het bed van {BED} mm")
    return faults


def check_contact(mesh, minimum):
    if abs(mesh.bounds[0][2]) > ON_BED:
        return [f"onderkant ligt op z = {mesh.bounds[0][2]:.2f}"]
    area = mesh.area_faces[(mesh.triangles[:, :, 2] <= ON_BED).all(axis=1)].sum()
    return [f"contact met het bed is {area:.1f} mm2, afgesproken {minimum}"] if area * (1 - AREA_ERROR) < minimum else []


def thin_places(mesh, minimum):
    """Area and thinnest place where an opposite, roughly parallel surface is closer than the minimum."""
    points, faces = trimesh.sample.sample_surface(mesh, max(1000, int(mesh.area * RAYS_PER_MM2)), seed=1)
    inward = -mesh.face_normals[faces]
    hits, ray, hit_face = mesh.ray.intersects_location(points + 1e-3 * inward, inward, multiple_hits=False)
    wall = np.einsum("ij,ij->i", mesh.face_normals[hit_face], inward[ray]) > OPPOSITE
    thickness = np.linalg.norm(hits - points[ray], axis=1)
    thin = wall & (thickness - FACET < minimum)
    if not thin.any():
        return 0.0, None, None
    worst = np.flatnonzero(thin)[thickness[thin].argmin()]
    return thin.sum() * mesh.area / len(points), thickness[worst], points[ray[worst]].round(1).tolist()


def check_cad(shape, mesh):
    """The copy drops the triangles of an earlier export; with them the CAD bounding box is up to 0.16 mm too large."""
    shape = shape.copy()
    solids = shape.Solids()
    if len(solids) != 1 or not shape.isValid():
        return [f"CAD: {len(solids)} solids, geldig: {shape.isValid()}"]
    box, faults = shape.BoundingBox(), []
    cad = np.array([[box.xmin, box.ymin, box.zmin], [box.xmax, box.ymax, box.zmax]])
    if np.abs(cad - mesh.bounds).max() > FACET + 0.005:
        faults.append(f"CAD en STL verschillen {np.abs(cad - mesh.bounds).max():.3f} mm in maat of plaats")
    if abs(solids[0].Volume() / mesh.volume - 1) > VOLUME_ERROR:
        faults.append(f"CAD en STL verschillen {solids[0].Volume() / mesh.volume - 1:+.2%} in volume")
    return faults


def same_value(a, b):
    try:
        return float(a) == float(b)
    except ValueError:
        return a == b


def above_maximum(key, found):
    """Faults of one setting; a value that cannot be read is a fault too. A line width in % is relative to the nozzle."""
    faults = []
    for value in (found or [None]) if isinstance(found, list) else [found]:
        text = str(value).strip()
        try:
            number = float(text.removesuffix("%"))
        except ValueError:
            number = np.nan
        if key.endswith("line_width"):
            number = number * NOZZLE / 100 if text.endswith("%") else number or np.nan   # 0 means automatic
        if not (np.isfinite(number) and number >= 0):
            faults.append(f"{key} is niet te beoordelen: {value}")
        elif number > MAX_SETTINGS[key]:
            faults.append(f"{key} is {value}, hoogstens {MAX_SETTINGS[key]:g}")
    return faults


def check_project(path, mesh, profile):
    """Settings, overrides per object, and the mesh of a slicer project with one object."""
    with zipfile.ZipFile(path) as archive:
        settings = json.loads(archive.read("Metadata/project_settings.config"))
        objects = ET.fromstring(archive.read("Metadata/model_settings.config"))
    required = {**profile.settings, "nozzle_diameter": str(NOZZLE)}
    faults = []
    for key, wanted in required.items():
        found = settings.get(key)
        for value in found if isinstance(found, list) else [found]:
            if value is None or not same_value(value, wanted):
                faults.append(f"3MF: {key} is {value}, afgesproken {wanted}")
    for key in MAX_SETTINGS:
        faults += [f"3MF: {text}" for text in above_maximum(key, settings.get(key))]
    for item in objects.iter("metadata"):
        key, value = item.get("key"), item.get("value")
        if key in MAX_SETTINGS:
            faults += [f"3MF, los object: {text}" for text in above_maximum(key, value)]
        if key in required and not same_value(value, required[key]):
            faults.append(f"3MF: {key} is {value} voor een los object, afgesproken {required[key]}")
    scene = trimesh.load(path, file_type="3mf")
    placed = scene.to_mesh()
    if len(scene.graph.nodes_geometry) != 1:
        return faults + [f"3MF bevat {len(scene.graph.nodes_geometry)} objecten, verwacht 1"]
    if np.abs(placed.extents - mesh.extents).max() > SAME_MESH or abs(placed.volume / mesh.volume - 1) > 0.001:
        faults.append("3MF bevat een andere vorm dan de STL")
    brim = 0 if settings.get("brim_type") == "no_brim" else float(settings.get("brim_width", 0))
    if (placed.bounds[0][:2] < brim).any() or (placed.bounds[1][:2] > BED - brim).any():
        faults.append(f"3MF: vorm met rand van {brim:g} mm valt buiten het bed")
    blocked = np.array([corner.split("x") for corner in settings.get("bed_exclude_area", []) if "x" in corner], float)
    if len(blocked) and ((placed.bounds[0][:2] - brim < blocked.max(axis=0)) & (placed.bounds[1][:2] + brim > blocked.min(axis=0))).all():
        faults.append("3MF: vorm ligt mogelijk op het uitgesloten deel van het bed")
    if abs(placed.bounds[0][2]) > ON_BED:
        faults.append(f"3MF: onderkant ligt op z = {placed.bounds[0][2]:.2f}")
    return faults


def check(stl, sizes=(None, None, None), contact=None, wall=None, cad=None, project=None, profile=None):
    """Return (mesh, faults, notes). cad is a CadQuery shape or the path of a STEP file."""
    mesh = load(stl)
    faults, notes = check_closed(mesh), []
    faults += check_size(mesh, sizes) + check_contact(mesh, contact or 0)
    limit = wall or 2 * NOZZLE
    area, thinnest, place = thin_places(mesh, limit)
    if area > THIN_AREA or area and wall:
        text = f"{area:.1f} mm2 dunner dan {limit} mm, dunste {thinnest:.2f} bij {place}"
        (faults if wall and area > THIN_AREA else notes).append(text)
    if cad is not None:
        if isinstance(cad, (str, Path)):
            import cadquery
            cad = cadquery.importers.importStep(str(cad)).val()
        faults += check_cad(cad, mesh)
    if project:
        faults += check_project(project, mesh, profile)
    skipped = [name for name, given in (*zip("XYZ", sizes), ("contact", contact), ("wanddikte", wall), ("CAD", cad),
                                        ("3MF", project)) if given is None]
    if skipped:
        notes.append("niet gekeurd: " + ", ".join(skipped))
    return mesh, faults, notes


def selftest(folder):
    """One good shape and one wrong shape per fault, all through the real STL export."""
    import cadquery as cq
    import vtk  # noqa: F401  (only here to prove that it is installed)
    block = cq.Workplane().box(20, 20, 10, centered=(True, True, False))
    agreed = dict(sizes=((19.9, 20.1), (19.9, 20.1), (9.9, 10.1)), contact=100, wall=0.8)
    passed = True

    def export(shape):
        shape.val().exportStl(str(folder / "t.stl"), STL_DELIVERY.tolerance, STL_DELIVERY.angular, relative=False)
        return trimesh.load(folder / "t.stl")

    def judge(name, mesh, expected, note=None, **changed):
        nonlocal passed
        mesh.export(folder / "t.stl")
        _, faults, notes = check(folder / "t.stl", **{**agreed, **changed})
        good = len(faults) == 1 and expected in faults[0] if expected else not faults
        good &= note is None or any(note in text for text in notes)
        passed &= good
        print(f"{'ok  ' if good else 'FOUT'} {name}: {'; '.join(faults) or 'goedgekeurd' + (', let op: ' + notes[0] if note else '')}")

    def project(name, mesh, settings, override=""):
        path = folder / f"{name}.3mf"
        placed = mesh.copy()
        placed.apply_translation([128, 128, 0])
        path.write_bytes(trimesh.Scene(placed).export(file_type="3mf"))
        with zipfile.ZipFile(path, "a") as archive:
            archive.writestr("Metadata/project_settings.config", json.dumps(settings))
            archive.writestr("Metadata/model_settings.config", f"<config><object id='1'>{override}</object></config>")
        return path

    solid = export(block)
    shift = lambda mesh, *move: mesh.copy().apply_translation(move)
    judge("goed blok", solid.copy(), None)
    degenerate = trimesh.Trimesh(solid.vertices, np.vstack([solid.faces, [0, 0, 1]]), process=False)
    judge("driehoek zonder oppervlak", degenerate, None)
    judge("open mesh", trimesh.Trimesh(solid.vertices, solid.faces[1:]), "open mesh")
    inner = trimesh.creation.box((4, 4, 4))
    inner.invert()
    judge("holte", trimesh.util.concatenate([solid, shift(inner, 0, 0, 5)]), "holte")
    quarter = export(cq.Workplane().box(10, 10, 10, centered=False))
    judge("rand met vier vlakken", trimesh.util.concatenate([quarter, shift(quarter, -10, -10, 0)]), "meer dan twee")
    half = export(cq.Workplane().box(8, 20, 10, centered=(True, True, False)))
    judge("twee delen", trimesh.util.concatenate([shift(half, -6, 0, 0), shift(half, 6, 0, 0)]), "losse delen")
    judge("te hoog", export(block.faces(">Z").workplane().rect(20, 20).extrude(0.4)), "maat Z")
    judge("maat net binnen de grens, niet na aftrek van de meetfout", solid.copy(), "maat Z", sizes=(None, None, (9.97, 10.1)))
    judge("zweeft boven het bed", shift(solid, 0, 0, 0.2), "onderkant")
    judge("staat scheef", export(block.rotate((0, 0, 0), (0, 1, 0), 3).translate((0, 0, 0.5234))), "contact", sizes=(None,) * 3)
    judge("te groot voor het bed", export(cq.Workplane().box(BED + 1, 20, 10, centered=(True, True, False))), "bed van", sizes=(None,) * 3)
    fin = block.faces(">Z").workplane().rect(20, 0.6).extrude(5)
    judge("te dunne wand", export(fin), "dunner dan", sizes=(None,) * 3)
    neck = cq.Workplane().circle(5).extrude(10).faces(">Z").circle(0.25).extrude(0.3).faces(">Z").workplane().circle(5).extrude(5)
    judge("kleine dunne hals", export(neck), None, note="dunner dan", sizes=(None,) * 3, contact=70)
    judge("CAD gelijk, na export", export(block), None, cad=block.val())
    judge("CAD anders", solid.copy(), "in volume", cad=block.edges("|Z").fillet(2).val())
    profile = PrintProfile({"layer_height": "0.2", "enable_support": "0"}, "zelftest", "zelftest")
    # Exactly at the maximum is allowed.
    right = {**{key: str(value) for key, value in MAX_SETTINGS.items()}, "layer_height": "0.20", "enable_support": "0", "nozzle_diameter": ["0.4"], "brim_type": "no_brim"}
    judge("3MF goed", solid.copy(), None, project=project("goed", solid, right), profile=profile)
    judge("3MF met steun", solid.copy(), "enable_support", profile=profile,
          project=project("steun", solid, {**right, "enable_support": "1"}))
    judge("3MF met afwijkend object", solid.copy(), "los object", profile=profile,
          project=project("object", solid, right, "<metadata key='layer_height' value='0.3'/>"))
    for name, key, value in (("te veel infill", "sparse_infill_density", "100%"), ("te veel wanden", "wall_loops", ["6"]),
                             ("onleesbare waarde", "wall_loops", "veel"), ("ontbrekende waarde", "wall_loops", None)):
        judge(f"3MF met {name}", solid.copy(), key, profile=profile, project=project(name, solid, {**right, key: value}))
    judge("3MF met te veel infill in een los object", solid.copy(), "los object", profile=profile,
          project=project("objectinfill", solid, right, "<metadata key='sparse_infill_density' value='100%'/>"))
    judge("3MF met andere vorm", solid.copy(), "andere vorm", profile=profile, project=project("vorm", half, right))
    judge("3MF op uitgesloten bedhoek", solid.copy(), "uitgesloten", profile=profile,
          project=project("hoek", solid, {**right, "bed_exclude_area": ["120x120", "140x120", "140x140", "120x140"]}))
    # A section with a hole needs shapely, networkx and rtree together.
    ring = export(block.faces(">Z").workplane().hole(6)).section([0, 0, 1], [0, 0, 5.03]).to_2D()[0].polygons_full[0]
    width = 2 * ring.interiors[0].distance(ring.interiors[0].centroid)
    good = abs(width - 6) <= SIZE_ERROR
    print(f"{'ok  ' if good else 'FOUT'} gat van 6 mm in een doorsnede: {width:.4f} mm")
    return passed and good


def limits(text):
    low, high = text.split(":")
    return (float(low) if low else None, float(high) if high else None)


if __name__ == "__main__":
    start = time.perf_counter()
    parser = argparse.ArgumentParser()
    parser.add_argument("stl", nargs="?")
    for name in "xyz":
        parser.add_argument(f"--{name}", type=limits, metavar="laag:hoog")
    parser.add_argument("--contact", type=float, metavar="mm2")
    parser.add_argument("--wand", type=float, metavar="mm")
    parser.add_argument("--step")
    parser.add_argument("--project", metavar="3MF")
    parser.add_argument("--profiel", help="naam uit instellingen.py")
    parser.add_argument("--zelftest", action="store_true")
    o = parser.parse_args()
    if o.zelftest:
        with tempfile.TemporaryDirectory(prefix="voorcheck-") as folder:
            approved = selftest(Path(folder))
        print("zelftest", "goed" if approved else "FOUT", end="")
    else:
        if not o.stl or bool(o.project) != bool(o.profiel):
            parser.error("geef een STL, en --project en --profiel altijd samen")
        profile = getattr(instellingen, o.profiel, None) if o.profiel else None
        if o.profiel and not isinstance(profile, PrintProfile):
            parser.error(f"onbekend profiel {o.profiel}")
        mesh, faults, notes = check(o.stl, (o.x, o.y, o.z), o.contact, o.wand, o.step, o.project, profile)
        approved = not faults
        print(f"{Path(o.stl).name}: {'goed' if approved else 'AFGEKEURD'}, {' x '.join(f'{v:.2f}' for v in mesh.extents)} mm")
        for text in faults:
            print("  fout:", text)
        for text in notes:
            print("  let op:", text)
    print(f" ({time.perf_counter() - start:.1f} s)")
    sys.exit(0 if approved else 1)
