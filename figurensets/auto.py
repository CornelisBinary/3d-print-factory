"""The black car of VEERWEG: a squat crossover of our own shape. Millimetres; front is -Y, tyres on z=0."""

import math
from functools import lru_cache

import cadquery as cq

from bouwstenen import cut, hull, join, loft, mirror, oval, prism, rectangle, rod, strip

# (y, half width, underside, top)
BODY = [(-35.6, 16.2, 5.6, 22.4), (-34.4, 18.4, 5.2, 24.4), (-30.5, 20.4, 5, 26.2), (-23, 21.0, 5, 27.2),
        (-12, 20.5, 5, 27.8), (2, 20.0, 5, 28.4), (15, 20.3, 5, 29.3), (25, 20.5, 5, 29.8), (31.2, 19.8, 5, 29.4),
        (34.2, 18.4, 5.2, 28.2), (35.4, 16.8, 5.6, 26.8)]
# (z, half width, windscreen, rear window)
CABIN = [(25, 18.6, -15.5, 36.0), (28, 18.3, -11.5, 35.4), (32, 17.4, -5.5, 33.8), (36, 16.2, 0.5, 31.6),
         (39, 14.6, 5.5, 29.4), (40.6, 12.6, 9.0, 27.4), (41.3, 9.5, 12.5, 24.5)]
BODY_FORM = {"axis": "y", "power": 4.2}
CABIN_FORM = {"axis": "z", "power": 4.5}

AXLES = (-21.2, 21.6)
AXLE_Z = 8.2
TYRE = 8.7
WELL = 10.0
ARCH = 12.9
WHEEL_OUT, WHEEL_IN = 21.8, 11.0

DETAIL = 0.9
CLADDING = 1.1
SEAM = 0.95

GLYPHS = {
    "V": [[(0, 4.2), (1.3, 0.3)], [(2.6, 4.2), (1.3, 0.3)]],
    "E": [[(0.45, 0), (0.45, 4.2)], [(0, 0.45), (2.6, 0.45)], [(0, 2.1), (2.4, 2.1)], [(0, 3.75), (2.6, 3.75)]],
    "R": [[(0.45, 0), (0.45, 4.2)], [(0, 3.75), (2.6, 3.75)], [(2.15, 4.2), (2.15, 1.7)], [(0, 1.95), (2.6, 1.95)],
          [(1.1, 1.95), (2.2, 0)]],
    "4": [[(1.95, 0), (1.95, 4.2)], [(0, 1.25), (2.8, 1.25)], [(1.8, 4.1), (0.4, 1.2)]],
    "2": [[(0, 3.75), (2.6, 3.75)], [(2.15, 4.2), (2.15, 1.9)], [(0, 2.1), (2.6, 2.1)], [(0.45, 2.3), (0.45, 0)],
          [(0, 0.45), (2.6, 0.45)]],
}


def plate(z, face, side):
    """Number plate with raised letters; `side` is -1 at the front and 1 at the rear."""
    parts = [prism(rectangle(0, z, 24.6, 6.2), face - side * 1.5, face + side * 1.0)]
    x = -10.7
    for letter in "VEER 42":
        if letter == " ":
            x += 1.6
            continue
        for a, b in GLYPHS[letter]:
            outline = [(-side * (x + u), z - 2.1 + v) for u, v in strip([a, b], 0.9)]
            parts.append(prism(outline, face + side * 0.5, face + side * 1.8))
        x += 3.45
    return parts


def wheel():
    y = 0
    tyre = cq.Workplane("YZ", origin=(WHEEL_IN, y, AXLE_Z)).circle(TYRE).extrude(WHEEL_OUT - WHEEL_IN)
    tyre = tyre.faces(">X").edges().fillet(1.3).val()
    rim = cq.Solid.makeCone(5.4, 6.0, 1.5, cq.Vector(WHEEL_OUT - 1.4, y, AXLE_Z), cq.Vector(1, 0, 0))
    grooves = []
    for i in range(20):
        a = 2 * math.pi * (i + 0.5) / 20
        block = cq.Workplane("XY").box(3.4, 1.0, 1.8).val().translate(cq.Vector(WHEEL_OUT - 1.0, TYRE, 0))
        grooves.append(block.rotate(cq.Vector(0, 0, 0), cq.Vector(1, 0, 0), math.degrees(a)).translate(cq.Vector(0, y, AXLE_Z)))
    spokes = [prism(rectangle(y + 3.1 * math.cos(a), AXLE_Z + 3.1 * math.sin(a), 6.0, 1.5, math.degrees(a)),
                    WHEEL_OUT - 2.2, WHEEL_OUT - 0.5, "x")
              for a in (math.pi / 2 + 2 * math.pi * i / 7 for i in range(7))]
    hub = rod((WHEEL_OUT - 2.2, y, AXLE_Z), (WHEEL_OUT - 0.1, y, AXLE_Z), 1.9)
    return join(tyre.cut(rim, *grooves), spokes, hub)


