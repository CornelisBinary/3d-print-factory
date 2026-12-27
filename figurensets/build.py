"""Build, check and bundle figures in a new build/run-<timestamp>[-<naam>]/ folder.

    .venv\\Scripts\\python.exe -B gedeeld\\reken.py figurensets\\build.py <case42|veerweg|alles> [figuur ...] [--slice] [--naam naam]

A whole set also gets one plate project. --slice slices every project once and writes LEESMIJ.txt.
"""

import argparse
import re
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "gedeeld"))

import trimesh

from check import check
from export import export_cad, export_project
from instellingen import BED, FIGURE_TREE_SUPPORT, PLATE_GAP, PLATE_ROW
from run import build_name, new_run
from slicen import slice_and_measure
from slicerproject import apply_settings

TEMPLATE = ROOT / "referentie" / "CC2-PLA-sjabloon.3mf"
SETS = {"case42": ("case42",), "veerweg": ("veerweg", "auto")}


def figures_of(name):
    found = {}
    for module in SETS[name]:
        found.update(__import__(module).FIGUREN)
    return found


def places(stls):
    """Rows on the bed, deepest figures first, centred."""
    sizes = {s: trimesh.load(s).extents for s in stls}
    rows, width = [[]], 0
    for s in sorted(stls, key=lambda s: -sizes[s][1]):
        if rows[-1] and width + sizes[s][0] > PLATE_ROW:
            rows.append([])
            width = 0
        rows[-1].append(s)
        width += sizes[s][0] + PLATE_GAP
    depths = [max(sizes[s][1] for s in row) for row in rows]
    y = (BED - sum(depths) - PLATE_GAP * (len(rows) - 1)) / 2
    found = {}
    for row, depth in zip(rows, depths):
        x = (BED - sum(sizes[s][0] for s in row) - PLATE_GAP * (len(row) - 1)) / 2
        for s in row:
            found[s] = (x + sizes[s][0] / 2, y + depth / 2, sizes[s][2] / 2)
            x += sizes[s][0] + PLATE_GAP
        y += depth + PLATE_GAP
    return found


def export_plate(stls, target):
    """Combine single-figure projects into one plate with a separate object per figure."""
    located = places(stls)
    objects, items, configs, instances, relations, meshes = [], [], [], [], [], {}
    for number, stl in enumerate(stls, 1):
        whole, uid = 100 + number, f"{number:08x}"
        part = f"3D/Objects/{stl.stem}.model"
        with zipfile.ZipFile(stl.with_suffix(".3mf")) as source:
            name = next(n for n in source.namelist() if n.startswith("3D/Objects/"))
            meshes[part] = source.read(name).decode().replace('<object id="1"', f'<object id="{number}"').replace("00010000-81cb", f"{number:04x}0000-81cb")
            config = source.read("Metadata/model_settings.config").decode()
        x, y, z = located[stl]
        objects.append(f'<object id="{whole}" p:UUID="{uid}-61cb-4c03-9d28-80fed5dfa1dc" type="model"><components>'
                       f'<component p:path="/{part}" objectid="{number}" p:UUID="{number:04x}0000-b206-40ff-9872-83e8017abed1" transform="1 0 0 0 1 0 0 0 1 0 0 0"/>'
                       '</components></object>')
        items.append(f'<item objectid="{whole}" p:UUID="{uid}-b1ec-4553-aec9-835e5b724bb4" transform="1 0 0 0 1 0 0 0 1 {x:.4f} {y:.4f} {z:.6f}" printable="1" auto_drop="1"/>')
        block = re.search(r"<object id=.*?</object>", config, re.S)[0]
        configs.append(block.replace('<object id="2"', f'<object id="{whole}"').replace('<part id="1"', f'<part id="{number}"'))
        instances.append(f'<model_instance><metadata key="object_id" value="{whole}"/><metadata key="instance_id" value="0"/>'
                         f'<metadata key="identify_id" value="{whole}"/></model_instance>')
        relations.append(f'<Relationship Target="/{part}" Id="rel-{number}" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>')
    replace = lambda pattern, parts, text: re.sub(pattern, lambda _: "\n".join(parts), text, flags=re.S)
    with zipfile.ZipFile(stls[0].with_suffix(".3mf")) as source, zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as out:
        for name in source.namelist():
            data = source.read(name)
            if name.startswith("3D/Objects/"):
                continue
            if name == "3D/3dmodel.model":
                data = replace(r"<item .*?/>", items, replace(r"<object .*?</object>", objects, data.decode())).encode()
            elif name == "3D/_rels/3dmodel.model.rels":
                data = replace(r"<Relationship .*?/>", relations, data.decode()).encode()
            elif name == "Metadata/model_settings.config":
                text = replace(r"<model_instance>.*?</model_instance>", instances, data.decode())
                data = replace(r"<object id=.*?</object>", configs, text).encode()
            out.writestr(name, data)
        for part, text in meshes.items():
            out.writestr(part, text)


