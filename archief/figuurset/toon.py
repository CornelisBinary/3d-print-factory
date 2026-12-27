"""Gebruik vanuit de hoofdmap: .venv\\Scripts\\python.exe -B -m figuurset.toon ivoorn|vaalzicht uit.png [--proef]"""
import importlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FIGURES = {"ivoorn": ("eenhoornridder", "Ivoorn, de eenhoornridder"), "vaalzicht": ("maaier", "Vaalzicht, de maaier")}

if __name__ == "__main__":
    name, out = sys.argv[1:3]
    draft = "--proef" in sys.argv
    folder, title = FIGURES[name]
    sys.path.insert(0, str(ROOT / folder))
    model = importlib.import_module(name)
    from figuurset import beeld
    from figuurset.sdf import mirrored

    meshes = beeld.build(model.PARTS, 0.5 if draft else 0.3)
    for part in ("arm", "been"):
        source = part + ("_r" if part + "_r" in model.PARTS else "_l")
        meshes[part + "_r"] = {zone: mirrored(poly) for zone, poly in meshes[source].items()}
    neutral = beeld.grounded(meshes, model.NEUTRAL)
    top = max(beeld.points(p, neutral["romp"])[:, 2].max() for z, p in meshes["romp"].items() if z != "hoorn")
    print(f"hoogte zonder hoorn/zeis {top:.1f} mm;", beeld.balance(meshes, neutral))
    frame = getattr(model, "FRAME", {})
    if draft:
        art = lambda part, zone: model.COLOURS[zone]
        moved = beeld.grounded(meshes, model.MOVED)
        close = ((0, 0, 104), 48)
        wide = (frame.get("centre", (0, 2, 66)), frame.get("height", 146))
        frame = {"size": (400, 640), "views": [("voor", neutral, art, 0, *wide), ("3/4", neutral, art, 38, *wide), ("achter", neutral, art, 180, *wide),
                                               ("bewogen", moved, art, 48, *wide), ("gezicht", neutral, art, 0, *close), ("gezicht 3/4", neutral, art, 38, *close)]}
        frame.pop("moved_centre", None)
    beeld.sheet(title, meshes, model.NEUTRAL, model.MOVED, model.COLOURS, model.PRINTED, out, **frame)
