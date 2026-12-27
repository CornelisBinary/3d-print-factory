"""Set CASE 42: h, Astra, Fable in the box, the white raven, Fable as a human and the November box."""

import cadquery as cq

from bouwstenen import (CAP, COAT, DRESS, LONG_COAT, RELIEF, SOCK, V, ball, body, box, cut, engraved, figure, front, back, hair, head,
                        hull, join, loft, mirror, oval, pair, prism, raised, rectangle, rod, shoe, smooth, star, strip, text)


# --- h (also used by VEERWEG) --------------------------------------------------

def h_figure(attributes, right, left):
    teeth = [(-16, 44.5), (-11.6, 42.2), (-10.2, 45.2), (-9.0, 41.8), (-7.5, 45.0), (-6.2, 41.6), (-4.7, 44.9), (-3.4, 41.4), (-1.9, 44.7),
             (-0.6, 41.3), (0.9, 44.7), (2.2, 41.4), (3.7, 44.9), (5.0, 41.6), (6.5, 45.0), (7.8, 41.8), (9.3, 45.2), (10.6, 42.0), (16, 44.5)]
    strands = [[(x * 0.45 + 0.6, 58.6), (x * 0.85 + 0.3, 51), (x, 44.6)] for x in (-10.2, -7.5, -4.7, -1.9, 0.9, 3.7, 6.5, 9.3)]
    sides = [[(1.5, 56), (-3.0, 51), (-5.0, 43)], [(3.5, 56), (0.5, 50), (-1.5, 43)]]
    locks = hair(teeth, strands, 31.5, [(31, 9.6, 3, 11.4), (36, 10.6, 3, 12.4), (44, 11.2, 3, 12.8), (49, 10.6, 3, 11.6), (54, 8.4, 3, 8.6)], side_strands=sides)
    hood = strip([(-5.6, 27), (-4.4, 23.8), (0, 22.2), (4.4, 23.8), (5.6, 27)], 1.1, count=13)
    pocket = [(-4.7, 11.6), (4.7, 11.6), (3.8, 16.2), (-3.8, 16.2)]
    up = [front(hood), front(strip([(-1.3, 22.6), (-1.4, 19.2)], 1.0)), front(strip([(1.3, 22.6), (1.4, 19.2)], 1.0)), front(pocket),
          back(smooth([(-6.4, 27.5), (-5.6, 22.5), (0, 18.6), (5.6, 22.5), (6.4, 27.5)], 13))]
    return figure(body(up, right=right, left=left), head(0, 0.2), locks, pair(shoe(SOCK)), attributes)


def h42():
    hand, tip, end = V(-12.6, -6.4, 24.6), V(-17.6, -7.4, 18.0), V(-8.6, -5.6 - 4.6, 31.2)
    along = (end - tip).normalized()
    point = tip + along * 3.0
    pencil = [rod(tip.toTuple(), point.toTuple(), 0.55, 1.35), rod(point.toTuple(), (end - along * 1.8).toTuple(), 1.35),
              rod((end - along * 1.9).toTuple(), end.toTuple(), 1.65)]
    return h_figure(pencil, hand.toTuple(), (12.4, -3.0, 20.6))


# --- layered long hair (Astra, Eibach) -------------------------------------------

LAYERED_CAP = [(29, 10.0, -8.4, 11)] + [(z, w + 0.2, f, b) for z, w, f, b in CAP]


