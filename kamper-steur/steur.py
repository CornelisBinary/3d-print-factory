"""Articulated Kampen sturgeon with a fillable bell, in millimetres. Run build.py to export it."""

from dataclasses import dataclass
from math import cos, radians, sin, sqrt

import cadquery as cq


@dataclass(frozen=True)
class Hinge:
    """Vertical hinge: the front link holds the pin, the rear link the cup around it."""
    x: float
    head_radius: float  # just wider than the body, so the rounded end turns freely


HINGES = [Hinge(40, 9.3), Hinge(64, 8.3), Hinge(85, 6.7)]
CLEARANCE = 0.4
SWING = 33  # degrees between the flanks; 30 usable plus margin
PIN_FOOT_RADIUS = 3.2
PIN_WAIST_RADIUS = 2.0
PIN_WAIST_Z = 3.5
CUP_RADIUS = 5.4

FIN_THICKNESS = 1.6
EYELET_HOLE_RADIUS = 1.6

BELL_RADIUS = 6.5
BELL_WALL = 1.1
BELL_SHOULDER_Z = 7.0
SOUND_SLOT = 1.2
LID_RADIAL_CLEARANCE = 0.1
LID_PLUG_HEIGHT = 2.0

# Snout to tail: X, belly half-width, flank half-width, back height.
BODY = [
    (0, 1.2, 1.8, 3.0),
    (8, 2.4, 3.6, 6.0),
    (18, 4.2, 6.2, 10.0),
    (27, 6.0, 8.2, 14.0),
    (40, 6.8, 9.0, 16.5),
    (52, 6.6, 8.6, 16.0),
    (64, 6.3, 8.0, 14.5),
    (76, 5.9, 7.0, 12.5),
    (85, 5.6, 6.4, 11.0),
    (96, 3.0, 4.0, 8.0),
    (102, 1.2, 1.6, 7.0),
]


def body_at(x):
    for a, b in zip(BODY, BODY[1:]):
        if a[0] <= x <= b[0]:
            t = (x - a[0]) / (b[0] - a[0])
            return tuple(p + (q - p) * t for p, q in zip(a[1:], b[1:]))
    raise ValueError(x)


def section(x, belly, flank, height):
    half = [(belly, 0), (flank, 0.4 * height), (0.7 * flank, 0.78 * height), (0.18 * flank, height)]
    outline = half + [(-y, z) for y, z in reversed(half)]
    return cq.Wire.makePolygon([cq.Vector(x, y, z) for y, z in outline], close=True)


def prism_xy(outline, z, height):
    wire = cq.Wire.makePolygon([cq.Vector(x, y, z) for x, y in outline], close=True)
    return cq.Solid.extrudeLinear(wire, [], cq.Vector(0, 0, height))


def prism_xz(outline, y, depth):
    wire = cq.Wire.makePolygon([cq.Vector(x, y, z) for x, z in outline], close=True)
    return cq.Solid.extrudeLinear(wire, [], cq.Vector(0, depth, 0))


def revolved(x, profile):
    turned = cq.Workplane("XZ").polyline(profile).close().revolve(360, (0, 0, 0), (0, 1, 0)).val()
    return turned.translate(cq.Vector(x, 0, 0))


def cylinder(radius, height, x, y, z):
    return cq.Solid.makeCylinder(radius, height, cq.Vector(x, y, z))


def back_plate(x):
    """One bony plate on the ridge of the back."""
    _, _, height = body_at(x)

    def diamond(length, width, z):
        points = [(x - length, 0), (x, width), (x + length, 0), (x, -width)]
        return cq.Wire.makePolygon([cq.Vector(a, b, z) for a, b in points], close=True)

    return cq.Solid.makeLoft([diamond(2.6, 2.2, height - 0.8), diamond(0.5, 0.4, height + 1.8)], ruled=True)


def side_plate(x, side):
    """One bony plate on the flank; its underside stays steeper than 45 degrees."""
    _, flank, height = body_at(x)
    z = 0.4 * height

    def diamond(length, rise, y):
        points = [(x - length, z), (x, z + rise), (x + length, z), (x, z - rise)]
        return cq.Wire.makePolygon([cq.Vector(a, side * y, b) for a, b in points], close=True)

    return cq.Solid.makeLoft([diamond(2.4, 2.6, flank - 1), diamond(0.4, 0.3, flank + 1)], ruled=True)


