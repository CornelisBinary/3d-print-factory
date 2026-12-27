"""One-piece, stylized Viper GTS model in millimetres. Run build.py to export it."""

import cadquery as cq


STRIPE_DEPTH = 0.4
GLASS_DEPTH = 0.5
SEAM_DEPTH = 0.4
VENT_DEPTH = 1.2
GRILLE_DEPTH = 1.2
TAIL_LIGHT_DEPTH = 0.8
PLATE_DEPTH = 0.6
SPOKE_WIDTH = 1.2

# Nose to tail: X, rocker half-width, wheel-arch shoulder half-width, deck Z.
BODY = [
    (-46, 9.5, 11.0, 8.0),
    (-43, 12.4, 14.0, 9.8),
    (-36, 14.7, 16.4, 12.0),
    (-29, 14.8, 16.6, 13.2),
    (-19, 13.6, 15.1, 13.7),
    (-8, 13.1, 14.5, 14.2),
    (7, 13.3, 14.9, 13.8),
    (17, 14.4, 16.3, 14.0),
    (28, 15.5, 17.4, 14.4),
    (37, 15.2, 17.1, 13.4),
    (43, 13.7, 15.5, 13.0),
    (46, 12.4, 13.9, 12.1),
]
NOSE_X, TAIL_X = BODY[0][0], BODY[-1][0]


def section(x, outline):
    return cq.Wire.makePolygon([cq.Vector(x, y, z) for y, z in outline], close=True)


def symmetric_half(points):
    return points + [(-y, z) for y, z in reversed(points) if y > 0]


def body():
    profiles = []
    for x, sill, shoulder, deck in BODY:
        profiles.append(section(x, symmetric_half([
            (sill - 1.3, 0),
            (sill, 1.4),
            (shoulder, 5.6),
            (shoulder - 0.6, deck - 2.5),
            (shoulder - 2.1, deck - 0.6),
            (0, deck),
        ])))
    return cq.Solid.makeLoft(profiles, ruled=True)


def cabin():
    profiles = []
    for x, base, roof, top in [
        (-12, 11.2, 9.0, 14.5),
        (-3, 11.3, 8.2, 21.1),
        (3, 11.4, 7.8, 23.0),
        (13, 11.7, 8.1, 22.8),
        (19, 12.1, 8.9, 21.0),
        (30, 12.5, 10.1, 15.8),
        (33, 12.7, 10.8, 14.8),
    ]:
        profiles.append(section(x, symmetric_half([
            (base, 12.2),
            (base - 0.5, 14.1),
            (roof, top - 0.85),
            (roof * 0.53, top),
            (0, top - 0.36),
        ])))
    return cq.Solid.makeLoft(profiles, ruled=True)


def wheel(x, side, inner, outer, radius, z):
    direction = cq.Vector(0, side, 0)
    tire = cq.Solid.makeCylinder(radius, outer - inner, cq.Vector(x, side * inner, z), direction)
    tire = tire.chamfer(0.7, None, [e for e in tire.Edges() if e.geomType() == "CIRCLE"])
    seat = cq.Vector(x, side * (outer - 0.85), z)
    recess = cq.Solid.makeCone(radius * 0.57, radius * 0.57 + 0.85, 0.85, seat, direction)
    cap = cq.Solid.makeCylinder(radius * 0.23, 0.85, seat, direction)
    axis_end = seat + direction
    spokes = [
        cq.Solid.makeBox(SPOKE_WIDTH, 0.85, radius, cq.Vector(x - SPOKE_WIDTH / 2, min(seat.y, side * outer), z))
        .rotate(seat, axis_end, 72 * i)
        for i in range(5)
    ]
    return tire.cut(recess.cut(cap, *spokes))


def pocket(outline, floor, height):
    return cq.Workplane("XY").workplane(offset=floor).polyline(outline).close().extrude(height).val()


