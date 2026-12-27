"""Does DK fit in all four pairs of shoes? Measured on the built STL files, without booleans or model code.

    .venv\\Scripts\\python.exe -B gedeeld\\reken.py figurensets\\check_dk.py [map]

DK is lowered until his feet rest on the socket floor. The side clearance ignores the lowest 0.4 mm, where he rests.
"""

import sys
from pathlib import Path

import numpy as np
import trimesh
import vtk
from vtk.util.numpy_support import numpy_to_vtk, vtk_to_numpy

from check import load_stl

PAIRS = ("plateau", "net", "sneakers", "laarzen")
CLEARANCE = 0.15
MESH_ERROR = 0.05  # flat facets of the STL make a round gap look smaller
TOUCH = 0.01
SHIFT = 0.5
DENSITY = 60  # points per mm2


def load(path):
    mesh = load_stl(path)
    if not mesh.is_watertight:
        raise ValueError(f"{path.name} is niet gesloten")
    return mesh


def distance_to(mesh):
    """Signed distance function: negative inside the mesh."""
    data = vtk.vtkPolyData()
    points = vtk.vtkPoints()
    points.SetData(numpy_to_vtk(np.array(mesh.vertices, float), deep=True))
    cells = vtk.vtkCellArray()
    for face in mesh.faces:
        cells.InsertNextCell(3, [int(i) for i in face])
    data.SetPoints(points)
    data.SetPolys(cells)
    implicit = vtk.vtkImplicitPolyDataDistance()
    implicit.SetInput(data)

    def measure(where):
        result = vtk.vtkDoubleArray()
        implicit.FunctionValue(numpy_to_vtk(np.array(where, float), deep=True), result)
        return vtk_to_numpy(result).copy()
    return measure


def surface_points(mesh, low, high):
    """Vertices and dense samples of the part of the surface between two heights."""
    z = mesh.triangles[:, :, 2]
    part = mesh.submesh([np.flatnonzero((z.max(axis=1) >= low) & (z.min(axis=1) <= high))], append=True, repair=False)
    samples = trimesh.sample.sample_surface(part, int(part.area * DENSITY), seed=1)[0]
    points = np.vstack([part.vertices, samples])
    return points[(points[:, 2] >= low) & (points[:, 2] <= high)]


def feet(dk):
    """Centre and radius of both pins, from the flat ends at the bottom."""
    bottom = dk.vertices[dk.vertices[:, 2] < 0.01]
    sides = [bottom[bottom[:, 0] < 0], bottom[bottom[:, 0] > 0]]
    centres = np.array([(s.min(axis=0) + s.max(axis=0))[:2] / 2 for s in sides])
    return centres, np.ptp(sides[0][:, 0]) / 2


def socket_floor(shoes, centres):
    heights = []
    for x, y in centres:
        a, b, c = (shoes.triangles[:, i, :2] for i in range(3))
        cross = lambda p, q: (q[:, 0] - p[:, 0]) * (y - p[:, 1]) - (q[:, 1] - p[:, 1]) * (x - p[:, 0])
        sides = np.stack([cross(a, b), cross(b, c), cross(c, a)])
        above = ((sides >= -1e-9).all(axis=0)) & (shoes.face_normals[:, 2] > 0.99)
        heights.append(shoes.triangles[above][:, :, 2].max())
    return max(heights)


def measure(dk, dk_distance, shoes, shift=0.0):
    centres, radius = feet(dk)
    floor = socket_floor(shoes, centres)
    offset = np.array([shift, 0, floor])
    top = shoes.bounds[1][2]
    on_dk = surface_points(dk, 0, top - floor + 3) + offset
    on_shoes = surface_points(shoes, floor - 0.5, top)
    from_dk, from_shoes = distance_to(shoes)(on_dk), dk_distance(on_shoes - offset)
    points, gaps = np.vstack([on_dk, on_shoes]), np.r_[from_dk, from_shoes]

    beside = np.min([np.hypot(*(points[:, :2] - c - offset[:2]).T) for c in centres], axis=0)
    raised = points[:, 2] > floor + 0.4
    # The rest of DK is everything on his own surface that is not a pin.
    hem = np.r_[np.ones(len(on_dk), bool), np.zeros(len(on_shoes), bool)] & (beside > radius + 0.1)
    return {"overlap": max(0.0, -gaps.min()), "side": gaps[raised & (beside < radius + 0.6)].min(),
            "hem": gaps[hem].min(), "height": dk.bounds[1][2] + floor, "floor": floor}


def fits(m):
    return m["overlap"] <= TOUCH and m["side"] >= CLEARANCE - MESH_ERROR and m["hem"] > TOUCH


def line(name, m):
    return (f"{name}: {'past' if fits(m) else 'PAST NIET'}, overlap {m['overlap']:.2f}, speling opzij {m['side']:.3f}, "
            f"jaszoom tot schoen {m['hem']:.2f}, bodem onder voet {m['floor']:.2f}, totale hoogte {m['height']:.1f} mm")


if __name__ == "__main__":
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent / "build" / "vorm"
    dk = load(folder / "veerweg-dk.stl")
    dk_distance = distance_to(dk)
    passed = True
    for name in PAIRS:
        shoes = load(folder / f"veerweg-dk-schoenen-{name}.stl")
        result = measure(dk, dk_distance, shoes)
        print(line(name, result), flush=True)
        passed &= fits(result)
        if name == "sneakers":
            moved = measure(dk, dk_distance, shoes, SHIFT)
    print(line(f"tegenproef sneakers, {SHIFT} mm opzij", moved))
    if fits(moved):
        print("De tegenproef had moeten falen")
    sys.exit(0 if passed and not fits(moved) else 1)