def collar():
    sections = []
    for x in (29, 33):
        belly, flank, height = body_at(x)
        sections.append(section(x, belly + 0.8, flank + 0.8, height + 0.8))
    return cq.Solid.makeLoft(sections, ruled=True)


def body():
    shape = cq.Solid.makeLoft([section(*row) for row in BODY], ruled=True)
    gills = [
        prism_xz([(25, 2.5), (26.6, 6), (25.6, 10.5), (26.5, 10.5), (27.5, 6), (25.9, 2.5)], side * 3, side * 12)
        .cut(shape.translate(cq.Vector(0, -side * 0.6, 0)))
        for side in (-1, 1)
    ]
    eyes = []
    for side in (-1, 1):
        _, flank, height = body_at(17)
        eyes.append(cq.Solid.makeCone(1.6, 0.9, 2.2, cq.Vector(17, side * (0.84 * flank - 1.2), 0.62 * height),
                                      cq.Vector(0, side, 0)))
    plates = [back_plate(x) for x in (37, 43.5, 54, 60.5, 67, 76.5, 82.5, 88)]
    plates += [side_plate(x, side) for x in (47, 52.5, 58, 70, 75.5, 91) for side in (-1, 1)]
    return shape.cut(*gills).fuse(collar(), *eyes, *plates)


def pin(hinge):
    top = hinge.head_radius
    return revolved(hinge.x, [
        (0, 0), (PIN_FOOT_RADIUS, 0), (PIN_WAIST_RADIUS, PIN_WAIST_Z),
        (top, PIN_WAIST_Z + top - PIN_WAIST_RADIUS), (top, 40), (0, 40),
    ])


def pin_clearance(hinge):
    """The pin grown by CLEARANCE, measured square to its surfaces."""
    slope = (PIN_FOOT_RADIUS - PIN_WAIST_RADIUS) / PIN_WAIST_Z
    foot = PIN_FOOT_RADIUS + CLEARANCE * sqrt(1 + slope ** 2)
    cone = PIN_WAIST_RADIUS - PIN_WAIST_Z + CLEARANCE * sqrt(2)  # radius of the 45-degree cone at Z = 0
    waist_z = (foot - cone) / (1 + slope)
    top = hinge.head_radius + CLEARANCE
    # The wider mouth keeps a squashed first layer from welding the pin to the cup.
    return revolved(hinge.x, [
        (0, -1), (foot + 0.4, -1), (foot + 0.4, 0), (foot - slope * 0.5, 0.5),
        (cone + waist_z, waist_z), (top, top - cone), (top, 40), (0, 40),
    ])


def sector(hinge, direction):
    """Everything in front of (-1) or behind (+1) the hinge, minus room to swing."""
    s, c = sin(radians(SWING / 2)), cos(radians(SWING / 2))
    x = hinge.x
    return prism_xy([
        (x, 0), (x + direction * 60 * s, 60 * c), (x + direction * 200, 60 * c),
        (x + direction * 200, -60 * c), (x + direction * 60 * s, -60 * c),
    ], -1, 60)


def link(shape, front, rear):
    """Cut one link from the body between its front and rear hinge."""
    part = shape
    if front:
        part = part.intersect(sector(front, 1))
    if rear:
        part = part.intersect(sector(rear, -1))
        reach = CUP_RADIUS + CLEARANCE
        room = cylinder(reach, 1 + PIN_WAIST_Z + reach - PIN_WAIST_RADIUS, rear.x, 0, -1)
        part = part.cut(room.cut(pin(rear))).fuse(shape.intersect(pin(rear)))
    if front:
        part = part.fuse(cylinder(CUP_RADIUS, PIN_WAIST_Z + CUP_RADIUS, front.x, 0, 0)).cut(pin_clearance(front))
    return part


def mirrored(outline, height):
    return [prism_xy([(x, side * y) for x, y in outline], 0, height) for side in (-1, 1)]