def layered_hair(past_notch=False):
    """past_notch runs four grooves through the hairline, so they do not end exactly on a notch."""
    e = (43.8, 42.6, 44.2, 40) if past_notch else (45, 44, 45.6, 42)
    line = [(-16, 40), (-12.0, 37.5), (-10.6, 41), (-9.6, 38.5), (-8.6, 44), (-7.0, 41.6), (-5.6, 45), (-4.2, 42), (-3.0, 45.4), (-1.4, 43),
            (-0.6, 47), (0.8, 51), (2.6, 53.2), (4.2, 50.5), (4.9, 46.5), (6.6, 43), (7.4, 38), (8.4, 34.2), (9.6, 31.4), (9.9, 35),
            (11.4, 32.6), (11.2, 36.5), (16, 35)]
    strands = [[(1.6, 58.9), (-2.5, 53), (-5.6, e[0])], [(0.6, 59.2), (-5, 53), (-8.6, e[1])], [(2.0, 58.6), (-0.6, 53.0), (-3.0, e[2])], [(-1.5, 59.2), (-7.5, 53), (-10.6, e[3])],
               [(3.6, 58.9), (6.4, 51), (8.6, 43), (9.8, 35)], [(5.6, 58.6), (9.0, 50), (10.4, 43), (11.0, 37)]]
    sides = [[(1, 58.9), (-4, 52), (-5.5, 45), (-5.0, 38)], [(3, 58.9), (0.5, 51), (0, 44), (1.0, 36)], [(5, 56), (5.0, 50), (5.0, 42), (6.0, 30)]]
    slab = [(17, 7.6, 4, 11.4), (24, 9.4, 4, 13.0), (32, 10.8, 4, 13.8), (42, 11.4, 3, 13.4), (49, 10.6, 3, 11.8), (54, 8.4, 3, 8.6)]
    locks = []
    for z, w, b in ((40, 11.2, 13.2), (35, 10.8, 13.4), (30, 10.2, 13.2), (25, 9.2, 12.6)):
        for s in (-1, 1):
            locks += [((s * (w - 0.6), 6.4, z), (s * (w + 1.5), 7.6, z - 7.5), 4.2), ((s * w * 0.72, b - 1.2, z - 2), (s * w * 0.8, b + 1.5, z - 9.5), 4.4)]
    return hair(line, strands, 18.5, slab, cap=LAYERED_CAP, depth=1.5, side_strands=sides, locks=locks)


def lapels():
    left = [(-0.2, 18.4), (-5.2, 26.0), (-3.4, 28), (-1.9, 27.0), (0.5, 20.6), (0.5, 18.4)]
    return [front(left), front([(-x, z) for x, z in left])]


def astra():
    hand = (-13.2, -6.0, 23.6)
    x, y = -14.0, -8.6
    outline = smooth([(x, 24), (x - 2.4, 27.5), (x - 3.1, 32), (x - 2.4, 37), (x - 0.4, 42.6), (x + 1.8, 38), (x + 2.9, 32), (x + 2.3, 27.5)], 26, True)
    vane = prism(outline, y - 1.1, y + 1.1)
    barbs = []
    for z in (28, 30.6, 33.2, 35.8, 38.2):
        for side in (-1, 1):
            line = strip([(x + 0.7 * side, z - 0.6), (x + 3.6 * side, z + 1.5)], 0.85)
            barbs += [prism(line, y - 3, y - 0.45), prism(line, y + 0.45, y + 3)]
    feather = [cut(vane, barbs), rod((x, y, 18.6), (x, y, 39), 1.25, 0.95), rod((x, y, 18.0), (x, y, 20.4), 0.9, 1.6)]
    down = [front([(-1.6, 27.8), (1.6, 27.8), (0, 20.8)]), front(strip([(0, 18.6), (0, 9)], 0.9))]
    earring = prism(star(2.6, 33.4, 2.1, 0.36, 4), 9.2, 12.4, "x")
    collar = back(strip([(-6.2, 26.2), (0, 24.4), (6.2, 26.2)], 1.8))
    return figure(body(lapels() + [collar], down, right=hand), head(0.9, 0.3, ears=False), layered_hair(past_notch=True), pair(shoe(SOCK)), feather, earring)


# --- Fable as a human --------------------------------------------------------------

