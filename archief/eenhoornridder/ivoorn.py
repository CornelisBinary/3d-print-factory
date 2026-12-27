"""Ivoorn, de eenhoornridder. Alleen de vorm; de gewrichten zijn vlakke contactvlakken."""
import numpy as np

from figuurset import basis as b
from figuurset import sdf as s

COLOURS = {
    "huid": "#f3cfb8", "oogwit": "#fbfaf6", "iris": "#1f8f8c", "glans": "#ffffff", "wimper": "#3a2320",
    "mond": "#a8574a", "haar": "#c4622f", "haarlicht": "#eb9a55", "pantser": "#f4eddd", "pak": "#235661",
    "hoorn": "#fff6df", "goud": "#e0ac48", "doek": "#3f8f8a",
}
PRINTED = {"romp": "#f3ecdc", "arm_l": "#c4622f", "arm_r": "#c4622f", "been_l": "#c4622f", "been_r": "#c4622f"}

EYE = (4.6, 99.8)


def around(points, centre):
    return [(centre[0] + a, centre[1] + c) for a, c in points]


def face():
    eye = s.polygon(s.smooth_loop(around(
        [(-2.7, -.4), (-2.3, 2.3), (0, 3.6), (2.5, 2.8), (3.1, .3), (2.3, -2.7), (.2, -3.7), (-1.9, -2.8)], EYE)))
    iris = lambda a, c: np.sqrt(((a - EYE[0]) / 2.25) ** 2 + ((c - EYE[1] + .1) / 3.5) ** 2) * 2.2 - 2.2
    lash = s.stroke(around([(-2.7, 1.9), (-1.4, 3.5), (.6, 4.0), (2.8, 3.1), (4.2, 1.3)], EYE), [.4, .55, .65, .75, .45])
    mouth = s.stroke([(-1.5, 94.9), (0, 94.4), (1.5, 94.9)], [.4, .5, .4])

    def glint(x, z):
        d = 1e6
        for side in (-1, 1):
            d = np.minimum(d, np.hypot(x - side * EYE[0] + .8, z - EYE[1] - 1.5) - .95)
        return d
    return b.face(eye, iris, lash, None, mouth, glint)