def belly():
    """Sloping floor between the wheels: it stands on the bed and carries the sills without support."""
    low = [(x, y, 0) for x in (-13, 13) for y in (-27.5, 28)]
    high = [(x, y, 6.5) for x in (-19, 19) for y in (-33.6, 33.8)]
    return hull(low + high)


def mirror_pod():
    # Two different radii: one radius on all edges gives sphere corners that leave the STL open.
    housing = cq.Workplane("XY").box(5.8, 3.8, 5.0).edges("|Y").fillet(1.7).faces("<Y or >Y").edges().fillet(1.2)
    housing = housing.val().translate(cq.Vector(20.0, -6.0, 28.9))
    foot = hull([(x, y, 24.0) for x in (13.0, 18.6) for y in (-7.4, -4.6)]
                + [(x, y, 29.6) for x in (13.0, 21.0) for y in (-7.4, -4.6)])
    return housing.fuse(foot)


def spoiler():
    profile = [(23, 40.7), (26, 40.9), (30, 40.2), (33.6, 38.8), (33.8, 37.6), (31.6, 35.9), (26, 35.9)]
    wing = cq.Workplane(obj=prism(profile, -12.0, 12.0, "x"))
    return wing.edges(cq.selectors.BoxSelector((-14, 33, 37), (14, 36, 40))).edges("not |X").fillet(1.8).val()


def grille_outline(grow=0.0):
    half = [(0, 12.2 - grow), (6.6, 12.9 - grow), (9.6 + 0.6 * grow, 15.6 - 0.5 * grow), (11.6 + grow, 21.4 + 0.6 * grow), (6, 22.4 + grow)]
    return half + [(-x, z) for x, z in reversed(half) if x]


def both(points):
    return [points, [(-x, z) for x, z in points]]


