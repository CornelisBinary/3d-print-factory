"""Stylized RX-0 Destroy Mode bust, modelled in millimetres for FDM."""

from pathlib import Path

import cadquery as cq


ROOT = Path(__file__).resolve().parent


def xy_section(x, y, z, w, d, c):
    corners = [
        (-w+c, -d), (w-c, -d), (w, -d+c), (w, d-c),
        (w-c, d), (-w+c, d), (-w, d-c), (-w, -d+c),
    ]
    return cq.Wire.makePolygon([cq.Vector(x + a, y + b, z) for a, b in corners], close=True)


def hull(*sections):
    return cq.Solid.makeLoft([xy_section(*s) for s in sections], ruled=True)


def plate(outline, back, front, bevel=0.08):
    # A smaller outer outline leaves a chamfer around each armour panel.
    cx = sum(x for x, _ in outline) / len(outline)
    cz = sum(z for _, z in outline) / len(outline)
    inner = cq.Wire.makePolygon([cq.Vector(x, back, z) for x, z in outline], close=True)
    outer = cq.Wire.makePolygon([
        cq.Vector(x + (cx - x) * bevel, front, z + (cz - z) * bevel)
        for x, z in outline
    ], close=True)
    return cq.Solid.makeLoft([inner, outer], ruled=True)


def reflected(*parts):
    return [copy for part in parts for copy in (part, part.mirror("YZ"))]


def plinth():
    return hull(
        (0, 0, 0, 26, 19, 6),
        (0, 0, 1.4, 27, 20, 6),
        (0, 0, 5.7, 27, 20, 6),
        (0, 0, 7.7, 24.8, 17.8, 5.5),
        (0, 0, 9, 22.8, 15.8, 5),
    )


def torso():
    core = hull(
        (0, 0, 8, 17, 12.5, 4),
        (0, 0, 17, 16.5, 12.8, 4),
        (0, 0, 24, 19, 14.3, 4),
        (0, 0, 37, 27.5, 17.5, 6),
        (0, 0, 49, 34, 17.4, 6),
        (0, 0, 55, 31, 15, 6),
        (0, 0, 59, 20.5, 12, 4),
    )
    sternum = plate([(-5, 44), (-8.5, 52), (-6, 58), (6, 58), (8.5, 52), (5, 44)], -10, -19.8)
    abdomen = plate([(-6, 16), (-9, 21), (-8, 31), (0, 37), (8, 31), (9, 21), (6, 16)], -9, -17.2)
    band = plate([(10, 29), (24, 37), (22, 43), (8, 38)], -11, -19.2)
    breast = plate([(7, 42), (7.8, 50.8), (16, 54), (27, 53.5), (31.3, 48), (23, 41), (13, 38)],
                   -11.5, -22.7)
    collar = plate([(9, 54.7), (19, 57.8), (27, 56.5), (27.8, 52), (17, 52.9), (9.9, 51.8)],
                   -8.5, -16.2)
    flank = plate([(11, 16), (11.5, 24), (17, 30), (20.8, 27), (18.6, 20), (15, 16)],
                  -8, -15.8)
    return [core, sternum, abdomen, *reflected(band, breast, collar, flank)]


def shoulders():
    joint = hull(
        (29, 0, 31, 3.5, 7, 2),
        (33, 0, 39, 8, 10.5, 3),
        (35, 0, 48, 10.5, 11, 3.5),
        (35, 0, 54, 10, 10, 3),
    )
    armour = hull(
        (37, 0, 38.5, 4.3, 7.5, 2),
        (39, 0, 47, 9.5, 10.5, 3.8),
        (41, 0, 55, 11.4, 14, 4),
        (40, 0, 60, 11.8, 12, 4),
        (35.8, 0, 63.8, 8.6, 8.2, 3),
    )
    front_shell = plate([(33, 45), (39, 44), (49, 50.8), (51, 57.5), (44.7, 60),
                         (35, 60), (30.8, 55.5)], -6.5, -15.2, .13)
    low_shell = plate([(35, 36), (42, 40), (47, 47.2), (42.5, 49.2), (35, 43)], -6, -12.2)
    side_tab = hull(
        (47, 0, 45, 1.8, 4, 0.6),
        (49, 0, 51, 3.3, 6.5, 1.1),
        (48.5, 0, 55.5, 3.4, 6.5, 1.1),
    )
    return reflected(joint, armour, front_shell, low_shell, side_tab)


