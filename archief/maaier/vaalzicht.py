"""Vaalzicht, de maaier. Alleen de vorm; de gewrichten zijn vlakke contactvlakken."""
from math import atan2, cos, pi, radians, sin

import numpy as np

from figuurset import basis as b
from figuurset import sdf as s

COLOURS = {
    "huid": "#dcd3d6", "oogwit": "#f6f1e4", "iris": "#d9952b", "glans": "#ffffff", "wimper": "#241f2b", "mond": "#7d5b66",
    "haar": "#ece7da", "mantel": "#454056", "voering": "#a9803a", "pak": "#2f2c3b", "sjerp": "#b98a3c",
    "hout": "#8a5a34", "blad": "#cfd3cf",
}
PRINTED = {"romp": "#454056", "arm_l": "#454056", "arm_r": "#454056", "been_l": "#2f2c3b", "been_r": "#2f2c3b", "zeis": "#8a5a34"}

EYE = (4.7, 99.4)


def face():
    move = lambda pts: [(EYE[0] + a, EYE[1] + c) for a, c in pts]
    eye = s.polygon(move([(-2.8, -.4), (-1.6, 1.8), (.8, 2.7), (3.2, 2.7), (3.4, .4), (2.2, -2.3), (-.6, -2.9), (-2.2, -2.0)]))
    iris = lambda a, c: np.hypot((a - EYE[0] - .4) / .95, (c - EYE[1]) / 1.35) - 2.0
    lash = s.stroke(move([(-2.9, .9), (-1.2, 2.5), (1.2, 3.2), (4.5, 3.6)]), [.4, .6, .75, .45])
    mouth = s.stroke([(-1.3, 94.5), (1.3, 94.7)], [.4, .4])
    glint = lambda x, z: np.minimum(np.hypot(x - EYE[0] + .3, z - EYE[1] - .7), np.hypot(x + EYE[0] + 1.1, z - EYE[1] - .7)) - .75
    return b.face(eye, iris, lash, None, mouth, glint)


def hood():
    shell = s.union(
        s.sweep([(0, -1, 92), (0, .5, 103.5), (0, 3, 111)], [11.5, 14.6, 8.5], [11.5, 13.6, 9.0], (0, 1, 0), 1.75),
        s.sweep([(0, -9, 112.2), (0, 1, 113.6), (0, 12, 109.5), (0, 21, 102.5), (0, 25.5, 93)], [2.2, 6.6, 7.6, 4.4, 1.1], [1.8, 3.2, 6.4, 4.2, 1.1], (0, 0, 1), 1.6), k=5)
    hollow = s.ellipsoid((0, -1, 103), (12.2, 12.6, 12.6))
    mouth = s.front(s.polygon([(0, 114.5), (7.8, 109.5), (11.2, 101), (8.6, 91), (0, 83), (-8.6, 91), (-11.2, 101), (-7.8, 109.5)]))
    return s.cut(shell, s.intersect(hollow, s.half((0, 1, 0), (0, 2, 0))), s.intersect(mouth, s.half((0, 1, 0), (0, -3, 0))))


def hair():
    cap = s.cut(s.ellipsoid((0, 1.4, 105.8), (11.9, 12.1, 12.1)), s.intersect(s.half((0, 1, 0), (0, -2, 0)), s.half((0, -.5, 1), (0, -9, 109))))
    return s.union(
        cap, s.sweep([(3, -8.5, 113), (-1.5, -12.6, 109), (-5.8, -12.6, 105.6), (-9.6, -10.2, 101.5)], [2.0, 3.4, 2.6, .8], [1.8, 1.9, 1.6, .8], (-.3, -1, .1), 1.4),
        s.sweep([(2.5, -8.5, 113), (4.6, -12.2, 109.2), (8.2, -11.0, 104.6)], [2.0, 2.9, .8], [1.8, 1.8, .8], (.4, -1, .1), 1.4),
        s.sweep([(2, -9, 113), (1.4, -13, 108.6), (.2, -13.4, 103.4)], [1.8, 2.3, .8], [1.6, 1.6, .8], (0, -1, .1), 1.4),
        s.sweep([(-9.6, -7, 105), (-11.6, -8.6, 96), (-9.6, -10.3, 87), (-5.6, -10.6, 78.5)], [1.8, 2.5, 2.3, .8], [1.6, 1.7, 1.6, .9], (-.8, -1, 0), 1.4),
        s.sweep([(9.6, -7, 105), (11.6, -8.6, 97), (10.4, -10, 90), (6.8, -10.4, 84)], [1.8, 2.4, 2.0, .8], [1.6, 1.7, 1.5, .9], (.8, -1, 0), 1.4))


