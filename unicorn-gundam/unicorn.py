"""One-piece RX-0 Destroy Mode bust in millimetres. Run build.py to export it."""

from dataclasses import dataclass

import cadquery as cq


LINE_WIDTH = 1.0
LINE_DEPTH = 1.0
VENT_HEIGHT = 1.4
VENT_DEPTH = 1.5
MASK_VENT_HEIGHT = 1.1
MASK_VENT_DEPTH = 1.6
ARMOUR_EDGE = 0.7
FIN_BACK, FIN_FRONT = -10.0, -15.1


@dataclass(frozen=True)
class Front:
    """Tilted armour face: y at (x, z), with slopes dx and dz."""

    y: float
    x: float = 0
    z: float = 0
    dx: float = 0
    dz: float = 0

    def at(self, x, z):
        return self.y + self.dx * (x - self.x) + self.dz * (z - self.z)


def planar(points):
    return cq.Face.makeFromWires(cq.Wire.makePolygon(points, close=True))


def polyhedron(rings):
    """Close a stack of equal-length point rings with flat faces only."""
    rings = [[cq.Vector(*p) for p in ring] for ring in rings]
    faces = [planar(rings[0]), planar(rings[-1])]
    for low, high in zip(rings, rings[1:]):
        for i in range(len(low)):
            j = (i + 1) % len(low)
            a, b, c, d = low[i], low[j], high[j], high[i]
            normal = (b - a).cross(c - a)
            if abs(normal.dot(d - a)) < 1e-6 * normal.Length:
                faces.append(planar([a, b, c, d]))
            else:
                faces += [planar([a, b, c]), planar([a, c, d])]
    solid = cq.Solid.makeSolid(cq.Shell.makeShell(faces)).fix()
    if not solid.isValid() or solid.Volume() <= 0:
        raise ValueError("Invalid polyhedron")
    return solid


def ring(section, grow=0):
    """Chamfered rectangle: centre x, y, z, half width, half depth, corner."""
    x, y, z, w, d, c = section
    # The corner grows by 2 - sqrt(2), so diagonal faces move as far as straight ones.
    w, d, c = w + grow, d + grow, c + 0.5858 * grow
    return [(x + a, y + b, z) for a, b in [
        (-w + c, -d), (w - c, -d), (w, -d + c), (w, d - c),
        (w - c, d), (-w + c, d), (-w, d - c), (-w, -d + c)]]


def hull(*sections, grow=0):
    return polyhedron([ring(s, grow) for s in sections])


def prow(back, sweep, *sections):
    """Stack symmetric wedges: z, half width, front y, half width of the front.

    One sweep per part keeps the edges parallel, so every facet stays flat.
    """
    rings = []
    for z, w, front, n in sections:
        side = front + sweep * (w - n)
        rings.append([(-w, back, z), (-w, side, z), (-n, front, z), (n, front, z), (w, side, z), (w, back, z)])
    return polyhedron(rings)


def inset(outline, distance):
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(outline, outline[1:] + outline[:1]))
    sign = 1 if area > 0 else -1
    result = []
    for i, (x, z) in enumerate(outline):
        (px, pz), (nx, nz) = outline[i - 1], outline[(i + 1) % len(outline)]
        l1, l2 = ((x - px)**2 + (z - pz)**2)**0.5, ((nx - x)**2 + (nz - z)**2)**0.5
        ax, az = -sign * (z - pz) / l1, sign * (x - px) / l1
        bx, bz = -sign * (nz - z) / l2, sign * (nx - x) / l2
        scale = distance / (1 + ax * bx + az * bz)
        result.append((x + (ax + bx) * scale, z + (az + bz) * scale))
    return result


def armour(outline, back, front, edge=ARMOUR_EDGE):
    """Plate with one constant chamfer around its tilted front."""
    return polyhedron([
        [(x, back, z) for x, z in outline],
        [(x, front.at(x, z) + edge, z) for x, z in outline],
        [(x, front.at(x, z), z) for x, z in inset(outline, edge)],
    ])