def helmet():
    neck = hull(
        (0, 0, 56, 8.2, 8.2, 2.5),
        (0, 0, 59, 8.6, 8.6, 2.3),
        (0, 0, 64, 7.8, 8.4, 2.3),
        (0, 0, 67, 9.5, 9, 3),
    )
    skull = hull(
        (0, -1, 61, 6.3, 6.5, 2.4),
        (0, -0.3, 65, 10, 9, 3),
        (0, 0.5, 72, 13.1, 10.7, 4),
        (0, 1, 80.5, 13.7, 11.2, 4.3),
        (0, 1.4, 85.8, 11.4, 10.5, 4),
        (0, 2, 89, 8.2, 7, 3.4),
    )
    cheek = plate([(4, 62.5), (9.8, 63.9), (13.3, 66.8), (14.5, 74.8),
                   (11, 76.4), (7.7, 73.5), (7.4, 69), (3.5, 66.7)],
                  -4.0, -13.0)
    temple = hull(
        (11.5, 0.5, 65.6, 2.9, 5, 1.2),
        (13.1, 1, 70.2, 4, 6, 1.5),
        (13.8, 2.1, 76.2, 4.1, 6.8, 1.7),
        (12.6, 3.0, 81.2, 2.9, 5.6, 1.3),
    )
    mask = plate([(-3.7, 63.2), (-5.5, 67.4), (-7.2, 71.7), (-3.6, 73.3), (0, 74),
                  (3.6, 73.3), (7.2, 71.7), (5.5, 67.4), (3.7, 63.2), (0, 61.8)],
                 -6.0, -13.2)
    jaw = plate([(-2.7, 62.2), (-2.6, 66), (0, 67.2), (2.6, 66), (2.7, 62.2), (0, 61.5)],
                -10.5, -15.3)
    brow = plate([(1.2, 73.6), (6.5, 74.3), (12.4, 76.9), (12, 80), (7.6, 81), (2, 79.2)],
                 -6.5, -13.5)
    crest = plate([(-2.8, 75.1), (-4.3, 81), (-2.7, 85.8), (0, 89.5), (2.7, 85.8),
                   (4.3, 81), (2.8, 75.1), (0, 73.4)], -5.5, -15.2)
    v_fin = plate([(1.2, 76), (3.2, 83), (7.6, 83.2), (19.8, 100.5),
                   (22.4, 103.4), (21.4, 98.6), (13.5, 84.4), (6.8, 79.4)],
                  -10.1, -14.6, .04)
    return [neck, skull, mask, jaw, crest, *reflected(cheek, temple, brow, v_fin)]


def backpack():
    thruster = hull(
        (14, 11, 34, 3.5, 4.6, 1.8),
        (15, 14, 41, 4.8, 6, 2),
        (16, 15, 51, 5, 6.9, 2),
        (17, 14, 59, 4.2, 5.6, 1.7),
    )
    pack = hull(
        (0, 11, 35, 9, 5.8, 2),
        (0, 15, 43, 11, 8.4, 3),
        (0, 15, 55, 11, 8.4, 3),
        (0, 13, 60, 8, 6, 2),
    )
    return [pack, *reflected(thruster)]


def grooves():
    chest = [
        plate([(12.7, z), (21.6, z + 0.5), (23.5, z + 1.9), (13.1, z + 1.4)], -21.2, -25, 0)
        for z in (43.2, 45.5, 47.8)
    ]
    shoulder = plate([(34, 53.4), (39, 53.4), (46.8, 56.7), (47, 55.15),
                      (39.3, 51.85), (34, 51.85)], -13.6, -18, 0)
    eye = plate([(2.55, 72), (8.7, 73.3), (10.9, 74.7), (8.6, 72.15), (3.3, 70.55)],
                -11.5, -16, 0)
    mask_vent = plate([(2.4, 67.4), (5.6, 68.6), (5.4, 67.4), (2.3, 66.2)], -11.8, -14.6, 0)
    back = [
        plate([(-6, z), (6, z), (6, z + 1.3), (-6, z + 1.3)], 22, 26, 0)
        for z in (45, 47.8, 50.6)
    ]
    return [*reflected(*chest, shoulder, eye, mask_vent), *back]


def build_bust():
    parts = [*torso(), *shoulders(), *helmet(), *backpack()]
    model = plinth().fuse(*parts).cut(*grooves()).clean()
    if not model.isValid() or len(model.Solids()) != 1:
        raise ValueError("The bust must be a single valid solid")
    return model.Solids()[0]


if __name__ == "__main__":
    model = build_bust()
    if not model.exportStl(str(ROOT / "Unicorn-Gundam.stl"), tolerance=0.04,
                           angularTolerance=0.14, relative=False):
        raise OSError("STL export failed")
    cq.exporters.export(model, str(ROOT / "Unicorn-Gundam.step"))