def cape(grow=0.0, hem=0.0):
    """Openvallende mantel met scherpe plooien en een zoom in punten."""
    top, low = 88.0, 11.0

    def f(x, y, z):
        t = np.clip((top - z) / (top - low), 0, 1.1)
        wide = np.interp(t, [0, .1, .3, 1.1], [8.0, 13.5, 16.5, 28.0]).astype(np.float32) + grow
        deep = np.interp(t, [0, .1, .3, 1.1], [6.5, 9.5, 12.5, 22.0]).astype(np.float32) + grow
        yy = y - 1.0
        turn = np.arctan2(x, yy)
        wave = np.abs(((turn * 7 / pi) % 2) - 1)
        fold = 1 + (.17 * wave - .05) * np.clip(t * 1.6 - .1, 0, 1)
        d = (np.sqrt((x / wide) ** 2 + (yy / deep) ** 2) - fold) * np.minimum(wide, deep) * .8
        edge = low + hem + 13 * (1 - wave) + 5 * np.abs(turn) / pi
        return np.maximum(d, np.maximum((edge - z) * .6, z - top))
    return f


def mantle():
    gap = lambda x, y, z: y - np.maximum(np.interp(z, [10, 60, 72, 90], [1, 3.5, 7.2, 7.2]).astype(np.float32), 0 * x)
    outer = cape()
    inner = cape(-1.9, -20)
    shell = s.cut(outer, inner, gap)
    lining = s.cut(s.intersect(cape(-1.5, 1.2), s.invert(cape(-2.5, -20))), gap)
    collar = s.union(
        s.sweep([(0, .5, 91), (0, .5, 85), (0, .5, 79)], [8.6, 10.4, 10.2], [8.4, 8.6, 6.6], (0, 1, 0), 1.7),
        s.sweep([(0, -5, 86), (0, -7.8, 79), (0, -7.0, 68.5)], [7.0, 6.4, .9], [3.0, 2.0, 1.0], (0, -1, .1), 1.4), k=1.5)
    return s.union(shell, s.cut(collar, b.beside(b.SHOULDER))), lining


def torso():
    neck = s.limb([(0, 1, 82), (0, .4, 95)], [3.9, 3.6])
    robe = s.union(s.sweep([(0, .4, 80), (0, .4, 66), (0, .6, 56)], [9.2, 5.6, 7.0], [6.4, 4.8, 5.8], (0, 1, 0), 1.75),
                   s.ellipsoid((0, .6, 53.5), (7.5, 6.0, 7.2)), k=2)
    robe = s.union(s.cut(robe, b.beside(b.HIP), b.beside(b.SHOULDER)), b.socket(b.SHOULDER, 4.4))
    panel = s.union(
        s.sweep([(-.6, -5.4, 62), (-1.2, -7.2, 50), (-1.8, -8.4, 38), (-3.2, -9.0, 22)], [3.8, 5.0, 4.4, .9], [1.4, 1.5, 1.4, 1.0], (0, 1, 0), 1.4),
        s.sweep([(1.2, -5.2, 62), (2.4, -6.6, 50), (2.6, -7.2, 42), (3.4, -7.6, 33)], [3.2, 3.8, 3.0, .9], [1.4, 1.5, 1.4, 1.0], (0, 1, 0), 1.4))
    sash = s.intersect(s.sweep([(0, .5, 60), (0, .5, 65)], [7.0, 6.6], [6.3, 5.9], (0, 1, 0), 1.75), s.half((0, .12, 1), (0, 0, 65)), s.half((0, 0, -1), (0, 0, 60.6)))
    knot = s.sweep([(3.6, -5.4, 63), (5.0, -7.4, 57), (4.6, -8.6, 48)], [1.8, 2.0, .8], [1.3, 1.3, .9], (.2, -1, 0), 1.4)
    cloak, lining = mantle()
    zones = face()
    zones["huid"] = s.union(zones["huid"], neck, k=1)
    return {**zones, "haar": hair(), "mantel": s.union(s.union(hood(), cloak, k=1.5), panel), "voering": lining, "pak": robe, "sjerp": s.union(sash, knot)}


