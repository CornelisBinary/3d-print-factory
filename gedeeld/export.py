"""File formats, preview and slicer estimate. Contains no design decisions; shared by the projects."""

import re
import subprocess
import tempfile
import zipfile
from pathlib import Path

import cadquery as cq
import trimesh
import vtk

from instellingen import STL_DELIVERY

SLICER = Path(r"C:\Program Files\ElegooSlicer\elegoo-slicer.exe")


def export_cad(model, stl, step):
    if not model.exportStl(str(stl), tolerance=STL_DELIVERY.tolerance, angularTolerance=STL_DELIVERY.angular, relative=False):
        raise OSError("STL export failed")
    cq.exporters.export(model, str(step))


def export_project(stl, template, target):
    """Put the new mesh in a copy of the slicer project template and keep its settings."""
    mesh = trimesh.load(stl)
    # The template places the mesh centre, not its underside, at half the model height.
    half_height = mesh.extents[2] / 2
    vertices = mesh.vertices - mesh.bounds.mean(axis=0)
    xml = "<vertices>\n{}\n</vertices>\n<triangles>\n{}\n</triangles>".format(
        "\n".join('<vertex x="{:.6f}" y="{:.6f}" z="{:.6f}"/>'.format(*v) for v in vertices),
        "\n".join('<triangle v1="{}" v2="{}" v3="{}"/>'.format(*f) for f in mesh.faces),
    )
    with zipfile.ZipFile(template) as source, zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as out:
        for name in source.namelist():
            data = source.read(name)
            if name.startswith("3D/Objects/"):
                text, count = re.subn(r"<vertices>.*</triangles>", lambda _: xml, data.decode(), flags=re.S)
                assert count == 1
                data = text.encode()
            elif name == "3D/3dmodel.model":
                text, count = re.subn(r'(<item [^>]*transform="1 0 0 0 1 0 0 0 1 \S+ \S+ )[^"]+"',
                                      lambda m: f'{m[1]}{half_height:.6f}"', data.decode())
                assert count == 1
                data = text.encode()
            elif name == "Metadata/model_settings.config":
                text = re.sub(r'(key="source_offset_z" value=")[^"]+', lambda m: f"{m[1]}{half_height:.6f}", data.decode())
                text = re.sub(r'(key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 )\S+', lambda m: f"{m[1]}{half_height:.6f}", text)
                text = re.sub(r'(key="(?:name|source_file)" value=")[^"]+\.stl', lambda m: m[1] + Path(stl).name, text)
                data = text.encode()
            out.writestr(name, data)


def render_preview(stl, target, color, views, zoom, shift):
    """Render two views above each other; shift moves the image vertically."""
    reader = vtk.vtkSTLReader()
    reader.SetFileName(str(stl))
    edges = vtk.vtkFeatureEdges()
    edges.SetInputConnection(reader.GetOutputPort())
    edges.SetFeatureAngle(28)
    edges.ColoringOff()
    window = vtk.vtkRenderWindow()
    window.SetOffScreenRendering(1)
    window.SetMultiSamples(8)
    window.SetSize(1400, 1300)
    for (low, high), position in zip(((0.5, 1), (0, 0.5)), views):
        mapper = vtk.vtkPolyDataMapper()
        mapper.SetInputConnection(reader.GetOutputPort())
        actor = vtk.vtkActor()
        actor.SetMapper(mapper)
        actor.GetProperty().SetColor(*color)
        actor.GetProperty().SetInterpolationToFlat()
        renderer = vtk.vtkRenderer()
        renderer.SetViewport(0, low, 1, high)
        renderer.SetBackground(0.97, 0.98, 1)
        renderer.AddActor(actor)
        edge_mapper = vtk.vtkPolyDataMapper()
        edge_mapper.SetInputConnection(edges.GetOutputPort())
        edge_mapper.ScalarVisibilityOff()
        edge_actor = vtk.vtkActor()
        edge_actor.SetMapper(edge_mapper)
        edge_actor.GetProperty().SetColor(*(c / 4 for c in color))
        edge_actor.GetProperty().SetLineWidth(2)
        edge_actor.GetProperty().LightingOff()
        renderer.AddActor(edge_actor)
        for light_position, intensity in [((0, -60, 200), 0.9), (position, 0.6)]:
            light = vtk.vtkLight()
            light.SetPosition(*light_position)
            light.SetFocalPoint(0, 0, 10)
            light.SetIntensity(intensity)
            renderer.AddLight(light)
        camera = renderer.GetActiveCamera()
        camera.SetPosition(*position)
        camera.SetFocalPoint(0, 0, 10)
        camera.SetViewUp(0, 0, 1)
        renderer.ResetCamera()
        camera.Zoom(zoom)
        camera.SetWindowCenter(0, shift)
        renderer.ResetCameraClippingRange()
        window.AddRenderer(renderer)
    window.Render()
    grab = vtk.vtkWindowToImageFilter()
    grab.SetInput(window)
    writer = vtk.vtkPNGWriter()
    writer.SetFileName(str(target))
    writer.SetInputConnection(grab.GetOutputPort())
    writer.Write()


def slice_project(project):
    """Slice offline; the temporary G-code is only read for time and material."""
    with tempfile.TemporaryDirectory() as folder:
        subprocess.run([str(SLICER), "--slice", "0", "--outputdir", folder, str(project)],
                       check=True, timeout=300, capture_output=True)
        gcode = (Path(folder) / "plate_1.gcode").read_text(encoding="utf-8", errors="replace")
    time = re.search(r"estimated printing time \(normal mode\) = (.+)", gcode).group(1)
    grams = re.search(r"total filament used \[g\] = ([\d.]+)", gcode).group(1)
    return f"ElegooSlicer: {time}, {grams} g"
