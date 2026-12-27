"""Slice a project offline and measure the G-code; ElegooSlicer reports no warnings on the command line."""

import re
import subprocess
import sys
import tempfile
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy.ndimage import binary_dilation, label

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "gedeeld"))
from export import SLICER

BED, CELL = 256.0, 0.4
SIZE = int(BED / CELL) + 2


def read_moves(gcode):
    """Yield (z, type, object, x0, y0, x1, y1) for every extrusion outside the start and end code."""
    x = y = z = 0.0
    kind, thing = "Custom", None
    for line in gcode.splitlines():
        if line.startswith(";TYPE:"):
            kind = line[6:]
        elif line.startswith(";Z:"):
            z = float(line[3:])
        elif line.startswith("; printing object "):
            thing = line[18:]
        elif line.startswith("; stop printing object"):
            thing = None
        elif re.match(r"G[0-3] ", line):
            values = dict((k, float(v)) for k, v in re.findall(r"([XYE])(-?\d*\.?\d+)", line.split(";")[0]))
            nx, ny = values.get("X", x), values.get("Y", y)
            if values.get("E", 0) > 0 and (nx, ny) != (x, y) and kind != "Custom":
                yield z, kind, thing, x, y, nx, ny
            x, y = nx, ny


def slice_and_measure(project):
    """Return time, grams, notes (problems first) and the support summary per object."""
    with tempfile.TemporaryDirectory() as folder:
        subprocess.run([str(SLICER), "--slice", "0", "--outputdir", folder, str(project)], check=True, timeout=900, capture_output=True)
        gcode = (Path(folder) / "plate_1.gcode").read_text(encoding="utf-8", errors="replace")
    time = re.search(r"estimated printing time \(normal mode\) = (.+)", gcode).group(1)
    grams = re.search(r"total filament used \[g\] = ([\d.]+)", gcode).group(1)
    layers = defaultdict(lambda: np.zeros((SIZE, SIZE), bool))
    footprint = defaultdict(lambda: np.zeros((SIZE, SIZE), bool))
    support = defaultdict(list)
    problems, outside = [], False
    for z, kind, thing, x0, y0, x1, y1 in read_moves(gcode):
        if min(x0, y0, x1, y1) < 0 or max(x0, y0, x1, y1) > BED:
            outside = True
            continue
        count = int(max(abs(x1 - x0), abs(y1 - y0)) / CELL * 2) + 2
        cells = (np.linspace(x0, x1, count) / CELL).astype(int), (np.linspace(y0, y1, count) / CELL).astype(int)
        layers[z][cells] = True
        if thing:
            footprint[thing][cells] = True
            if kind.startswith("Support"):
                support[thing].append(z)
    if outside:
        problems.append("buiten het bed")
    names = list(footprint)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            if (binary_dilation(footprint[a], iterations=2) & footprint[b]).any():
                problems.append(f"overlap: {a} en {b}")
    # Support keeps a gap of a layer below the model, so the last 0.6 mm counts as carrying.
    heights = sorted(layers)
    for i, z in enumerate(heights[1:], 1):
        below = np.zeros((SIZE, SIZE), bool)
        for lower in heights[max(0, i - 6):i]:
            if z - lower <= 0.6:
                below |= layers[lower]
        islands, number = label(layers[z], np.ones((3, 3)))
        carried = set(np.unique(islands[binary_dilation(below, iterations=2)]))
        for island in range(1, number + 1):
            if island not in carried:
                where = np.argwhere(islands == island)
                cx, cy = where.mean(axis=0) * CELL
                problems.append(f"zwevend: z {z:.2f}, x {cx:.0f}, y {cy:.0f}, {len(where)} cellen")
    held = {n: (f"steun z {min(support[n]):.1f}-{max(support[n]):.1f}" if support[n] else "geen steun") for n in names}
    return time, grams, problems, held
