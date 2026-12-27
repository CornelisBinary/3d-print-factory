"""Beeldblad van een figuur: voor, driekwart, achter, bewogen stand en printkleuren."""
import numpy as np
import vtkmodules.vtkRenderingOpenGL2  # noqa: F401
from PIL import Image, ImageDraw, ImageFont
from vtkmodules.util.numpy_support import vtk_to_numpy
from vtkmodules.vtkCommonMath import vtkMatrix4x4
from vtkmodules.vtkFiltersCore import vtkMassProperties
from vtkmodules.vtkRenderingCore import vtkActor, vtkLight, vtkPolyDataMapper, vtkRenderer, vtkRenderWindow, vtkWindowToImageFilter

from figuurset.sdf import mesh

BACKDROP = (236, 233, 228)


def rgb(code):
    return [int(code[i:i + 2], 16) / 255 for i in (1, 3, 5)]


def build(parts, voxel):
    return {name: {zone: mesh(f, bounds, voxel) for zone, f in zones.items()}
            for name, (zones, bounds) in parts.items()}


def points(poly, m):
    return vtk_to_numpy(poly.GetPoints().GetData()) @ m[:3, :3].T + m[:3, 3]


def grounded(meshes, pose):
    low = min(points(poly, pose[n])[:, 2].min() for n in meshes for poly in meshes[n].values())
    lift = np.eye(4)
    lift[2, 3] = -low
    return {n: lift @ m for n, m in pose.items()}


def shot(meshes, pose, colours, azimuth, size, centre, height, elevation=6):
    ren = vtkRenderer()
    ren.SetBackground([c / 255 for c in BACKDROP])
    for name, zones in meshes.items():
        m = vtkMatrix4x4()
        m.DeepCopy(pose[name].ravel())
        for zone, poly in zones.items():
            mapper = vtkPolyDataMapper()
            mapper.SetInputData(poly)
            actor = vtkActor()
            actor.SetMapper(mapper)
            actor.SetUserMatrix(m)
            pr = actor.GetProperty()
            pr.SetColor(rgb(colours(name, zone)))
            pr.SetAmbient(0.42)
            pr.SetDiffuse(0.78)
            pr.SetSpecular(0.10)
            pr.SetSpecularPower(22)
            ren.AddActor(actor)
    a, e = np.radians(azimuth), np.radians(elevation)
    look = np.array([np.sin(a) * np.cos(e), -np.cos(a) * np.cos(e), np.sin(e)])
    cam = ren.GetActiveCamera()
    cam.SetFocalPoint(centre)
    cam.SetPosition(*(np.array(centre) + look * 620))
    cam.SetViewUp(0, 0, 1)
    cam.SetViewAngle(2 * np.degrees(np.arctan(height / 2 / 620)))
    right = np.cross((0, 0, 1), look)
    for pos, power in ((look * 2 - right * 1.6 + (0, 0, 2.2), 0.80), (look + right * 2.5, 0.28), (-look + (0, 0, 1.5), 0.25)):
        light = vtkLight()
        light.SetPosition(*(pos * 300))
        light.SetFocalPoint(0, 0, 0)
        light.SetIntensity(power)
        ren.AddLight(light)
    ren.SetUseSSAO(True)
    ren.SetSSAORadius(9)
    ren.SetSSAOBias(0.4)
    ren.SetSSAOKernelSize(160)
    ren.SetSSAOBlur(True)
    win = vtkRenderWindow()
    win.SetOffScreenRendering(True)
    win.SetMultiSamples(0)
    win.SetSize(size[0] * 2, size[1] * 2)
    win.AddRenderer(ren)
    ren.ResetCameraClippingRange()
    win.Render()
    grab = vtkWindowToImageFilter()
    grab.SetInput(win)
    grab.ReadFrontBufferOff()
    grab.Update()
    out = grab.GetOutput()
    w, h, _ = out.GetDimensions()
    px = vtk_to_numpy(out.GetPointData().GetScalars()).reshape(h, w, 3)[::-1]
    return Image.fromarray(px.copy()).resize(size, Image.LANCZOS)


def balance(meshes, pose):
    """Zwaartepunt (volume van losse zones, dus bij benadering) en steunvlak in y."""
    total, moment, soles = 0, 0, []
    for name, zones in meshes.items():
        for poly in zones.values():
            pr = vtkMassProperties()
            pr.SetInputData(poly)
            p = points(poly, pose[name])
            total += pr.GetVolume()
            moment = moment + pr.GetVolume() * (p.min(0) + p.max(0)) / 2
            soles.append(p[p[:, 2] < 0.3])
    soles = np.concatenate(soles)
    c = moment / total
    return f"zwaartepunt x {c[0]:.1f} y {c[1]:.1f}; steun x {soles[:, 0].min():.1f}..{soles[:, 0].max():.1f} y {soles[:, 1].min():.1f}..{soles[:, 1].max():.1f}"


def sheet(title, meshes, neutral, moved, colours, printed, path, centre=(0, 2, 66), height=146, size=(560, 900), views=None, moved_centre=None):
    neutral, moved = grounded(meshes, neutral), grounded(meshes, moved)
    art = lambda name, zone: colours[zone]
    flat = lambda name, zone: printed[name]
    views = views or [
        ("Voor", neutral, art, 0), ("Driekwart", neutral, art, 38), ("Achter", neutral, art, 180),
        ("Armen en benen gedraaid", moved, art, 48, moved_centre or centre, height), ("Eén kleur per printdeel", neutral, flat, 20)]
    page = Image.new("RGB", (size[0] * len(views), size[1] + 110), BACKDROP)
    draw = ImageDraw.Draw(page)
    font = lambda n: ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", n)
    draw.text((32, 14), title, fill=(50, 46, 60), font=font(38))
    for i, (label, pose, paint, azimuth, *frame) in enumerate(views):
        c, h = frame or (centre, height)
        page.paste(shot(meshes, pose, paint, azimuth, size, c, h), (i * size[0], 70))
        draw.text(((i + .5) * size[0], size[1] + 84), label, fill=(90, 86, 98), font=font(24), anchor="mm")
    page.save(path)