def side_prism(outline, side):
    """Extrude an X/Z outline from inside the body to beyond one flank."""
    wire = cq.Wire.makePolygon([cq.Vector(x, side * 5, z) for x, z in outline], close=True)
    return cq.Solid.extrudeLinear(wire, [], cq.Vector(0, side * 20, 0))


def engrave(shell, prism, inward):
    """Return the part of prism that lies less than `inward` below the shell surface."""
    return prism.cut(shell.translate(cq.Vector(*inward)))


def top_details(shell):
    stripes = [
        [(x1, 1.2 * s), (x2, 1.2 * s), (x2, 3.8 * s), (x1, 3.8 * s)]
        for x1, x2 in [(-47, -12.5), (-0.5, 17.5), (33.5, 47)]
        for s in (-1, 1)
    ]
    windscreen = [(-10.5, -7.8), (-10.5, 7.8), (-2, 6.4), (-2, -6.4)]
    rear_window = [(19, -6.6), (19, 6.6), (29.5, 8), (29.5, -8)]
    return [engrave(shell, pocket(outline, 6, 20), (0, 0, -STRIPE_DEPTH)) for outline in stripes] + [
        engrave(shell, pocket(outline, 14.6, 12), (0, 0, -GLASS_DEPTH))
        for outline in (windscreen, rear_window)
    ]


def side_details(shell):
    door_glass = [(-6.5, 15.4), (-2, 18.7), (3, 20.6), (12, 20.5), (12, 15.4)]
    quarter_glass = [(13.4, 15.4), (13.4, 20.3), (19, 18.5), (24.5, 15.6)]
    vent = [(-18.5, 5), (-19.5, 10), (-11, 10), (-13, 5)]
    door_seams = [[(x, 2.5), (x, 13), (x + 0.6, 13), (x + 0.6, 2.5)] for x in (-8, 13)]
    return [
        engrave(shell, side_prism(outline, s), (0, -s * depth, 0))
        for s in (-1, 1)
        for outline, depth in [
            (door_glass, GLASS_DEPTH), (quarter_glass, GLASS_DEPTH), (vent, VENT_DEPTH),
            *[(seam, SEAM_DEPTH) for seam in door_seams],
        ]
    ]


def end_details():
    grille = [
        cq.Solid.makeBox(GRILLE_DEPTH, 5.6, 1.4, cq.Vector(NOSE_X, y, z))
        for y in (-6.1, 0.5) for z in (1.8, 4.2)
    ]
    tail_lights = [
        cq.Solid.makeBox(TAIL_LIGHT_DEPTH, 4.4, 2.4, cq.Vector(TAIL_X - TAIL_LIGHT_DEPTH, y, 7))
        for y in (-11.8, 7.4)
    ]
    plate = cq.Solid.makeBox(PLATE_DEPTH, 8, 2.6, cq.Vector(TAIL_X - PLATE_DEPTH, -4, 3))
    return [*grille, *tail_lights, plate]


def build_viper():
    wheels = [
        wheel(x, side, inner, outer, radius, z)
        for x, inner, outer, radius, z in [
            (-29, 12.8, 18.7, 7.3, 4.9),
            (28, 13.2, 19.5, 7.7, 5.2),
        ]
        for side in (-1, 1)
    ]
    shell = body().fuse(cabin())
    shape = shell.fuse(*wheels)
    trim = cq.Solid.makeBox(110, 50, 6, cq.Vector(-55, -25, -6))
    lights = [
        pocket([(-42, 6.5 * s), (-41, 10.9 * s), (-34, 13.1 * s),
                (-35, 9.9 * s), (-38, 7.4 * s)], 9.25, 8)
        for s in (-1, 1)
    ]
    intake = pocket([(-31, -4.3), (-31, 4.3), (-26, 3.6), (-26, -3.6)], 12.25, 6)
    shape = shape.cut(trim, intake, *lights, *top_details(shell), *side_details(shell),
                      *end_details()).clean()
    assert shape.isValid() and len(shape.Solids()) == 1
    return shape.Solids()[0]
