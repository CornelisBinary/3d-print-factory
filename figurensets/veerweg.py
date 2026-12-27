"""Set VEERWEG: the five people (h, DK with four pairs of shoes, H&R, Bilstein, Eibach). The car is in auto.py."""

import cadquery as cq

from bouwstenen import (CAP, COAT, DRESS, SOCK, V, back, ball, base, body, box, cut, engraved, figure, front, hair, head,
                        join, loft, mirror, oval, pair, prism, raised, rectangle, rod, shoe, smooth, star, strip)
from case42 import h_figure, layered_hair

# DK and his shoes are modelled at normal size and scaled. Pins, sockets and base are final sizes, so the fit does not scale.
DK_SCALE = 1.1
FOOT_RADIUS, FOOT_X, FOOT_END = 2.2, 4.4, -1.2
FIT_CLEARANCE = 0.15  # per side; an assumption until a test print
PLATFORM_LIFT = 1.6 * DK_SCALE
# The hem stays clear of the boot shafts.
DK_COAT = [(8.4, 10.1, -6.95, 6.95), (9.4, 10.1, -6.95, 6.95), (12, 9.4, -6.45, 6.45), (16, 8.5, -5.9, 5.9)] + COAT[4:]


# --- h -------------------------------------------------------------------------

def h():
    x, y = -14.2, -5.6
    case = box((x, y, 20.2), (6.6, 4.4, 6.0), 0.9)
    blade = box((x, y, 26.4), (2.6, 2.8, 7.4))
    ticks = [box((x + 1.3 - length / 2, y - 1.4, z), (length, 1.6, 0.8)) for z, length in ((25.0, 1.4), (26.8, 1.0), (28.6, 1.4))]
    tape = [case, cut(blade, ticks), box((x, y - 0.2, 30.4), (3.6, 3.6, 1.2))]
    px, py, pz = 14.0, -4.0, 25.2
    screen = box((0, -1.4, 0.2), (4.8, 1.6, 8.0))
    phone = box((0, 0, 0), (6.6, 2.8, 10.2), 0.9, "|Y").cut(screen)
    phone = join(phone, prism(star(0, 1.0, 2.1, 0.36, 4), -1.4, 0)).rotate(V(0, 0, 0), V(0, 1, 0), -7).translate(V(px, py, pz))
    return h_figure(tape + [phone], (x + 0.4, y - 2.4, 20.4), (px - 0.2, py - 1.2, 21.0))


# --- swept-back hair (DK, Bilstein) -----------------------------------------------

def swept_hair(nape):
    line = [(-16, 42), (-12, 42), (-10.6, 38.6), (-9.6, 44), (-8.6, 48.8), (-7.6, 45.8), (-5.4, 43.2), (-6.0, 46.4), (-5.0, 50.0), (-3.8, 46.8),
            (-1.6, 44.4), (-2.3, 47.6), (-1.4, 50.6), (-0.4, 50.8), (1.0, 50.0), (2.4, 50.8), (4.0, 50.2), (5.8, 50.0), (7.4, 48.4), (8.6, 45.8), (9.6, 42.4), (16, 42.4)]
    strands = [[(x, z), (x * 0.92, 54), (x * 0.55 + 0.6, 57.8)] for x, z in ((-8.8, 48), (-5.9, 49.4), (-2.7, 51), (0.4, 51.4), (3.2, 51.4), (6.2, 51))]
    sides = [[(-6.5, 53.5), (0, 53), (6, 49), (9.6, 41)], [(-8, 49.5), (-1, 49.2), (4, 45), (6.6, 37)], [(-3, 56.5), (4, 55), (9, 50)]]
    slab = [(nape - 1, 8.2, 4, 10.8), (nape + 5, 9.8, 3.5, 12.4), (40, 11.2, 3, 13.4), (48, 10.9, 3, 12.2), (54, 8.4, 3, 8.6)]
    return hair(line, strands, nape, slab, side_strands=sides)


# --- DK --------------------------------------------------------------------------

