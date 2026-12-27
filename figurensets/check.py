"""Acceptance check of delivered figures, based on PROJECT.md and independent of the model code.

    .venv\\Scripts\\python.exe -B figurensets\\check.py <map> [naam ...]

Every figure needs <naam>.stl, <naam>.step and <naam>.3mf. A name ending in "plaat" needs only its 3MF,
which must hold all other named figures. Without names every file in the folder counts.
"""

import json
import re
import sys
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

import cadquery as cq
import numpy as np
import trimesh
from scipy.spatial import cKDTree

BED = 256.0
LAYER = 0.16
ON_BED = 0.02
MIN_CONTACT = 20.0  # mm2

# Agreed (minimum, maximum) in mm per direction; None where PROJECT.md gives no size.
ANY = (None, None)
PERSON = (ANY, ANY, (61.0, 63.0))
SIZES = {
    "h": PERSON, "astra": PERSON, "fable-mens": PERSON, "hr": PERSON, "bilstein": PERSON, "eibach": PERSON,
    "dk": (ANY, ANY, (64.0, 68.0)),
    "auto": (ANY, (73.0, 77.0), ANY),
    "fable": ((39.5, None), (26.5, None), (45.0, 49.0)),
    "raaf": ((38.0, 42.0), ANY, (26.5, 29.5)),
    "november": ((21.5, None), (14.5, None), (13.0, 26.0)),
    **{f"dk-schoenen-{kind}": (ANY, ANY, ANY) for kind in ("plateau", "net", "sneakers", "laarzen")},
}


class Rejected(Exception):
    pass


def require(condition, reason):
    if not condition:
        raise Rejected(reason)


def existing(path):
    require(path.is_file() and path.stat().st_size > 0, f"{path.name} ontbreekt of is leeg")
    return path


def load_stl(path):
    """The CAD export writes triangles without area at the poles of spheres; they are not holes, so they are dropped."""
    mesh = trimesh.load(existing(path), file_type="stl", force="mesh")
    a, b, c = mesh.faces.T
    mesh.update_faces((a != b) & (b != c) & (a != c))
    return mesh


def read_stl(path):
    mesh = load_stl(path)
    require(len(mesh.faces) > 0, "STL bevat geen driehoeken")
    require(mesh.is_watertight and mesh.is_winding_consistent and mesh.volume > 0, "STL is niet gesloten")
    require(mesh.body_count == 1, f"STL bestaat uit {mesh.body_count} delen")
    return mesh


def check_size(mesh, name):
    key = re.sub(r"^(case42|veerweg)-", "", name)
    require(key in SIZES, "geen afgesproken maat voor deze naam")
    for axis, size, (low, high) in zip("XYZ", mesh.extents, SIZES[key]):
        require((low is None or size >= low) and (high is None or size <= high),
                f"maat {axis} is {size:.1f} mm, afgesproken {low or ''}-{high or ''}")
    require(abs(mesh.bounds[0][2]) <= ON_BED, f"onderkant op Z = {mesh.bounds[0][2]:.2f}")
    flat = (mesh.triangles[:, :, 2] <= ON_BED).all(axis=1)
    contact = mesh.area_faces[flat].sum()
    require(contact >= MIN_CONTACT, f"slechts {contact:.0f} mm2 vlak op het bed")


def check_step(path, mesh):
    shape = cq.importers.importStep(str(existing(path))).val()
    require(len(shape.Solids()) == 1, f"STEP bevat {len(shape.Solids())} solids")
    require(shape.isValid(), "STEP is geen geldige solid")
    volume = shape.Solids()[0].Volume()
    require(abs(volume / mesh.volume - 1) < 0.01, f"STEP {volume:.0f} mm3, STL {mesh.volume:.0f} mm3")


def local(element):
    return element.tag.rsplit("}", 1)[-1]


def attribute(element, name):
    return next((v for k, v in element.attrib.items() if k.rsplit("}", 1)[-1] == name), None)


def matrix(text):
    result = np.eye(4)
    if text:
        result[:, :3] = np.array(text.split(), float).reshape(4, 3)
    return result


def read_3mf(path):
    """Settings and the placed meshes (vertices, faces) of a slicer project, one per build item."""
    with zipfile.ZipFile(existing(path)) as archive:
        settings = json.loads(archive.read("Metadata/project_settings.config"))
        overrides = ET.fromstring(archive.read("Metadata/model_settings.config"))
        models = {}

        def model(part):
            if part not in models:
                models[part] = ET.fromstring(archive.read(part))
                require(models[part].get("unit", "millimeter") == "millimeter", "3MF staat niet in millimeters")
            return models[part]

        def collect(part, identity, placed):
            source = next(e for e in model(part).iter() if local(e) == "object" and e.get("id") == identity)
            vertices = [[float(v.get(k)) for k in "xyz"] for v in source.iter() if local(v) == "vertex"]
            faces = [[int(t.get(k)) for k in ("v1", "v2", "v3")] for t in source.iter() if local(t) == "triangle"]
            found = []
            if faces:
                found.append(((np.c_[vertices, np.ones(len(vertices))] @ placed)[:, :3], np.array(faces)))
            for child in (e for e in source.iter() if local(e) == "component"):
                target = (attribute(child, "path") or part).lstrip("/")
                found += collect(target, child.get("objectid"), matrix(child.get("transform")) @ placed)
            return found

        root = "3D/3dmodel.model"
        items = []
        for item in (e for e in model(root).iter() if local(e) == "item"):
            require(item.get("printable", "1") == "1", "3MF bevat een onderdeel dat niet wordt geprint")
            parts = collect(root, item.get("objectid"), matrix(item.get("transform")))
            require(len(parts) == 1, f"een object in de 3MF heeft {len(parts)} meshes")
            items.append(trimesh.Trimesh(*parts[0], process=True))
    require(items, "3MF bevat geen model")
    return settings, overrides, items


