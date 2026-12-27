"""Build, check and bundle the sturgeon in a new build/run-<timestamp>[-<naam>]/ folder.

Usage: python build.py [--slice] [--naam proefprint]
--slice also slices the project offline with ElegooSlicer and records time and material.
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "gedeeld"))

from check import check
from export import export_cad, export_project, render_preview, slice_project
from run import new_run, parse_arguments
from steur import build_plate

import cadquery as cq

TEMPLATE = ROOT / "referentie" / "CC2-PLA-sjabloon.3mf"


def main():
    args = parse_arguments(__doc__)
    with new_run(ROOT, args.naam) as staging:
        stl = staging / "Kamper-Steur.stl"
        project = staging / "Kamper-Steur-CC2.3mf"
        export_cad(cq.Compound.makeCompound(build_plate()), stl, staging / "Kamper-Steur.step")
        export_project(stl, TEMPLATE, project)
        if not check(staging):
            sys.exit("Controle mislukt; er is geen uitvoermap gemaakt.")
        render_preview(stl, staging / "Kamper-Steur-preview.png", color=(0.45, 0.55, 0.6),
                       views=[(-70, -120, 110), (60, 130, 90)], zoom=2.1, shift=-0.12)
        if args.slice:
            summary = slice_project(project)
            (staging / "slicer.txt").write_text(summary + "\n", encoding="utf-8")
            print(summary)


if __name__ == "__main__":
    main()