def fable_mens():
    cap = [(23, 9.8, -6.6, 10.5), (28, 10.4, -8.6, 11.0)] + [(z, w + 0.2, f, b) for z, w, f, b in CAP]
    line = [(-16, 34), (-11.8, 33), (-10.0, 29.4), (-9.0, 36), (-7.6, 34.0), (-6.4, 39.0), (-5.0, 36.4), (-3.8, 40.4), (-2.6, 38.2), (-2.0, 42.5), (-0.8, 47),
            (0.8, 51.4), (2.4, 53.4), (4.8, 52.4), (6.0, 49), (5.8, 45), (7.0, 41.4), (7.8, 36), (8.4, 29), (9.5, 23.6), (10.3, 29), (11.2, 26), (12, 33), (16, 33)]
    strands = [[(1.0, 58.9), (-3.4, 52), (-6.4, 39.6)], [(1.8, 58.8), (-1.6, 52), (-3.8, 41)], [(0, 59.2), (-5.6, 52), (-9.0, 37)], [(-2, 59.2), (-8.2, 51), (-10.8, 36)],
               [(4.4, 58.9), (7.6, 50), (8.6, 40), (9.2, 28)], [(6.2, 58.6), (10, 49), (10.6, 40), (10.6, 30)]]
    sides = [[(1, 58.9), (-4, 52), (-6, 44), (-5.5, 34)], [(3, 58.9), (0, 51), (-1, 44), (-0.5, 32)], [(5, 56), (4.5, 50), (4.5, 40), (6.0, 24), (7, 12)],
             [(7, 55), (8.0, 48), (8.5, 38), (9.0, 24), (9, 12)]]
    slab = [(5.0, 5.0, 4.5, 9.6), (14, 7.0, 4, 11.4), (26, 9.2, 4, 13.2), (38, 11.0, 4, 13.8), (45, 11.3, 3, 13.0), (50, 10.4, 3, 11.4), (54, 8.4, 3, 8.6)]
    locks = hair(line, strands, 6.0, slab, cap=cap, depth=1.5, side_strands=sides, tips=6)
    clasps = [front(strip([(-2.6, z + 0.7), (-0.4, z + 0.9), (0.2, z - 0.6), (2.6, z - 0.2)], 1.0, count=10)) for z in (21.6, 17.6, 13.6)]
    stem = [(4.9, 6.5), (5.2, 12), (5.6, 19)]
    leaves = [front(smooth([(a, z), (a + s * 1.4, z + 1.5), (a + s * 3.0, z + 1.6), (a + s * 1.8, z + 0.3)], 10, True))
              for a, z, s in ((5.0, 9.6, 1), (5.0, 9.0, -1), (5.2, 12.8, 1), (5.2, 12.2, -1), (5.4, 16.0, 1), (5.4, 15.4, -1))]
    up = clasps + [front(strip(stem, 1.0))] + leaves
    down = [front(strip([(0, 24), (0, 8)], 0.85))]
    collar = loft([(23.6, 6.2, -5.4, 5.2), (28.6, 6.6, -6.4, 5.6)], 0, 2.6, ruled=True).cut(
        loft([(25.2, 4.8, -4.2, 4.0), (30, 5.6, -5.4, 4.6)], 0, 2.6, ruled=True), front([(-1.0, 30), (1.0, 30), (0, 24)]))
    return figure(body(up, down, coat=LONG_COAT), collar, head(0, 0.7, ears=False, hidden_eye=True), locks,
                  pair(shoe(DRESS, heel=True)))


# --- boxes ---------------------------------------------------------------------------

def carton(w, d, h, wall, flap, label):
    """Open box with raised flaps; lying flaps would need support, so they lean outwards at 45 degrees."""
    outer = box((0, 0, h / 2), (w, d, h)).cut(box((0, 0, h / 2 + wall), (w - 2 * wall, d - 2 * wall, h)))
    f = flap * 0.72
    side = prism([(-d / 2, h - wall), (d / 2, h - wall), (d / 2 + 0.1 * flap, h + f), (-d / 2 - 0.1 * flap, h + f)], -60, 60, "x")
    lean = [(w / 2 - wall, h - 0.01), (w / 2, h - 0.01), (w / 2 + f, h + f), (w / 2 + f - wall * 1.2, h + f)]
    lean[0], lean[1] = (w / 2 - wall, h - wall), (w / 2, h - wall)
    left_right = prism(lean, -d, d).intersect(side)
    rear = prism([(-w / 2, h - wall), (w / 2, h - wall), (w / 2 + 0.07 * w, h + flap), (-w / 2 - 0.07 * w, h + flap)], 0, 60).intersect(
        prism([(d / 2 - wall, h - wall), (d / 2, h - wall), (d / 2 + flap * 0.25, h + flap), (d / 2 + flap * 0.25 - wall, h + flap)], -60, 60, "x"))
    x, z, lw, lh = label
    paper = prism(rectangle(x, z, lw, lh, 3), -d / 2 - RELIEF, -d / 2 + 0.5)
    lines = []
    for i, length in enumerate((0.72, 0.6, 0.42)):
        y = z + lh * (0.24 - 0.24 * i)
        a = x - lw * 0.38
        lines.append(prism(strip([(a, y), (a + lw * length * 0.33, y + 0.35), (a + lw * length * 0.66, y - 0.25), (a + lw * length, y + 0.3)], 0.85), -d, -d / 2 - 0.05))
    return join(outer, left_right, mirror(left_right), rear, cut(paper, lines))


