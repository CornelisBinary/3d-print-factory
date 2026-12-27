"""Wat beide figuren delen: schaal, scharnierplaatsen en de opbouw van het gezicht.

Voorkant is -Y, omhoog is +Z. Armen en benen staan in een eigen stelsel: het
draaipunt is de oorsprong, x wijst naar buiten en x = 0 is het vlakke contactvlak
waarop het deel ook geprint kan worden.
"""
from dataclasses import dataclass
from math import cos, radians, sin

import numpy as np

from figuurset import sdf as s


@dataclass(frozen=True)
class Joint:
    x: float
    z: float
    splay: float  # graden dat het deel naar buiten wijst
    pin: float = 6.5  # beoogde pendiameter, nog zonder klikvorm

    def matrix(self, side=1, swing=0.0):
        """side -1 hoort bij een gespiegeld deel (sdf.mirrored); swing > 0 draait naar voren."""
        a, t = radians(self.splay), radians(-swing)
        turn = np.array([[1, 0, 0], [0, cos(t), -sin(t)], [0, sin(t), cos(t)]])
        lean = np.array([[cos(a), 0, -sin(a)], [0, 1, 0], [sin(a), 0, cos(a)]])
        m = np.eye(4)
        m[:3, :3] = lean @ turn
        m[:3, 3] = self.x, 0, self.z
        flip = np.diag([side, 1, 1, 1])
        return flip @ m @ flip


HEIGHT = 120.0
SHOULDER = Joint(x=8.6, z=78.0, splay=9)
HIP = Joint(x=5.4, z=54.0, splay=3)

FLAT = s.half((-1, 0, 0))


def floor():
    """Zool in het stelsel van het been: vlak op de grond in de neutrale stand."""
    a = radians(HIP.splay)
    return s.half((-sin(a), 0, -cos(a)), (0, 0, -HIP.z / cos(a)))


def socket(joint, radius):
    """Vlak contactschijfje op de romp, precies op de draaias."""
    a = radians(joint.splay)
    n = np.array([cos(a), 0, sin(a)])
    c = np.array([joint.x, 0, joint.z])
    return s.mirror(s.intersect(s.sweep([c - 5 * n, c], radius, radius), s.half(n, c)))


def beside(joint):
    """Ruimte die vrij blijft voor het draaiende deel."""
    a = radians(joint.splay)
    return s.mirror(s.half((-cos(a), 0, -sin(a)), (joint.x, 0, joint.z)))


def head():
    skull = s.ellipsoid((0, 0.8, 105.5), (11.2, 11.6, 11.6))
    cheeks = s.ellipsoid((0, -2.6, 99.2), (9.6, 8.5, 7.8))
    chin = s.ellipsoid((0, -6.6, 93.2), (2.6, 2.6, 2.4))
    nose = s.ellipsoid((0, -11.2, 97.4), (0.9, 1.3, 1.1))
    return s.union(s.union(skull, cheeks, chin, k=5), nose, k=1.4)


def face(eye, iris, lash, brow, mouth, glint):
    """Zones van een gezicht; alle invoer is 2D in (|x|, z), behalve de mond in (x, z)."""
    base = head()
    region = s.front(eye, both=True)
    skin = s.cut(base, s.intersect(region, s.invert(s.offset(base, -1.0))),
                 s.intersect(s.front(mouth), s.invert(s.offset(base, -0.9))))
    shine = s.front(glint)

    def layer(shape, height):
        return s.intersect(shape, s.offset(base, height), s.invert(s.offset(base, -2.5)))
    coloured = s.intersect(region, s.front(iris, both=True))
    return {
        "huid": skin,
        "mond": layer(s.front(mouth), -0.4),
        "oogwit": layer(s.front(lambda a, c: eye(a, c) - .35, both=True), -0.9),
        "iris": s.cut(layer(coloured, -0.35), shine),
        "glans": layer(s.intersect(region, shine), -0.15),
        "wimper": s.union(*[layer(s.front(g, both=True), 0.5) for g in (lash, brow) if g]),
    }