def slot(outline, front, depth):
    """Cutter with a floor parallel to an armour face."""
    return polyhedron([[(x, front.at(x, z) + offset, z) for x, z in outline] for offset in (depth, -4)])


def box(x1, x2, y1, y2, z1, z2):
    return cq.Solid.makeBox(x2 - x1, y2 - y1, z2 - z1, cq.Vector(x1, y1, z1))


def side_slot(body, outline, depth):
    """Cut a Y/Z outline into the +X side of a body, following its surface."""
    cutter = polyhedron([[(x, y, z) for y, z in outline] for x in (0, 80)])
    return cutter.cut(body.translate(cq.Vector(-depth, 0, 0)))


def panel_lines(sections, *channels):
    """Hull with channels of constant depth that run around its corners."""
    frame = hull(*sections, grow=-LINE_DEPTH)
    return hull(*sections).cut(*[channel.cut(frame) for channel in channels])


def section_at(sections, z):
    for low, high in zip(sections, sections[1:]):
        if low[2] <= z <= high[2]:
            t = (z - low[2]) / (high[2] - low[2])
            return [a + t * (b - a) for a, b in zip(low, high)]
    raise ValueError(f"No section at z = {z}")


def ring_line(sections, z, y_min=-40, ceiling=LINE_DEPTH):
    """Horizontal channel cutter; its sloped ceiling prints without support.

    Where the body widens upwards the ceiling needs more height than the channel depth.
    """
    top = z + LINE_WIDTH
    core = polyhedron([
        ring(section_at(sections, z), -LINE_DEPTH),
        ring(section_at(sections, top), -LINE_DEPTH),
        ring(section_at(sections, top + ceiling)),
    ])
    return box(-70, 70, y_min, 40, z, top + ceiling).cut(core)


def reflected(*parts):
    return [copy for part in parts for copy in (part, part.mirror("YZ"))]


def symmetric(half):
    return half + [(-x, z) for x, z in reversed(half) if x > 0]


def plinth():
    return hull(
        (0, 0, 0, 26, 19, 6),
        (0, 0, 1.4, 27, 20, 6),
        (0, 0, 5.7, 27, 20, 6),
        (0, 0, 7.7, 24.8, 17.8, 5.5),
        (0, 0, 9, 22.8, 15.8, 5),
    )


def torso():
    core_sections = [
        (0, 0, 8, 17, 12.5, 4),
        (0, 0, 17, 16.5, 12.8, 4),
        (0, 0, 24, 19, 14.3, 4),
        (0, 0, 37, 27.5, 17.5, 6),
        (0, 0, 49, 34, 17.4, 6),
        (0, 0, 55, 31, 15, 6),
        (0, 0, 59, 20.5, 12, 4),
    ]
    core = panel_lines(
        core_sections,
        *reflected(box(9, 9 + LINE_WIDTH, 0, 30, 25, 45), box(18.6, 18.6 + LINE_WIDTH, -30, 30, 54.8, 70)),
    ).cut(ring_line(core_sections, 24, ceiling=2.2))
    collar = hull((0, 0, 56, 15.5, 13, 4), (0, 0, 59, 13.6, 12, 3.6), (0, 0, 60.4, 12.8, 11.4, 3.4)).cut(
        hull((0, 0, 59, 10.6, 10, 3), (0, 0, 62, 10.6, 10, 3)))

    cockpit_front = Front(-22.7)
    cockpit = armour(symmetric([(4.6, 42.4), (6.6, 45.6), (6.6, 52.4), (5, 57)]), -10, cockpit_front).cut(
        slot([(-8, 50.8), (0, 47), (8, 50.8), (8, 52), (0, 48.2), (-8, 52)], cockpit_front, VENT_DEPTH))

    breast_front = Front(-22.2, x=8, dx=0.16)
    vents = [
        slot([(11.4, z), (20.2, z + 1.2), (20.2, z + 1.2 + VENT_HEIGHT), (11.4, z + VENT_HEIGHT)],
             breast_front, VENT_DEPTH)
        for z in (42.6, 45.7, 48.8)
    ]
    seam = slot([(22.4, 38), (22.4 + LINE_WIDTH, 38), (26 + LINE_WIDTH, 56), (26, 56)], breast_front, LINE_DEPTH)
    breast = armour([(7.6, 42.2), (8, 51.6), (15.6, 54.6), (27.4, 54), (31.4, 48.6), (23.4, 41), (13.4, 38.6)],
                    -11.5, breast_front).cut(*vents, seam)

    ribs = armour([(10.2, 27.2), (10.2, 38.9), (13.4, 37), (21.8, 39), (22.9, 37.2), (16.6, 27.2)],
                  -10, Front(-18.8, z=32, dz=-0.2))
    hip = armour([(9, 12), (9, 23.8), (15, 23.8), (13, 17), (13, 12)], -9, Front(-15.4, z=19, dz=-0.1))
    belly = armour(symmetric([(6, 27.2), (9, 30.2), (9, 38.7), (5, 41.2)]), -10, Front(-20, z=33, dz=-0.18))
    waist = armour(symmetric([(5.8, 12), (7.8, 14), (7.8, 21.8), (5.8, 23.8)]), -9, Front(-16.2, z=19, dz=-0.1))
    return [core, collar, cockpit, belly, waist, *reflected(breast, ribs, hip)]