def fable():
    w, d, h = 40, 27, 23
    front_y = -d / 2
    carton_shape = carton(w, d, h, 2.0, 9.5, (10.2, 9.0, 14.4, 9.6))
    number = text("42", 11.5, RELIEF + 0.5, (-9.6, front_y + 0.5, 8.0))
    c = 1.2
    skull = [(22.5, 7.2, -7.6, 5.4), (25, 10.4, -9.6, 7.8), (29, 12.0, -10.4, 9.0), (33, 11.9, -10.2, 8.8), (37, 11.0, -9.0, 7.8), (39.4, 9.0, -6.8, 6.0), (40.6, 5.4, -3.6, 3.4)]
    face = loft(skull, 0, 2.4)
    mouth = [front(strip([(-1.9, 25.2), (-0.8, 24.7), (0, 25.9)], 0.9), -3), front(strip([(1.9, 25.2), (0.8, 24.7), (0, 25.9)], 0.9), -3)]
    face = cut(face, engraved(mouth, loft(skull, -0.7, 2.4)))
    eyes = [raised(skull, [front(oval(5.1 * s, 30.2, 3.35, 3.7), -3)], 0.9, power=2.4)[0].cut(front(oval(5.1 * s, 30.2, 0.95, 2.6), -3)) for s in (-1, 1)]
    pupils = raised(skull, [front(oval(5.1 * s, 30.2, 0.9, 2.5), -3) for s in (-1, 1)], 0.02, power=2.4)
    whiskers = raised(skull, [front(strip([(6.6 * s, z), (13 * s, z + r)], 0.9), -1) for s in (-1, 1) for z, r in ((25.8, 0.8), (24.0, 0.1))], 0.8, power=2.4)
    nose = raised(skull, [front([(-1.2, 27.3), (1.2, 27.3), (0, 25.7)], -3)], 1.1, power=2.4)
    ear = hull([(-11.8, 0, 33), (-1.8, 0, 38.8), (-11.0, 0, 47.4), (-10.0, 0, 47.4), (-10.6, 4.6, 33), (-3.0, 4.2, 37), (-10.2, 1.8, 46.8), (-10.8, -4.2, 34), (-3.0, -4.2, 38)])
    ear = ear.cut(prism([(-10.0, 38.6), (-5.4, 40.6), (-10.0, 44.6)], -9, 9).intersect(hull([(-13, -9, 36), (0, -9, 36), (-13, -9, 48), (0, -9, 48), (-13, -2.6, 36), (0, -2.6, 36), (-13, 0.4, 48), (0, 0.4, 48)])))
    torso = loft([(1, 8.6, -7.0, 5.5), (14, 8.0, -6.8, 5.2), (24, 9.2, -8.8, 7.0)], 0, 2.4)
    paw = cq.Workplane("XY").box(5.6, 5.0, 6.6).edges().fillet(2.0).val().translate(V(9.6, front_y + 1.0, h - 0.4))
    paw = paw.cut(*[box((9.6 + t, front_y - 1.7, h - 2.6), (0.85, 1.8, 2.6)) for t in (-0.95, 0.95)])
    cat = [p.translate(V(c, 0, -1.4)) for p in (face, *eyes, *pupils, *whiskers, *nose, ear, mirror(ear))] + [p.translate(V(c, 0, 0)) for p in (torso, paw, mirror(paw))]
    return join(carton_shape, number, cat)


def november():
    w, d, h, wall = 22, 15, 13.5, 1.8
    shape = carton(w, d, h, wall, 6.2, (4.8, 5.0, 8.6, 6.0))
    eyes = [box((x, d / 2 - wall - 0.1, (h + 2.4) / 2), (2.8, 2.0, h + 2.4)) for x in (-4.4, 0.8)]
    return join(shape, eyes)


# --- white raven -----------------------------------------------------------------------