def dk():
    band = smooth([(-3.6, 26.6), (-3.9, 20), (-4.1, 12.8), (-3.6, 10.4), (-2.2, 10.0), (-1.0, 10.9), (-0.6, 13.8), (-0.6, 19), (-1.4, 24.6)], 26, True)
    bands = [front(band), front([(-x, z) for x, z in band])]
    lights = raised(DK_COAT, [back(rectangle(4.3 * s, 15.6, 3.6, 1.6)) for s in (-1, 1)], 1.1, power=2.7)
    buckle = raised(DK_COAT, [front(rectangle(0, 17.0, 4.4, 1.5))], 1.5, power=2.7)
    edge = [(-8.4, 5), (8.4, 5), (8.4, 10.6), (-8.4, 10.6)]
    down = [front(smooth([(-3.2, 28), (-2.6, 25.4), (0, 23.8), (2.6, 25.4), (3.2, 28)], 13)), back(strip([(0, 19.5), (0, 10.6)], 0.95))]
    shape = join(body(bands + [back(edge)], down, coat=DK_COAT, leg=FOOT_RADIUS / DK_SCALE, leg_x=FOOT_X / DK_SCALE, floor=FOOT_END / DK_SCALE), lights, buckle,
                 head(0.7, 0.4), swept_hair(27.0))
    return shape.scale(DK_SCALE).translate(V(0, 0, -FOOT_END))


def shoes(one, lift=0.0):
    """A pair on its own base plate with the shared sockets for the feet."""
    one = one.scale(DK_SCALE)
    bottom = FOOT_END + lift
    hole = FOOT_RADIUS + FIT_CLEARANCE
    top = one.BoundingBox().zmax
    socket = [rod((0, 0, bottom), (0, 0, 20), hole), rod((0, 0, top - 0.5), (0, 0, top + 0.1), hole, hole + 0.6)]
    shape = figure(pair(one, FOOT_X))
    return shape.cut(*[t.translate(V(x, 0, 2.0)) for t in socket for x in (-FOOT_X, FOOT_X)])


# The uppers reach full height in front of the socket (y about -3.6), so the foot is enclosed all round.
LENGTH, WIDTH, TOE = 11.4, 6.9, -7.6
SNEAKER = [(-0.02, 0.30), (0.10, 0.46), (0.21, 0.56), (0.30, 0.84), (0.36, 1.0), (0.60, 0.96), (1.0, 1.0)]
PLATFORM = [(-0.02, 0.35), (0.10, 0.52), (0.24, 0.62), (0.32, 0.94), (0.38, 1.0), (0.7, 1.0), (1.0, 1.0)]
SMART = [(-0.02, 0.06), (0.12, 0.26), (0.26, 0.44), (0.35, 0.94), (0.42, 1.0), (0.7, 1.0), (1.0, 1.0)]
BOOT = [(-0.02, 0.25), (0.10, 0.42), (0.23, 0.50), (0.31, 0.92), (0.36, 1.0), (0.7, 1.0), (1.0, 1.0)]


def sneaker(length=LENGTH, width=WIDTH, toe=TOE, height=5.4):
    shape = shoe(SNEAKER, length, width, 1.7, toe=toe, height=height)
    laces = []
    for t, h in ((0.14, 0.49), (0.235, 0.63), (0.31, 0.88)):
        y, z = toe + t * length, 1.5 + h * (height - 1.5)
        laces.append(rod((-width * 0.27, y, z), (width * 0.27, y, z), 0.6))
    return join(shape, laces)


def platform_shoes():
    one = shoe(PLATFORM, LENGTH, WIDTH, 3.4, toe=TOE, height=6.8)
    seam = box((0, 0, 1.7), (20, 30, 0.8)).cut(box((0, TOE + LENGTH / 2, 1.7), (WIDTH - 0.6, LENGTH - 0.6, 3), 2.6, "|Z"))
    return shoes(one.cut(seam), PLATFORM_LIFT)


def dress_shoes():
    return shoes(shoe(SMART, LENGTH + 0.6, WIDTH - 0.1, 1.2, heel=True, toe=TOE - 0.6, height=5.0))


def sneakers():
    return shoes(sneaker())