def readme(rows):
    table = ["| Bestand | Tijd | Gram |", "| --- | --- | --- |"] + [f"| {n}.3mf | {t} | {g} |" for n, t, g in rows]
    return "\n".join([
        "FIGURENSETS CASE 42 EN VEERWEG", "",
        "Open een .3mf in ElegooSlicer en kies Plaat slicen. Een bestand met 'plaat' in de naam bevat de hele set.",
        "Printer Centauri Carbon 2, nozzle 0,4 mm, PLA, laag 0,16 mm, boomsteun aan. De .stl en .step zijn dezelfde vormen zonder instellingen.",
        "Haal de steun voorzichtig weg bij dunne delen, zoals veer, potlood en haarpunten.", "",
        *(["DK staat alleen met schoenen aan. Druk een van de vier paren op zijn benen. De speling (0,15 mm per zijde) is nog niet met een print getest; print dus eerst DK met een paar.", ""] if any("-dk" in r[0] for r in rows) else []),
        *table, "", "Tijd en gewicht zijn schattingen van ElegooSlicer, inclusief steun. Er is nog niets geprint.", ""])


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("set", choices=(*SETS, "alles"))
    parser.add_argument("figures", nargs="*")
    parser.add_argument("--slice", action="store_true")
    parser.add_argument("--naam", type=build_name)
    args = parser.parse_args()
    rows = []
    with new_run(ROOT, args.naam or args.set) as staging:
        for name in SETS if args.set == "alles" else (args.set,):
            available = figures_of(name)
            unknown = set(args.figures) - set(available)
            if unknown:
                sys.exit(f"Onbekend figuur: {', '.join(sorted(unknown))}")
            stls = []
            for figure in args.figures or available:
                stl = staging / f"{name}-{figure}.stl"
                export_cad(available[figure](), stl, stl.with_suffix(".step"))
                export_project(stl, TEMPLATE, stl.with_suffix(".3mf"))
                apply_settings(stl.with_suffix(".3mf"), FIGURE_TREE_SUPPORT)
                stls.append(stl)
                print(f"gebouwd: {stl.stem}", flush=True)
            projects = [s.stem for s in stls]
            if not args.figures:
                projects.append(f"{name}-plaat")
                export_plate(stls, staging / f"{name}-plaat.3mf")
            if not check(staging, projects):
                sys.exit("Controle mislukt; er is geen uitvoermap gemaakt.")
            for project in projects if args.slice else ():
                time, grams, problems, support = slice_and_measure(staging / f"{project}.3mf")
                rows.append((project, time, grams.replace(".", ",")))
                print(*rows[-1], "| let op:", "; ".join(problems[:6]) or "niets", f"({len(problems)}) |", support, flush=True)
        if rows:
            (staging / "LEESMIJ.txt").write_text(readme(rows), encoding="utf-8")


if __name__ == "__main__":
    main()