def shoulders():
    arm = hull((29.5, 0, 31, 4.2, 6.6, 2), (33, 0, 39, 7.2, 8.4, 2.6), (35, 0, 48, 8, 9, 3))
    shell_sections = [
        (36.6, 0, 38.8, 5, 9.6, 2.5),
        (40, 0, 47, 10.6, 12, 3.8),
        (41, 0, 55, 11.4, 14, 4),
        (40, 0, 60, 11.2, 12.2, 4),
        (37, 0, 63.8, 8.6, 8.6, 3),
    ]
    shell = hull(*shell_sections).cut(ring_line(shell_sections, 57.6))
    side_vents = [
        side_slot(shell, [(-5, z), (5, z), (5, z + VENT_HEIGHT), (-5, z + VENT_HEIGHT)], VENT_DEPTH)
        for z in (48.6, 51.6)
    ]
    face = Front(-15.4, z=55, dz=-0.24)
    outline = [(33.4, 45.6), (41.4, 45.6), (48.6, 50), (49.4, 56), (33, 56), (31.4, 53.2)]
    plate = armour(outline, -8, face)
    back_plate = armour(outline, -8, Front(-15, z=55, dz=-0.25)).mirror("XZ")
    front_vent = slot([(34.8, 49.6), (41, 49.6), (46.2, 52), (46.2, 52 + VENT_HEIGHT),
                       (41, 49.6 + VENT_HEIGHT), (34.8, 49.6 + VENT_HEIGHT)], face, VENT_DEPTH)
    return reflected(arm, shell.cut(*side_vents), plate.cut(front_vent), back_plate)


