"""Shape stage: build figures to build/vorm/*.stl and render them. No slicer files.

    .venv\\Scripts\\python.exe -B figurensets\\vorm.py case42 [figuur ...] [--beeld naam] [--schets]

Start via reken.py. --schets slaat het samenvoegen over en is alleen om te kijken.
"""

import argparse
import importlib
import os
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "gedeeld"))

from beeld import render
from instellingen import STL_SKETCH

OUT = HERE / "build" / "vorm"
FRONT, REAR = -27, 180

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("set", choices=("case42", "veerweg", "auto"))
    parser.add_argument("figures", nargs="*")
    parser.add_argument("--beeld", default="proef")
    parser.add_argument("--schets", action="store_true")
    options = parser.parse_args()
    if options.schets:
        os.environ["FIGUREN_SCHETS"] = "1"
    figures = importlib.import_module(options.set).FIGUREN
    names = options.figures or list(figures)
    OUT.mkdir(parents=True, exist_ok=True)
    done = []
    for name in names:
        start = time.time()
        try:
            shape = figures[name]()
        except Exception as error:
            print(f"{name}: FOUT {type(error).__name__}: {error} (regel {error.__traceback__.tb_next and error.__traceback__.tb_next.tb_lineno})")
            continue
        b = shape.BoundingBox()
        print(f"{name}: {len(shape.Solids())} solid, geldig={shape.isValid()}, {b.xlen:.1f}x{b.ylen:.1f}x{b.zlen:.1f}, {time.time() - start:.0f}s", flush=True)
        assert options.schets or shape.isValid() and len(shape.Solids()) == 1, name
        shape.exportStl(str(OUT / f"{options.set}-{name}.stl"), tolerance=STL_SKETCH.tolerance, angularTolerance=STL_SKETCH.angular, relative=False)
        done.append(name)
    turned = lambda angle: [(OUT / f"{options.set}-{n}.stl", (0 if n == "raaf" else 25 if n in ("fable", "november") else angle) if angle == FRONT else angle) for n in done]
    if done:
        render([turned(FRONT), turned(REAR)], OUT / f"{options.beeld}.png")