def raaf():
    """Profile to the viewer: beak to -X. The body lofts are turned, so width runs along Y."""
    scale = 0.0885
    p = lambda x, z: ((x - 292) * scale, (675 - z) * scale)
    # Sections run upwards: height, half thickness, front, back.
    torso = [(3.3, 3.0, -2.6, 6.0), (4.6, 5.0, -5.0, 9.6), (8, 6.6, -7.4, 12.0), (12, 6.8, -8.4, 9.4), (15.5, 6.0, -8.2, 6.0), (18, 5.4, -8.0, 4.0),
             (21, 5.6, -8.3, 3.2), (23.6, 4.9, -7.4, 1.8), (25.4, 3.2, -5.4, -0.4), (26.2, 1.3, -3.9, -2.0)]
    tail = [(1.0, 5.2, 4.0, 13.4), (8, 4.6, 3.2, 10.4), (15, 3.6, 2.0, 6.4), (20, 3.0, 1.0, 4.0), (23.4, 2.2, 0.5, 2.6)]
    turn = lambda s: s.rotate(V(0, 0, 0), V(0, 0, 1), -90)
    solid = lambda grow: (turn(loft(torso, grow, 2.2)), turn(loft(tail, grow, 2.4, axis="y")))
    skin, shell, core = (join(*solid(g)) for g in (0, RELIEF, -0.7))
    both = lambda outline: [prism(outline, -30, -1), prism(outline, 1, 30)]
    wing = smooth([p(262, 515), p(300, 500), p(350, 510), p(430, 575), p(520, 650), p(440, 632), p(345, 608), p(285, 570)], 26, True)
    wings = [shell.intersect(q) for q in both(wing)]
    quills = [smooth([p(a, b), p(c, d), p(e, f)], 8) for a, b, c, d, e, f in ((290, 528, 390, 555, 470, 622), (276, 545, 350, 575, 425, 620), (300, 512, 400, 550, 495, 636))]
    grooves = [q.cut(skin) for line in quills for q in both(strip(line, 0.9))]
    ruff = []
    for i in range(5):
        a = 205 + i * 24
        ruff += both(strip([p(a, 503), p(a + 12, 527), p(a + 24, 503)], 0.95, count=3))
    skin = cut(skin, [q.cut(core) for q in ruff])
    wings = [cut(w, grooves) for w in wings]
    sleepy = [prism(smooth([p(214, 437), p(236, 456), p(254, 437)], 9), -30, -1), prism(strip([p(212, 437), p(256, 437)], 1.0), -30, -1),
              prism(strip([p(214, 424), p(233, 413), p(252, 424)], 0.9), -30, -1)]
    wink = [prism(strip([p(214, 436), p(231, 449), p(252, 436)], 1.0), 1, 30)]
    stars = both(star(*p(279, 434), 1.75))
    details = [shell.intersect(q) for q in sleepy + wink + stars]
    plan = smooth([p(212, 0)[:1] + (-2.7,), p(160, 0)[:1] + (-2.1,), p(108, 0)[:1] + (-0.7,), p(108, 0)[:1] + (0.7,), p(160, 0)[:1] + (2.1,), p(212, 0)[:1] + (2.7,)], 16)
    plan += [(-3, 2.7), (-3, -2.7)]
    upper = smooth([p(212, 416), p(160, 424), p(106, 470)], 9) + smooth([p(112, 472), p(160, 456), p(212, 456)], 7) + [(-3, 19.4), (-3, 22.9)]
    lower = smooth([p(212, 454), p(160, 460), p(124, 472)], 7) + [p(212, 480), (-3, 17.4), (-3, 19.6)]
    beak = [prism(upper, -5, 5).intersect(prism(plan, 0, 40, "z")), prism(lower, -5, 5).intersect(prism([(x, y * 0.8) for x, y in plan], 0, 40, "z"))]
    nostril = strip([p(168, 436), p(184, 433)], 0.9)
    beak[0] = beak[0].cut(prism(nostril, -9, -1.6), prism(nostril, 1.6, 9))
    legs = []
    for x, y in ((0.6, -1.2), (3.7, 1.2)):
        toes = [(x + 2.8, y), (x + 0.8, y - 0.8), (x - 0.2, y - 0.9), (x - 3.0, y - 2.3), (x - 1.8, y - 0.7), (x - 3.8, y), (x - 1.8, y + 0.7), (x - 3.0, y + 2.3), (x - 0.2, y + 0.9), (x + 0.8, y + 0.8)]
        legs += [prism(oval(x, y, 1.3, count=11), -0.4, 7, "z"), prism(toes, -0.4, 0.9, "z")]
    plate = cq.Solid.makeCylinder(14, 2, V(1, 0, -2))
    plume = prism(smooth([(-6, -9.0), (-2, -10.9), (4, -10.6), (7.4, -8.8), (4, -7.4), (-2, -7.2)], 20, True), -0.4, 0.9, "z")
    plume = plume.cut(prism(strip([(-6, -9.0), (7, -8.9)], 0.85), 0.2, 3, "z"))
    quill = prism(strip([(-8.6, -8.4), (-5.4, -9.0)], 1.2), -0.4, 0.9, "z")
    return join(plate, legs, plume, quill, [s.translate(V(0, 0, 0.6)) for s in (skin, *wings, *details, *beak)]).translate(V(0, 0, 2))


FIGUREN = {"h": h42, "astra": astra, "fable": fable, "raaf": raaf, "fable-mens": fable_mens, "november": november}