def boots():
    one = shoe(BOOT, LENGTH, WIDTH, 1.8, toe=TOE, height=5.9)
    treads = [box((s * (WIDTH / 2 + 0.6), y, 0.5), (1.5, 0.95, 1.1)) for s in (-1, 1) for y in (-3.6, -1.6, 0.4, 2.4)]
    treads += [box((x, TOE - 0.5, 0.5), (0.95, 1.5, 1.1)) for x in (-1.0, 1.0)]
    strap = rod((-2.2, TOE + 0.32 * LENGTH, 4.9), (2.2, TOE + 0.32 * LENGTH, 4.5), 0.7)
    # The soles touch, which would seal the inner treads into hidden cavities.
    return shoes(join(cut(one, treads), strap)).fuse(box((0, -0.65, 2.55), (2.0, 3.7, 1.5)))


# --- H&R ---------------------------------------------------------------------------

def quiff():
    """Swept-up roll: overhangs the forehead and runs back into the crown without an edge."""
    sections = [(47.6, 8.6, -9.4, 6), (50.0, 10.2, -11.6, 7), (53.0, 10.9, -13.4, 8), (56.0, 9.6, -13.0, 8), (58.4, 6.6, -10.6, 5.6), (59.7, 2.8, -6.4, 2.0)]
    lines = [[(-10.2, 50.4), (-9.0, 54.0), (-4.4, 57.4), (2.0, 58.8)], [(-8.0, 49.8), (-5.8, 53.2), (-0.6, 56.2), (6.0, 57.0)],
             [(-4.8, 49.8), (-1.8, 52.2), (3.0, 54.4), (9.0, 54.2)], [(-0.6, 50.0), (3.0, 51.6), (9.4, 51.2)]]
    roll = cut(loft(sections, 0, 2.3), engraved([front(strip(s, 0.95, 0.9, 12), 1) for s in lines], loft(sections, -0.8, 2.3)))
    trim = prism([(-20, 40), (20, 40), (20, 46.5), (9.4, 46.5), (7.4, 49.6), (-7.4, 49.6), (-9.6, 46.0), (-20, 46.0)], -45, 2)
    return roll.translate(V(-0.9, 0, 0)).cut(trim)


def hr():
    line = [(-16, 42.4), (-11.4, 42.4), (-10.4, 40.6), (-9.4, 44.4), (-8.0, 47.6), (-6.4, 49.6), (-4.8, 49.0), (-3.2, 49.9), (-1.6, 49.2), (0, 50.0),
            (1.6, 49.3), (3.2, 50.0), (4.8, 49.4), (6.6, 49.6), (8.0, 47.6), (9.0, 44.2), (9.8, 42.4), (16, 42.4)]
    sides = [[(-4, 54), (2, 52.5), (7, 47), (9.6, 39)], [(-7, 50), (-0.5, 49), (4, 44.5), (6.0, 37)], [(-1, 57), (5, 55), (9.5, 49)]]
    slab = [(31, 9.4, 3.5, 11.2), (36, 10.6, 3, 12.6), (44, 11.2, 3, 13.0), (49, 10.6, 3, 11.8), (54, 8.4, 3, 8.6)]
    locks = hair(line, [], 31.5, slab, side_strands=sides)
    lapel = [(-0.1, 16.6), (-4.6, 22.6), (-3.9, 23.6), (-5.0, 24.6), (-3.8, 28), (-2.4, 27.4), (-0.1, 18.8)]
    tie = [[(-0.9, 27.6), (0.9, 27.6), (0.65, 25.2), (-0.65, 25.2)], [(-0.65, 25.3), (0.65, 25.3), (1.15, 20.8), (0, 19.2), (-1.15, 20.8)]]
    down = [front([(-2.7, 28), (2.7, 28), (0, 18.4)]), front(strip([(0, 16.8), (0, 9)], 0.9)), back(strip([(0, 17), (0, 9)], 0.9))]
    x, y, z, w, d, high = 14.2, -2.6, 14.0, 12.6, 4.0, 8.0
    grooves = [box((x, y + s * d / 2, z + 1.4), (w + 2, 1.0, 0.8)) for s in (-1, 1)] + [box((x + w / 2, y, z + 1.4), (1.0, d + 2, 0.8))]
    case = [cut(box((x, y, z), (w, d, high), 0.8), grooves), box((x, y - d / 2 - 0.1, z + 1.2), (2.0, 1.4, 2.2)),
            box((x, y, z + high / 2 + 0.7), (7.0, 2.0, 2.2), 0.6, "|Y")]
    return figure(body([front(lapel), front([(-a, b) for a, b in lapel])] + [front(t) for t in tie], down, left=(x - 0.6, y - 0.5, 19.4)),
                  # The ball fills the start of a side groove that the quiff would seal.
                  head(0, 0.9), locks, quiff(), ball((-8.9, -6.82, 50.0), 0.45), case, pair(shoe(DRESS, heel=True)))


