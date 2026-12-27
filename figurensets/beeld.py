"""Overview images of STL files: one row per view, figures side by side."""

import math

import vtk


def render(rows, target, width=1800, row_height=620):
    """rows: list of lists with (stl path, turn in degrees); every row keeps one common scale."""
    window = vtk.vtkRenderWindow()
    window.SetOffScreenRendering(1)
    window.SetMultiSamples(8)
    window.SetSize(width, row_height * len(rows))
    for number, row in enumerate(rows):
        renderer = vtk.vtkRenderer()
        renderer.SetViewport(0, 1 - (number + 1) / len(rows), 1, 1 - number / len(rows))
        renderer.SetBackground(0.97, 0.97, 0.98)
        cursor, high = 0.0, 0.0
        for path, turn in row:
            reader = vtk.vtkSTLReader()
            reader.SetFileName(str(path))
            transform = vtk.vtkTransform()
            transform.RotateZ(turn)
            turned = vtk.vtkTransformPolyDataFilter()
            turned.SetInputConnection(reader.GetOutputPort())
            turned.SetTransform(transform)
            turned.Update()
            bounds = turned.GetOutput().GetBounds()
            edges = vtk.vtkFeatureEdges()
            edges.SetInputConnection(turned.GetOutputPort())
            edges.SetFeatureAngle(38)
            edges.ColoringOff()
            for source, color, lines in ((turned, (0.80, 0.81, 0.84), False), (edges, (0.25, 0.26, 0.32), True)):
                mapper = vtk.vtkPolyDataMapper()
                mapper.SetInputConnection(source.GetOutputPort())
                mapper.ScalarVisibilityOff()
                actor = vtk.vtkActor()
                actor.SetMapper(mapper)
                actor.SetPosition(cursor - bounds[0], 0, 0)
                actor.GetProperty().SetColor(*color)
                if lines:
                    actor.GetProperty().LightingOff()
                    actor.GetProperty().SetLineWidth(1.3)
                renderer.AddActor(actor)
            cursor += bounds[1] - bounds[0] + 7
            high = max(high, bounds[5])
        middle = (cursor - 7) / 2
        for position, strength in (((-120, -200, 220), 0.85), ((200, -160, 60), 0.35)):
            light = vtk.vtkLight()
            light.SetPosition(middle + position[0], position[1], position[2])
            light.SetFocalPoint(middle, 0, high / 2)
            light.SetIntensity(strength)
            renderer.AddLight(light)
        camera = renderer.GetActiveCamera()
        camera.ParallelProjectionOn()
        tilt = math.radians(12)
        camera.SetFocalPoint(middle, 0, high / 2)
        camera.SetPosition(middle, -400 * math.cos(tilt), high / 2 + 400 * math.sin(tilt))
        camera.SetViewUp(0, 0, 1)
        camera.SetParallelScale(max(high * 0.62, cursor * row_height / width * 0.52))
        renderer.ResetCameraClippingRange()
        window.AddRenderer(renderer)
    window.Render()
    grab = vtk.vtkWindowToImageFilter()
    grab.SetInput(window)
    grab.ReadFrontBufferOff()
    writer = vtk.vtkPNGWriter()
    writer.SetFileName(str(target))
    writer.SetInputConnection(grab.GetOutputPort())
    writer.Write()