def hair():
    cap = s.ellipsoid((0, 1.8, 106.2), (12.9, 12.6, 12.4))
    window = s.front(s.polygon(s.smooth_loop([(0, 112), (8.5, 109), (10.8, 101), (9.5, 91), (0, 86), (-9.5, 91), (-10.8, 101), (-8.5, 109)])))
    cap = s.cut(cap, s.intersect(window, s.half((0, 1, 0), (0, -4.5, 0))), k=1)
    out = (0, -1, .15)
    fringe = [
        s.sweep([(1.5, -7.5, 116), (-4, -12.2, 112), (-8.4, -11.6, 106), (-10.8, -8.6, 99.5)], [2.6, 3.8, 3.1, .9], [2, 2.1, 1.8, .9], (-.5, -1, .2), 1.6),
        s.sweep([(2, -7.5, 116.4), (-.5, -12.6, 112), (-2.6, -13.2, 107.5), (-3.0, -12.8, 103.6)], [2.4, 3.2, 2.3, .8], [2, 1.9, 1.5, .8], out, 1.6),
        s.sweep([(2, -7.5, 116.2), (5.2, -12, 111.8), (8.6, -10.8, 106), (10.6, -7.8, 100)], [2.4, 3.6, 2.9, .9], [2, 2.1, 1.8, .9], (.5, -1, .2), 1.6),
    ]
    sides = [
        s.sweep([(-10.6, -5, 108), (-12.2, -6, 100), (-11.6, -7, 92), (-9.2, -8, 85.5)], [2.6, 3.0, 2.3, .8], [1.6, 1.8, 1.5, .9], (-1, -.5, 0), 1.6),
        s.sweep([(10.6, -5, 108), (12.2, -5.6, 101), (12.2, -6.4, 94), (10.6, -7.2, 88.5)], [2.6, 2.8, 2.1, .8], [1.6, 1.8, 1.5, .9], (1, -.5, 0), 1.6),
    ]
    mane = [
        s.sweep([(1, -6, 116), (1, 6, 116.6), (0, 15, 109), (-2, 17, 95), (-8, 16.5, 80), (-17, 18.5, 67), (-29, 20, 60)],
                [3, 5.2, 7, 7.6, 7.0, 4.8, 1.0], [2.4, 3.0, 4.2, 4.6, 4.0, 2.8, 1.0], [(0, 0, 1), (0, .3, 1), (0, 1, .6), (0, 1, 0), (0, 1, 0), (.1, 1, .2), (.2, 1, .4)], 1.6),
        s.sweep([(5, 5, 114), (7, 12, 105), (7, 14.5, 94), (4, 14.5, 80), (-2, 16, 66), (-8, 19, 53), (-18, 21, 44)],
                [3, 5.0, 5.6, 6.0, 5.6, 4.0, 1.0], [2.2, 3.2, 3.8, 3.8, 3.2, 2.4, 1.0], (.2, 1, .1), 1.6),
        s.sweep([(-6, 5, 114), (-9, 11, 105), (-10, 13.5, 95), (-13, 14, 86), (-19, 15, 79), (-26, 16, 76)],
                [3, 4.6, 5.0, 4.2, 2.8, .9], [2.2, 3.0, 3.6, 3.0, 2.2, .9], (-.4, 1, .1), 1.6),
    ]
    light = [
        s.sweep([(2.2, -7, 115.6), (3, 1, 117.4), (3.5, 11, 113.4), (3.4, 18, 104), (1, 20.4, 92), (-6, 20, 76), (-14, 22, 62), (-23, 23, 52)],
                [1.5, 2.6, 3.0, 3.2, 3.2, 2.8, 2.0, .9], [1.3, 1.6, 2.0, 2.2, 2.4, 2.2, 1.7, .9],
                [(0, 0, 1), (0, 0, 1), (0, .8, 1), (0, 1, .4), (0, 1, 0), (0, 1, 0), (0, 1, .3), (0, 1, .4)], 1.6),
    ]
    return s.union(cap, *mane, *sides, *fringe, k=1.2), s.union(*light)


def ears():
    outer = s.sweep([(7.6, 1, 109), (10.6, .4, 114.5), (13.2, 0, 119.6)], [2.6, 2.7, .7], [1.9, 1.7, .7], (.35, -1, .1), 1.8)
    hollow = s.sweep([(9.6, -1.5, 111.8), (11, -1.6, 114.6), (12.4, -1.4, 117.4)], [1.1, 1.3, .6], [1.1, 1.1, .7], (.35, -1, .1))
    return s.mirror(s.cut(outer, hollow))


def horn():
    root, tip = np.array([0, -9.0, 112.5]), np.array([0, -19.5, 134.0])
    axis = (tip - root) / np.linalg.norm(tip - root)
    u = np.array([1.0, 0, 0])
    v = np.cross(axis, u)
    length = np.linalg.norm(tip - root)

    def f(x, y, z):
        dx, dy, dz = x - root[0], y - root[1], z - root[2]
        h = dx * axis[0] + dy * axis[1] + dz * axis[2]
        a, c = dx * u[0], dy * v[1] + dz * v[2]
        t = np.clip(h / length, 0, 1)
        r = 3.1 - 2.2 * t
        turn = np.arctan2(c, a) + h * 2 * np.pi / (6.2 - 2.2 * t)
        r = r * (1 - .17 * np.abs(np.sin(turn / 2)) ** 3 * 1.4)
        return np.maximum((np.hypot(a, c) - r) * .8, np.maximum(h - length, -h - 3))
    return s.union(f, s.ellipsoid(tip, (.95, .95, .95)), k=.6)