# --- Bilstein -----------------------------------------------------------------------

def bilstein():
    x, y = -14.4, -4.8
    damper = [rod((x, y, 18.0), (x, y, 26.6), 3.2), rod((x, y, 26.2), (x, y, 27.8), 3.8), rod((x, y, 27), (x, y, 33), 1.2), ball((x, y, 33.4), 1.9),
              rod((x, y, 17.2), (x, y, 18.4), 2.4, 3.2),
              cut(rod((x, y - 1.8, 16.0), (x, y + 1.8, 16.0), 2.3), [rod((x, y + s * 1.0, 16.0), (x, y + s * 3, 16.0), 0.9) for s in (-1, 1)])]
    wrap = [(-13, 22.4), (13, 22.4), (13, 30), (-13, 30)]
    collar = raised(COAT, [front(wrap), back(wrap)], 1.2, power=2.7)
    folds = [strip([(-7.6, 25.4), (-2.5, 24.0), (3, 24.2), (7.6, 25.8)], 0.85)]
    collar = [cut(c, engraved([f(o) for o in folds], loft(COAT, 0.4, 2.7))) for c, f in zip(collar, (front, back))]
    end = smooth([(-3.4, 24.0), (-3.6, 18), (-3.4, 13.4), (-1.6, 12.6), (0.2, 13.4), (0.4, 18), (0.0, 24.0), (-1.7, 25.4)], 24, True)
    tail = raised(COAT, [front(end)], 1.6, power=2.7)
    fringe = [front(strip([(a, 12), (a, 14.8)], 0.8)) for a in (-2.3, -0.9)]
    tail = cut(tail[0], engraved(fringe, loft(COAT, 0.6, 2.7)))
    return figure(body(right=(x + 0.6, y - 2.6, 21.8)), collar, tail, head(0, 0.5, beard=True), swept_hair(29.0), damper, pair(shoe(DRESS, heel=True)))


# --- Eibach ---------------------------------------------------------------------------

def eibach():
    gift = sneaker(9.4, 5.2, -5.4, 5.0).rotate(V(0, 0, 0), V(0, 0, 1), -90).translate(V(-15.4, -6.4, 19.8))
    trim = [(-3.4, 28), (-2.0, 28), (0.0, 20.9), (2.0, 28), (3.4, 28), (0.9, 19.4), (0.9, 9), (-0.9, 9), (-0.9, 19.4)]
    down = [front([(-2.0, 28), (2.0, 28), (0, 20.9)]), back(strip([(-6, 14.2), (6, 14.2)], 0.85))]
    buttons = raised(COAT, [front(oval(0, z, 1.05, count=14)) for z in (18.6, 15.5, 12.4)], 1.7, power=2.7)
    # Two strand grooves end exactly on a notch of the hairline; without overlap the hair touches itself along an edge.
    bridges = [box((-8.6, -8.2, 44), (0.5, 2.0, 0.5)), box((-5.6, -10.0, 45), (0.5, 1.7, 0.5))]
    return figure(body([front(trim)], down, right=(-13.6, -8.6, 22.6)), buttons, head(0.8, 0.0, ears=False), layered_hair(), bridges, gift, pair(shoe(SOCK)))


FIGUREN = {"h": h, "dk": dk, "dk-schoenen-plateau": platform_shoes, "dk-schoenen-net": dress_shoes, "dk-schoenen-sneakers": sneakers,
           "dk-schoenen-laarzen": boots, "hr": hr, "bilstein": bilstein, "eibach": eibach}
FIGURES = FIGUREN