def helmet():
    neck = hull(
        (0, 0, 56, 8.2, 8.2, 2.5),
        (0, 0, 59, 8.6, 8.6, 2.3),
        (0, 0, 64, 7.8, 8.4, 2.3),
        (0, 0, 67, 9.5, 9, 3),
    )
    skull_sections = [
        (0, -1, 61, 6.3, 6.5, 2.4),
        (0, -0.3, 65, 10, 9, 3),
        (0, 0.5, 72, 13.1, 10.7, 4),
        (0, 1, 80.5, 13.7, 11.2, 4.3),
        (0, 1.4, 85.8, 11.4, 10.5, 4),
        (0, 2, 89, 8.2, 7, 3.4),
    ]
    socket = polyhedron([[(x, y, z) for x, z in symmetric(
        [(1.8, 69.8), (8.4, 70.6), (14.2, 75), (14.2, 78.4), (1.8, 74.4)])] for y in (-8.6, -20)])
    skull = panel_lines(skull_sections, *reflected(box(6.4, 6.4 + LINE_WIDTH, 4, 20, 73, 92))).cut(
        ring_line(skull_sections, 72.2, y_min=4, ceiling=1.4), socket)
    spine = hull(*skull_sections[2:-1], (0, 2, 89.9, 8.2, 7, 3.4), grow=0.9).intersect(box(-2.4, 2.4, -7, 20, 75, 92))

    eye = armour([(2.1, 70.9), (2.3, 72.7), (9.3, 75.2), (10.5, 74.6), (8.4, 72)], -7, Front(-11.4, x=2, dx=0.12), 0.3)
    brow = armour([(0.6, 73.2), (12.4, 77.3), (13.3, 81), (8.6, 82.4), (0.6, 81)], -5, Front(-13.8, dx=0.2))
    cheek = armour([(5.2, 62.6), (10.4, 64), (13.6, 67.4), (14.2, 75.4), (12.2, 75.2), (9.2, 71.2), (7.9, 70.7),
                    (6.9, 66.5)], -3, Front(-12.8, x=7, dx=0.26), 0.6)

    mask = prow(-6, 0.95, (62, 3.6, -14.2, 1.2), (66, 5.4, -15, 1.2), (70, 6.6, -14.6, 1.2))
    mask_vents = [
        polyhedron([[(x, y, z) for x, z in [
            (2, top - MASK_VENT_HEIGHT), (end, top - 1 - MASK_VENT_HEIGHT), (end, top - 1), (2, top)]]
            for y in (-6, -20)]).cut(mask.translate(cq.Vector(0, MASK_VENT_DEPTH, 0)))
        for top, end in ((69, 4.9), (66.8, 4.3))
    ]
    chin = prow(-8, 0.8, (61.7, 2.2, -14.8, 1.2), (63, 3, -16.4, 1.2), (65, 2.7, -16, 1.2))
    crest = prow(-5, 1, (73, 1.1, -12.8, 0.7), (76, 2.8, -16.6, 0.9), (81, 3.8, -16.8, 1), (86, 3, -13.6, 0.9),
                 (89.9, 2.4, -8.6, 0.9))
    fin = armour([(2, 76.4), (3, 83), (7.4, 83.4), (19.4, 100.4), (21.2, 103.4), (22.7, 103.4), (22.2, 98.8),
                  (14, 84), (7.2, 78.8)], FIN_BACK, Front(FIN_FRONT), 0.5)

    ear = hull(
        (12, 1, 65, 3, 5, 1.4),
        (13.4, 1.4, 70, 4.2, 6.2, 1.7),
        (13.8, 2, 77, 4.2, 6.8, 1.8),
        (12.8, 2.8, 82, 3, 5.6, 1.4),
    )
    ear = ear.cut(side_slot(ear, [(-1.6, 70.2), (3.6, 70.2), (5.4, 72.8), (5.4, 77.6), (-1.6, 77.6)], LINE_DEPTH))
    return [neck, skull, spine, mask.cut(*reflected(*mask_vents)), chin, crest,
            *reflected(eye, brow, cheek, fin, ear)]


def backpack():
    pack_sections = [
        (0, 8, 33, 9, 5.8, 2),
        (0, 15, 43, 11, 8.4, 3),
        (0, 15, 55, 11, 8.4, 3),
        (0, 13, 60, 8, 6, 2),
    ]
    pack = hull(*pack_sections).cut(ring_line(pack_sections, 55.4))
    vents = [box(-6.5, 6.5, 23.4 - VENT_DEPTH, 30, z, z + VENT_HEIGHT) for z in (44.4, 47.6, 50.8)]
    thruster_sections = [
        (15, 11, 34, 3.2, 4.6, 1.4),
        (16, 14, 41, 4.4, 6, 1.8),
        (17, 15, 51, 4.6, 6.4, 1.8),
        (17.6, 14, 59, 3.8, 5.4, 1.5),
    ]
    thruster = hull(*thruster_sections).cut(ring_line(thruster_sections, 51.4))
    return [pack.cut(*vents), *reflected(thruster)]


def build_bust():
    parts = [*torso(), *shoulders(), *helmet(), *backpack()]
    model = plinth().fuse(*parts).clean()
    if not model.isValid() or len(model.Solids()) != 1:
        raise ValueError("The bust must be a single valid solid")
    return model.Solids()[0]