def limb_zones(zones, *tools):
    return {k: s.intersect(f, b.FLAT, *tools) for k, f in zones.items()}


def cap():
    return s.union(s.ellipsoid((3.4, 0, .4), (4.8, 5.8, 5.4)),
                   s.sweep([(4.2, 0, 4), (7.8, .2, -1), (8.4, .6, -9)], [3.6, 5.4, .9], [1.6, 1.7, 1.0], (1, 0, .4), 1.4), k=1.5)


def arm_free():
    inner = s.limb([(3.4, 0, 0), (3.8, 1.2, -15), (3.9, -2, -26)], [4.0, 2.8, 2.4])
    sleeve = s.sweep([(3.6, .4, -5), (3.9, 1.8, -14), (4.6, 1.6, -30)], [3.8, 4.6, 8.0], [3.5, 4.0, 5.2], (1, 0, 0), 1.5)
    sleeve = s.cut(sleeve, s.half((0, -.5, -1), (0, 1.6, -23)), s.sweep([(4.3, 1.8, -20), (4.6, 1.6, -30)], [3.4, 6.6], [2.6, 4.0], (1, 0, 0), 1.6))
    palm = s.sweep([(3.9, -2.2, -26), (3.8, -3.6, -30.5), (3.5, -5.0, -35)], [2.1, 2.7, 1.5], [1.6, 1.9, 1.3], (1, 0, 0), 1.7)
    thumb = s.limb([(3.7, -4.4, -28.4), (3.2, -6.8, -32)], [1.2, 1.0])
    return limb_zones({"mantel": s.union(cap(), sleeve, k=1), "pak": inner, "huid": s.union(palm, thumb, k=1)})


GRIP = np.array([4.6, -17.5, -17.5])
UP = np.array([sin(radians(b.SHOULDER.splay)), 0, cos(radians(b.SHOULDER.splay))])
SHAFT_RADIUS = 2.6


def arm_grip():
    inner = s.limb([(3.4, 0, 0), (3.8, 2.4, -14.5)], [4.0, 3.0])
    fore = s.limb([(3.8, 2.4, -14.5), tuple(GRIP + (0, 4, 0))], [3.0, 2.4])
    sleeve = s.sweep([(3.6, 1.0, -5), (3.9, 2.2, -13), (4.1, -3.5, -16.6), (4.6, -16, -18.4)], [3.8, 4.6, 5.0, 7.6], [3.5, 4.0, 4.0, 5.2], (1, 0, 0), 1.5)
    sleeve = s.cut(sleeve, s.half((0, -1, .3), (0, -10, -18)), s.sweep([(4.3, -7, -17.2), (4.6, -16, -18.4)], [3.4, 6.2], [2.6, 4.0], (1, 0, 0), 1.6))
    fist = s.ellipsoid(GRIP, (4.3, 4.4, 4.5))
    knuckles = [s.limb([GRIP + UP * h + (3.0, 1.2, 0), GRIP + UP * h + (1.6, -3.4, 0), GRIP + UP * h + (-2.4, -3.2, 0)], [1.3, 1.35, 1.2]) for h in (-2.9, -.95, 1.0, 2.9)]
    hand = s.cut(s.union(fist, *knuckles, k=.5), s.limb([GRIP - 12 * UP, GRIP + 12 * UP], [SHAFT_RADIUS + .15] * 2))
    return limb_zones({"mantel": s.union(cap(), sleeve, k=1), "pak": s.union(inner, fore), "huid": hand})


