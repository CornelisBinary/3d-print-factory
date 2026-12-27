"""Build, check and bundle the Viper in a new build/run-<timestamp>[-<naam>]/ folder.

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
from viper import build_viper

TEMPLATE = ROOT / "referentie" / "Dodge-Viper-CC2.3mf"


def main():
    args = parse_arguments(__doc__)
    with new_run(ROOT, args.naam) as staging:
        stl = staging / "Dodge-Viper.stl"
        project = staging / "Dodge-Viper-CC2.3mf"
        export_cad(build_viper(), stl, staging / "Dodge-Viper.step")
        export_project(stl, TEMPLATE, project)
        if not check(staging):
            sys.exit("Controle mislukt; er is geen uitvoermap gemaakt.")
        render_preview(stl, staging / "Dodge-Viper-preview.png", color=(0.78, 0.13, 0.22),
                       views=[(-110, -95, 75), (110, -95, 75)], zoom=1.85, shift=-0.25)
        if args.slice:
            summary = slice_project(project)
            (staging / "slicer.txt").write_text(summary + "\n", encoding="utf-8")
            print(summary)


if __name__ == "__main__":
    main()
