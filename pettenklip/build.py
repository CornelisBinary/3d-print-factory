"""Build, check, draw and slice the cap clip in a new build/run-<timestamp>/ folder.

    .venv\\Scripts\\python.exe -B gedeeld\\reken.py pettenklip\\build.py [--slice] [--naam naam]
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path[:0] = [str(ROOT.parent / "gedeeld"), str(ROOT)]

import numpy as np
import trimesh
import vtk
from shapely.ops import unary_union

import klip
from check import check, outline
from export import export_cad, export_project, slice_project
from instellingen import FLAT_STRONG
from run import new_run, parse_arguments
from slicerproject import apply_settings

TEMPLATE = ROOT.parent / "figurensets" / "referentie" / "CC2-PLA-sjabloon.3mf"


def sheet(points, thickness):
    """Close a grid of points into a solid that is thickness mm deep in X."""
    rows, columns = points.shape[:2]
    front, n = points.reshape(-1, 3), rows * columns
    grid = np.arange(n).reshape(rows, columns)
    a, b, c, d = (grid[s].ravel() for s in (np.s_[:-1, :-1], np.s_[1:, :-1], np.s_[1:, 1:], np.s_[:-1, 1:]))
    faces = np.vstack((np.c_[a, b, c], np.c_[a, c, d]))
    edge = np.r_[grid[0], grid[1:, -1], grid[-1, -2::-1], grid[-2:0:-1, 0]]
    after = np.roll(edge, -1)
    sides = np.vstack((np.c_[edge, after, after + n], np.c_[edge, after + n, edge + n]))
    return trimesh.Trimesh(np.vstack((front, front - [thickness, 0, 0])), np.vstack((faces, faces[:, ::-1] + n, sides)))


def cap(x, top):
    """Simple cap hanging by its brim: brim edge at the top, crown towards +X. Z is the rail direction."""
    depth, half_height, half_width, brim = 120, 100, 80, 70
    across = np.linspace(-1, 1, 41)
    front = half_height * (1 - np.sqrt(1 - (across * .95) ** 2))
    rows = [np.c_[-(across * 76) ** 2 / 220, top - (1 - s) * 105 * np.abs(across) ** 2.5 - s * (brim + front), across * 76] for s in np.linspace(0, 1, 15)]
    shell = trimesh.creation.revolve(
        [(np.cos(t) * r, np.sin(t) * d) for r, d, angles in ((1, 1, np.linspace(0, np.pi / 2, 30)), (.975, .98, np.linspace(np.pi / 2, 0, 30)))
         for t in angles] + [(1, 0)], sections=72)
    v = shell.vertices
    shell.vertices = np.c_[v[:, 2] * depth, v[:, 1] * half_height + top - brim - half_height, v[:, 0] * half_width]
    shell.fix_normals()
    middle = klip.THICKNESS / 2
    found = [sheet(np.array(rows), 3), shell]
    for part in found:
        part.apply_translation([x, 0, middle])
    return found


def caps_clear():
    """Smallest gap in mm between two neighbouring caps, in cross-sections every 5 mm along the rail."""
    first, second = ([[outline(part, z) for part in cap(x, 0)] for z in range(-65, 78, 5)] for x in (0, klip.PITCH))
    return min(unary_union(a).distance(unary_union(b)) for a, b in zip(first, second))


def draw(target, folder):
    """Left the clip from the front, right the clip on a rail with five caps."""
    stop = -klip.FINGER + klip.INSERTION
    opened = folder / "opened.stl"
    klip.clip(grip=3).exportStl(str(opened), tolerance=.05)
    rail = trimesh.creation.cylinder(12.5, 240)
    rail.apply_translation([klip.HOOK_X, klip.RAIL_Y + klip.RAIL_RADIUS - 12.5, 6])
    blue, steel = (.13, .42, .75), (.75, .77, .8)
    full = [(trimesh.load(opened), blue), (rail, steel)]
    for i in range(klip.CLAMPS):
        full += [(m, (.38 + .08 * i,) * 3) for m in cap(i * klip.PITCH, stop)]
    opened.unlink()
    window = vtk.vtkRenderWindow()
    window.SetOffScreenRendering(1)
    window.SetMultiSamples(8)
    window.SetSize(2000, 1100)
    for port, parts, direction, zoom in (((0, .5), [(trimesh.load(folder / "pettenklip.stl"), blue)], (0, 0, 1), 1.0),
                                         ((.5, 1), full, (-.55, .3, 1), 1.2)):
        renderer = vtk.vtkRenderer()
        renderer.SetViewport(port[0], 0, port[1], 1)
        renderer.SetBackground(1, 1, 1)
        for mesh, color in parts:
            data = vtk.vtkPolyData()
            points, cells = vtk.vtkPoints(), vtk.vtkCellArray()
            for p in mesh.vertices:
                points.InsertNextPoint(p)
            for face in mesh.faces:
                cells.InsertNextCell(3, face.tolist())
            data.SetPoints(points)
            data.SetPolys(cells)
            normals = vtk.vtkPolyDataNormals()
            normals.SetInputData(data)
            normals.SetFeatureAngle(35)
            mapper = vtk.vtkPolyDataMapper()
            mapper.SetInputConnection(normals.GetOutputPort())
            actor = vtk.vtkActor()
            actor.SetMapper(mapper)
            actor.GetProperty().SetColor(*color)
            actor.GetProperty().SetAmbient(.25)
            renderer.AddActor(actor)
        camera = renderer.GetActiveCamera()
        camera.SetPosition(*direction)
        camera.SetFocalPoint(0, 0, 0)
        camera.SetViewUp(0, 1, 0)
        camera.ParallelProjectionOn()
        window.AddRenderer(renderer)
        renderer.ResetCamera()
        camera.Zoom(zoom)
        renderer.ResetCameraClippingRange()
    window.Render()
    grab = vtk.vtkWindowToImageFilter()
    grab.SetInput(window)
    writer = vtk.vtkPNGWriter()
    writer.SetFileName(str(target))
    writer.SetInputConnection(grab.GetOutputPort())
    writer.Write()


def main():
    args = parse_arguments(__doc__)
    with new_run(ROOT, args.naam) as staging:
        for name, make in klip.PARTS.items():
            stl = staging / f"{name}.stl"
            export_cad(make(), stl, stl.with_suffix(".step"))
            export_project(stl, TEMPLATE, stl.with_suffix(".3mf"))
            apply_settings(stl.with_suffix(".3mf"), FLAT_STRONG)
        if not check(staging):
            sys.exit("Controle mislukt; er is geen uitvoermap gemaakt.")
        print(f"petten in beeld: kleinste ruimte {caps_clear():.1f} mm")
        draw(staging / "pettenklip.png", staging)
        if args.slice:
            for name in klip.PARTS:
                print(f"{name}: {slice_project(staging / f'{name}.3mf')}", flush=True)


if __name__ == "__main__":
    main()