def leg():
    thigh = s.limb([(4.0, 0, 0), (4.1, -.4, -13), (4.0, -.8, -26)], [5.0, 4.6, 3.3], 1.7)
    shin = s.sweep([(4.0, -.8, -25), (4.1, .8, -34), (4.1, 1.0, -47)], [3.3, 3.5, 2.5], [3.3, 3.9, 2.7], (0, 1, 0), 1.7)
    hip = s.ellipsoid((3.0, 0, 0), (5.0, 6.2, 6.0))
    boot = s.sweep([(4.0, -.9, -23), (4.1, .7, -33), (4.1, 1.0, -48)], [5.2, 4.3, 3.2], [5.4, 4.8, 3.5], (0, 1, 0), 1.5)
    boot = s.cut(boot, s.half((0, 1.1, -1), (0, 0, -29)))
    foot = s.sweep([(4.2, 3.2, -50.4), (4.4, -4, -51.2), (4.7, -15.0, -52.6)], [3.9, 4.4, 1.0], [4.6, 3.4, 1.3], (0, 0, 1), 1.5)
    return limb_zones({"pak": s.union(thigh, shin, hip), "mantel": s.union(boot, foot, k=2)}, b.floor())


SCYTHE_TOP = 137.0


def scythe():
    """Rechtop in het xz-vlak, voet op z = 0; plat aan beide kanten om liggend te printen."""
    shaft = s.sweep([(0, 0, 3), (-1.6, 0, 35), (0, 0, 62), (1.0, 0, 95), (0, 0, SCYTHE_TOP)], SHAFT_RADIUS, SHAFT_RADIUS, (0, 1, 0), 2.6)
    foot = s.sweep([(0, 0, 2.6), (-.4, 0, 9)], [3.2, 2.9], [2.6, 2.6], (0, 1, 0), 2.6)
    outer, inner = [], []
    for t in np.linspace(0, 1, 24):
        a = radians(118 - 108 * t)
        outer.append((23 + 45 * cos(a) * 1.02, 94 + 44 * sin(a)))
        inner.append((22 + 45 * cos(a) * 1.05 - 1.0 * t, 94 + 44 * sin(a) - 13.5 * (1 - t) ** .75 - .6))
    crescent = s.polygon(outer + inner[::-1])

    def blade(x, y, z):
        d = crescent(x, z)
        return np.maximum(d - .5, np.abs(y) - np.clip(.9 - .42 * d, .8, 2.0))
    spur = s.sweep([(1, 0, 131), (-6, 0, 134.5), (-11, 0, 131)], [3.4, 2.6, .9], [2.0, 1.8, 1.0], (0, 1, 0), 1.5)
    bands = [s.sweep([(0, 0, h), (0, 0, h + 3)], 3.6, 2.9, (0, 1, 0), 3) for h in (118.5, 134.5)]
    return {"hout": shaft, "blad": s.union(blade, spur, k=1), "sjerp": s.union(foot, *bands)}


ARM_BOX, LEG_BOX = [(-1, 16), (-26, 14), (-40, 10)], [(-1, 16), (-20, 14), (-56, 10)]
PARTS = {
    "romp": (torso(), [(-36, 36), (-18, 32), (4, 124)]),
    "arm_l": (arm_free(), ARM_BOX), "arm_r": (arm_grip(), ARM_BOX), "been_l": (leg(), LEG_BOX),
    "zeis": (scythe(), [(-16, 74), (-4, 4), (-1, 144)]),
}


def pose(arm_l=0, arm_r=0, leg_l=0, leg_r=0, turn=0, slide=0):
    """turn draait de zeis om de steel, slide schuift hem door de hand."""
    right = b.SHOULDER.matrix(-1, arm_r)
    a = radians(b.SHOULDER.splay)
    lean = np.array([[cos(a), 0, sin(a)], [0, 1, 0], [-sin(a), 0, cos(a)]])
    t = radians(turn)
    spin = np.array([[cos(t), -sin(t), 0], [sin(t), cos(t), 0], [0, 0, 1]])
    hand = np.eye(4)
    hand[:3, :3] = lean.T @ spin
    height = b.SHOULDER.z + float(GRIP @ [sin(a), 0, cos(a)])
    hand[:3, 3] = GRIP * (-1, 1, 1) - lean.T @ (0, 0, height + slide)
    return {"romp": np.eye(4), "arm_l": b.SHOULDER.matrix(1, arm_l), "arm_r": right, "zeis": right @ hand,
            "been_l": b.HIP.matrix(1, leg_l), "been_r": b.HIP.matrix(-1, leg_r)}


NEUTRAL, MOVED = pose(4, 0), pose(-14, 30, -14, 22, turn=-35, slide=10)
FRAME = {"centre": (4, 2, 70), "height": 156, "moved_centre": (0, -10, 68), "size": (680, 900)}