def auto():
    skin = lru_cache(None)(lambda grow: loft(BODY, grow, **BODY_FORM))
    roof = lambda grow: loft(CABIN, grow, **CABIN_FORM)
    body, cabin = skin(0), roof(0)
    front = lambda points: prism(points, -45, -24)
    rear = lambda points: prism(points, 45, 27)
    side = lambda points: prism(points, -45, 45, "x")

    seams = [side(strip(p, SEAM)) for p in (
        [(-8.6, 28.5), (-9.0, 20), (-7.6, 10.2)],
        [(5.2, 29.5), (5.4, 20), (5.0, 10.2)],
        [(18.4, 30.2), (17.4, 24.5), (12.4, 20.5), (9.2, 15.0), (8.2, 10.2)],
        [(-7.6, 10.4), (0, 10.4), (8.2, 10.4)])]
    bonnet = [prism(strip(p, SEAM), 20, 40, "z") for p in both([(15.6, -13), (15.2, -22), (12.6, -34)])]
    gate = [rear(strip(p, SEAM)) for p in both([(14.0, 20.8), (13.8, 13.9)])]
    shallow = skin(-DETAIL)
    body = cut(body, [tool.cut(shallow) for tool in seams + bonnet + gate])

    inner, glass = roof(-1.1), roof(-1.7)
    windows = [
        prism([(-12.6, 29.2), (12.6, 29.2), (10.2, 38.0), (-10.2, 38.0)], -30, 9),
        prism([(-13.6, 30.8), (13.6, 30.8), (12.0, 36.2), (-12.0, 36.2)], 50, 27),
        side([(-2.8, 30.2), (4.9, 30.2), (5.3, 37.0), (4.4, 37.0), (2.6, 35.8), (-0.6, 33.0)]),
        side([(7.0, 30.2), (17.6, 30.4), (17.0, 37.2), (7.4, 37.2)]),
        side([(19.8, 31.2), (26.4, 32.6), (23.0, 36.6), (19.4, 37.0)]),
    ]
    cabin = cut(cabin, [tool.cut(glass if i < 2 else inner) for i, tool in enumerate(windows)])

    trim, detail = skin(CLADDING), skin(DETAIL)
    cladding = [trim.intersect(tool) for tool in (
        side([(-12, 3), (12, 3), (12, 9.4), (-12, 9.4)]),
        *(side(oval(y, AXLE_Z, ARCH, count=40)) for y in AXLES),
        prism([(-30, 3), (30, 3), (30, 7.4), (-30, 7.4)], -45, -26),
        prism([(-30, 3), (30, 3), (30, 13.4), (-30, 13.4)], 45, 27))]

    headlight = [(11.6, 20.6), (13.6, 18.6), (18.0, 18.6), (23.0, 20.6), (23.0, 27.0), (17.0, 25.2), (13.4, 23.6)]
    tail = [(11.6, 23.8), (13.0, 21.8), (17.0, 20.6), (23, 20.6), (23, 25.8), (16.0, 25.0), (12.8, 24.6)]
    taper = side([(-45, 14), (-30, 18.6), (-23, 25.4), (-30, 26.4), (-45, 30)])
    tail_taper = side([(45, 14), (31, 20.6), (23, 26.2), (31, 27.6), (45, 32)])
    lamps = [detail.intersect(front(p)).intersect(taper) for p in both(headlight)]
    lamps += [detail.intersect(rear(p)).intersect(tail_taper) for p in both(tail)]
    rings = [(front, s * x, z) for s in (-1, 1) for x, z in ((14.6, 21.2), (18.2, 22.2))]
    rings += [(rear, s * x, z) for s in (-1, 1) for x, z in ((17.4, 22.9),)]
    lamps = cut(join(*lamps), [view(oval(x, z, 1.75)).cut(view(oval(x, z, 0.9)), body) for view, x, z in rings])
    relief = [detail.intersect(tool) for tool in (
        *(front(oval(x, 12.6, 1.7)) for x in (-16.4, 16.4)),
        *(side(oval(y, z, 2.3, 0.75)) for y, z in ((2.0, 24.4), (14.6, 25.2))))]
    reflectors = [skin(2.0).intersect(rear(rectangle(s * 13.4, 10.4, 5.2, 1.6))) for s in (-1, 1)]

    recess = front(grille_outline()).cut(skin(-1.3))
    frame = trim.intersect(front(grille_outline(1.5)).cut(front(grille_outline())))
    bars = [detail.intersect(front(rectangle(0, z, 30, 1.05)).intersect(front(grille_outline(0.6)))) for z in (14.4, 16.6, 18.8, 20.9)]
    bars = [bar.cut(skin(-2.2)) for bar in bars]

    fin = hull([(x, y, z) for x in (-1.1, 1.1) for y, z in ((17.0, 40.8), (23.4, 40.8), (23.6, 43.4), (22.2, 43.4))])
    pipes = [rod((x, 32, 7.6), (x, 37.4, 7.6), 1.7).cut(rod((x, 36.2, 7.6), (x, 41, 7.6), 0.85)) for x in (-7, 7)]

    shell = join(body, cabin, cladding, relief, lamps, reflectors, frame, belly())
    wells = [rod((s * 12.5, y, AXLE_Z), (s * 40, y, AXLE_Z), WELL) for s in (-1, 1) for y in AXLES]
    shell = cut(shell, [recess, *wells])
    pod = mirror_pod()
    one = wheel()
    wheels = [one.translate(cq.Vector(0, y, 0)) for y in AXLES]
    car = join(shell, bars, spoiler(), fin, pipes, pod, mirror(pod), wheels, [mirror(w) for w in wheels],
               plate(8.4, -36.0, -1), plate(18.0, 35.4, 1))
    car = car.cut(cq.Workplane("XY").box(200, 200, 20).val().translate(cq.Vector(0, 0, -10)))
    solids = car.Solids()
    if len(solids) != 1:
        raise ValueError(f"{len(solids)} solids: {[round(s.Volume(), 2) for s in solids]}")
    return solids[0]


FIGUREN = {"auto": auto}


if __name__ == "__main__":
    import sys
    import time
    from pathlib import Path

    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "gedeeld"))
    from beeld import render
    from instellingen import STL_SKETCH_CAR

    out = Path(__file__).resolve().parent / "build" / "vorm"
    out.mkdir(parents=True, exist_ok=True)
    start = time.time()
    shape = auto()
    b = shape.BoundingBox()
    print(f"auto: geldig={shape.isValid()}, {b.xlen:.1f}x{b.ylen:.1f}x{b.zlen:.1f}, z={b.zmin:.3f}, {time.time() - start:.0f}s")
    stl = out / "veerweg-auto.stl"
    shape.exportStl(str(stl), tolerance=STL_SKETCH_CAR.tolerance, angularTolerance=STL_SKETCH_CAR.angular, relative=False)
    cq.exporters.export(cq.Workplane(obj=shape), str(out / "veerweg-auto.step"))
    render([[(stl, -38), (stl, -142)]], out / "auto.png", 1900, 800)