def torso():
    room = [b.beside(b.HIP)]
    neck = s.limb([(0, 1, 82), (0, .4, 95)], [3.9, 3.6])
    suit = s.union(s.sweep([(0, .6, 74), (0, .4, 65), (0, .6, 58)], [6.6, 5.0, 6.2], [5.0, 4.3, 5.0]),
                   s.ellipsoid((0, .6, 54), (7.5, 5.8, 7.2)), k=2)
    suit = s.union(s.cut(suit, *room), b.socket(b.SHOULDER, 4.4))
    chest = s.union(s.ellipsoid((0, 0, 76.5), (9.4, 6.8, 7.6)), s.sweep([(0, -.4, 74), (0, -.8, 63.5)], [6.6, 1.2], [6.0, 4.6], p=1.7), k=3)
    ridge = s.sweep([(0, -5.6, 81), (0, -7.0, 75.5), (0, -5.2, 65)], [1.6, 2.2, .8], [1.0, 1.2, .8], (0, -1, 0), 1.4)
    collar = s.sweep([(0, 1, 82), (0, .9, 86.8)], [5.6, 6.3], [5.2, 6.0])
    collar = s.cut(collar, s.half((0, 0, -1), (0, 0, 86.2)), s.sweep([(0, -7, 91), (0, -5, 83)], [4.8, .8], [5, 4]))
    plate = s.cut(s.union(chest, ridge, k=1.2), b.beside(b.SHOULDER))
    armour = s.union(plate, collar, k=1)
    tail = lambda y, reach, low: s.sweep([(0, y * .85, 61), (0, y, 52), (0, y * 1.12, 43), (0, y * reach, low)],
                                         [3.4, 4.6, 4.0, .9], [1.3, 1.3, 1.3, 1.0], (0, 1, 0), 1.7)
    cloth = s.union(tail(-6.6, 1.3, 33), tail(7.2, 1.5, 30))
    belt = s.sweep([(0, .5, 60.4), (0, .5, 62.4)], [6.7, 6.2], [5.9, 5.6])
    belt = s.intersect(belt, s.half((0, 0, 1), (0, 0, 62.8)), s.half((0, 0, -1), (0, 0, 60.0)))
    gem = s.sweep([(0, -7.0, 64.2), (0, -7.2, 61.2), (0, -7.4, 57.6)], [.8, 2.0, .7], [.9, 1.3, .8], (0, 1, 0), 1.3)
    mane, light = hair()
    zones = face()
    zones["huid"] = s.union(zones["huid"], neck, k=1)
    return {**zones, "haar": s.union(mane, ears()), "haarlicht": light, "doek": cloth, "pantser": armour,
            "pak": suit, "hoorn": horn(), "goud": s.union(belt, gem)}


def limb_zones(zones, *tools):
    return {k: s.intersect(f, b.FLAT, *tools) for k, f in zones.items()}


def arm():
    upper = s.limb([(3.4, 0, 0), (3.7, 1.0, -8), (3.8, 1.4, -15)], [4.2, 3.1, 2.8])
    fore = s.limb([(3.8, 1.4, -15), (3.9, -1.6, -26)], [2.8, 2.4])
    palm = s.sweep([(3.8, -1.9, -26.5), (3.7, -3.0, -30.5), (3.3, -4.0, -34.5)], [2.2, 2.9, 1.8], [1.7, 2.0, 1.5], (1, 0, 0))
    thumb = s.limb([(3.6, -3.6, -28.2), (3.2, -5.9, -31.6)], [1.2, 1.0])
    shoulder = s.ellipsoid((3.6, 0, .6), (4.9, 6.0, 5.4))
    petal = s.sweep([(5.6, 0, 3), (7.6, .1, -3.5), (7.2, .4, -10.5)], [4.6, 4.6, .9], [1.6, 1.5, 1.0], (1, 0, .3), 1.7)
    bracer = s.sweep([(3.8, 1.9, -13.2), (3.9, .6, -18.5), (3.9, -1.7, -26.2)], [4.7, 3.6, 2.8], [4.3, 3.5, 2.7], (1, 0, 0))
    bracer = s.cut(bracer, s.half((0, -.5, -1), (0, 1.6, -15.4)))
    rim = s.intersect(s.sweep([(3.8, 1.2, -24.4), (3.9, -1.8, -26.8)], 3.4, 3.3, (1, 0, 0)),
                      s.half((0, .25, 1), (0, -1.4, -24.6)), s.half((0, -.25, -1), (0, -1.7, -26.2)))
    return limb_zones({"pak": s.union(upper, fore, s.union(palm, thumb, k=1)), "pantser": s.union(s.union(shoulder, petal, k=2), bracer), "goud": rim})