def check_settings(settings, overrides):
    require(float(settings["layer_height"]) == LAYER, f"laaghoogte is {settings['layer_height']}")
    require(str(settings["enable_support"]) == "1", "steun staat uit")
    require("Centauri Carbon 2" in settings["printer_model"], f"printer is {settings['printer_model']}")
    require(float(settings["nozzle_diameter"][0]) == 0.4, f"nozzle is {settings['nozzle_diameter'][0]}")
    slots = {1}
    for item in (e for e in overrides.iter() if local(e) == "metadata"):
        key, value = item.get("key"), item.get("value")
        if key == "extruder" and int(value) > 0:
            slots.add(int(value))
        require(key != "layer_height" or float(value) == LAYER, f"laaghoogte van een object is {value}")
        require(key != "enable_support" or value == "1", "steun staat uit voor een object")
    kinds = {settings["filament_type"][slot - 1] for slot in slots}
    require(kinds == {"PLA"}, f"materiaal is {', '.join(sorted(kinds))}")


def check_on_plate(items):
    for item in items:
        low, high = item.bounds
        require((low[:2] >= 0).all() and (high <= BED).all(), "3MF past niet op het bed")
        require(abs(low[2]) <= ON_BED, f"3MF ligt op Z = {low[2]:.2f}")


def same_mesh(item, mesh, turned=False):
    """The slicer may renumber and move a mesh; on a plate it may also turn it around Z."""
    same = (abs(len(item.faces) - len(mesh.faces)) <= 0.001 * len(mesh.faces)
            and abs(item.volume / mesh.volume - 1) < 0.001 and abs(item.area / mesh.area - 1) < 0.001
            and abs(item.extents[2] - mesh.extents[2]) < 0.02)
    if not same or turned:
        return same
    a, b = (m.vertices - m.bounds.mean(axis=0) for m in (item, mesh))
    return max(cKDTree(a).query(b)[0].max(), cKDTree(b).query(a)[0].max()) < 0.02


def check_figure(folder, name):
    mesh = read_stl(folder / f"{name}.stl")
    check_size(mesh, name)
    check_step(folder / f"{name}.step", mesh)
    settings, overrides, items = read_3mf(folder / f"{name}.3mf")
    check_settings(settings, overrides)
    require(len(items) == 1, f"3MF bevat {len(items)} objecten")
    check_on_plate(items)
    require(same_mesh(items[0], mesh), "3MF bevat een andere mesh dan de STL")
    return " x ".join(f"{size:.1f}" for size in mesh.extents) + " mm"


def check_plate(folder, name, figures):
    settings, overrides, items = read_3mf(folder / f"{name}.3mf")
    check_settings(settings, overrides)
    check_on_plate(items)
    require(figures and len(items) == len(figures), f"plaat bevat {len(items)} objecten, verwacht {len(figures)}")
    left = list(items)
    for figure in figures:
        mesh = read_stl(folder / f"{figure}.stl")
        match = next((i for i, item in enumerate(left) if same_mesh(item, mesh, turned=True)), None)
        require(match is not None, f"{figure} ontbreekt op de plaat")
        left.pop(match)
    return f"{len(items)} figuren"


def check(folder, names):
    folder, names = Path(folder), list(names)
    if not names:
        print("AFGEKEURD: geen figuren om te controleren")
        return False
    figures = [name for name in names if not name.endswith("plaat")]
    passed = True
    for name in names:
        try:
            result = check_figure(folder, name) if name in figures else check_plate(folder, name, figures)
            print(f"{name}: goed, {result}", flush=True)
        except Exception as error:
            passed = False
            reason = str(error) if isinstance(error, Rejected) else f"onleesbaar ({type(error).__name__}: {error})"
            print(f"{name}: AFGEKEURD, {reason}", flush=True)
    return passed


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit("gebruik: check.py <map> [naam ...]")
    target = Path(sys.argv[1])
    chosen = sys.argv[2:] or sorted({p.stem for p in target.glob("*") if p.suffix.lower() in (".stl", ".step", ".3mf")})
    sys.exit(0 if check(target, chosen) else 1)