def head_extras():
    barbels = [
        *mirrored([(8, 1), (9.4, 1), (12.4, 8), (11, 8)], 1.4),
        *mirrored([(11.5, 1), (12.9, 1), (15.9, 9), (14.5, 9)], 1.4),
    ]
    fins = mirrored([(33.8, 5), (37, 6.5), (47, 21), (43.5, 21.5)], FIN_THICKNESS)
    tab = prism_xy([(28, 5), (34, 5), (34, 12.5), (28, 12.5)], 0, 2.6).fuse(cylinder(3, 2.6, 31, 12.5, 0))
    return [*barbels, *fins, tab]


def tail_extras():
    tail = prism_xz([(96, 0), (110, 0), (107.5, 5), (120, 20), (120, 22), (116.5, 22), (103, 7.5), (96, 6.5)], -1.2, 2.4)
    back_fin = prism_xz([(93, 7), (96.5, 13.5), (101, 14), (99, 6)], -1, 2)
    return [tail, back_fin]


def build_fish():
    shape = body()
    fronts = [None, *HINGES]
    rears = [*HINGES, None]
    extras = {
        0: head_extras(),
        2: mirrored([(74, 4), (79, 4), (84, 13), (81, 13.5)], FIN_THICKNESS),
        3: tail_extras(),
    }
    links = []
    for i, (front, rear) in enumerate(zip(fronts, rears)):
        part = link(shape, front, rear)
        if i in extras:
            part = part.fuse(*extras[i])
        if i == 0:
            part = part.cut(cylinder(EYELET_HOLE_RADIUS, 10, 31, 12.5, -1))
        links.append(single_solid(part.clean(), f"schakel {i + 1}"))
    return links


def build_bell():
    """Bell with its mouth on the bed; the chamber roof is a self-supporting cone."""
    inner = BELL_RADIUS - BELL_WALL
    inner_shoulder = BELL_SHOULDER_Z - BELL_WALL * (sqrt(2) - 1)
    shell = revolved(0, [(0, 0), (BELL_RADIUS, 0), (BELL_RADIUS, BELL_SHOULDER_Z),
                         (2.2, BELL_SHOULDER_Z + BELL_RADIUS - 2.2), (0, BELL_SHOULDER_Z + BELL_RADIUS - 2.2)])
    chamber = revolved(0, [(0, -1), (inner + 0.3, -1), (inner + 0.3, 0), (inner, 0.4), (inner, inner_shoulder),
                           (1.6, inner_shoulder + inner - 1.6), (0, inner_shoulder + inner - 1.6)])
    eye = cq.Vector(0, -1.2, 14.2)
    along = cq.Vector(0, 1, 0)
    tab = cq.Solid.makeBox(6, 2.4, 3.4, cq.Vector(-3, -1.2, 10.8)).fuse(cq.Solid.makeCylinder(3, 2.4, eye, along))
    hole = cq.Solid.makeCylinder(EYELET_HOLE_RADIUS, 4, eye - along, along)
    slots = [
        cq.Solid.makeBox(20, SOUND_SLOT, 5, cq.Vector(-10, -SOUND_SLOT / 2, 3.2)).rotate(
            cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), angle)
        for angle in (45, 135)
    ]
    return single_solid(shell.fuse(tab).cut(chamber, hole, *slots).clean(), "klokje")


def build_lid():
    plug = BELL_RADIUS - BELL_WALL - LID_RADIAL_CLEARANCE
    top = 1.2 + LID_PLUG_HEIGHT
    return single_solid(revolved(0, [(0, 0), (BELL_RADIUS, 0), (BELL_RADIUS, 1.2), (plug, 1.2),
                                     (plug, top - 0.4), (plug - 0.4, top), (0, top)]), "dekseltje")


def single_solid(shape, name):
    if not shape.isValid() or len(shape.Solids()) != 1:
        raise ValueError(f"{name}: verwacht een geldige solid, kreeg {len(shape.Solids())}")
    return shape.Solids()[0]


def build_plate():
    """All parts in print position: four links, bell and lid."""
    return [
        *build_fish(),
        build_bell().translate(cq.Vector(66, -25, 0)),
        build_lid().translate(cq.Vector(86, -25, 0)),
    ]