def leg():
    thigh = s.limb([(4.0, 0, 0), (4.2, -.3, -12), (4.1, -.6, -25)], [4.6, 4.8, 3.5])
    shin = s.sweep([(4.1, -.6, -24), (4.1, .6, -34), (4.1, 1.0, -48)], [3.5, 3.4, 2.5], [3.5, 3.8, 2.7], (0, 1, 0))
    knee = s.sweep([(4.2, -3.6, -19.5), (4.2, -5.0, -25), (4.2, -4.0, -32)], [.9, 2.9, .9], [.9, 1.5, .9], (0, 1, 0), 1.6)
    greave = s.sweep([(4.1, -.7, -21), (4.1, .2, -27), (4.1, 1.0, -34), (4.1, 1.0, -47)], [5.6, 4.5, 4.4, 2.9], [5.8, 4.7, 5.0, 3.2], (0, 1, 0))
    greave = s.cut(greave, s.half((0, .9, -1), (0, 0, -26)))
    foot = s.union(s.sweep([(4.2, 2.6, -50.6), (4.4, -4, -51.4), (4.6, -13.4, -52.8)], [3.7, 4.2, 1.5], [4.4, 3.4, 1.6], (0, 0, 1)),
                   s.limb([(4.1, 1.0, -46), (4.1, 1.0, -51)], [3.0, 3.8]), k=2)
    hip = s.union(s.ellipsoid((3.0, 0, 0), (5.2, 6.4, 6.2)),
                  s.sweep([(6.2, .3, 3), (8.4, .4, -5), (8.6, .8, -14)], [5.2, 5.0, .9], [1.7, 1.5, 1.0], (1, 0, .2), 1.7), k=2)
    cuff = s.intersect(s.sweep([(4.1, .8, -44), (4.1, 1.0, -48)], 3.8, 4.1, (0, 1, 0)),
                       s.half((0, 0, 1), (0, 0, -45.2)), s.half((0, 0, -1), (0, 0, -47)))
    return limb_zones({"pak": s.union(thigh, shin), "pantser": s.union(hip, greave, foot), "goud": s.union(knee, cuff)}, b.floor())


ARM_BOX, LEG_BOX = [(-1, 16), (-12, 12), (-40, 10)], [(-1, 18), (-20, 14), (-56, 10)]
PARTS = {
    "romp": (torso(), [(-32, 32), (-24, 34), (24, 138)]),
    "arm_l": (arm(), ARM_BOX), "been_l": (leg(), LEG_BOX),
}


def pose(arm_l=0, arm_r=0, leg_l=0, leg_r=0):
    return {"romp": np.eye(4), "arm_l": b.SHOULDER.matrix(1, arm_l), "arm_r": b.SHOULDER.matrix(-1, arm_r),
            "been_l": b.HIP.matrix(1, leg_l), "been_r": b.HIP.matrix(-1, leg_r)}


NEUTRAL, MOVED = pose(4, 4), pose(-35, 95, 26, -20)
