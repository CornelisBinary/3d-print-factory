"""Shared building blocks: head, hair, body, shoes and relief. Millimetres; front is -Y, soles at z=0."""

import functools
import hashlib
import io
import math
import os
from pathlib import Path

import cadquery as cq
import numpy as np
from scipy.interpolate import PchipInterpolator, splev, splprep
from scipy.spatial import ConvexHull

V = cq.Vector
BASE_HEIGHT = 2.0
BASE_RADIUS = 15.5
RELIEF = 0.8
LINE = 0.95
RING_POINTS = 16
CACHE = Path(__file__).resolve().parent / "build" / "cache"
# Sketches skip the slow final fuse; they are for looking only, never for export.
SKETCH = os.environ.get("FIGUREN_SCHETS") == "1"


# --- stored parts --------------------------------------------------------------

def _source(function, seen):
    """Text of a function and of everything from this module that it uses."""
    if function.__name__ in seen:
        return ""
    seen.add(function.__name__)
    codes, names = [function.__code__], set()
    text = ""
    while codes:
        code = codes.pop()
        names.update(code.co_names)
        text += code.co_code.hex() + repr([c for c in code.co_consts if not hasattr(c, "co_code")]) + repr(code.co_names)
        codes += [c for c in code.co_consts if hasattr(c, "co_code")]
    for name in sorted(names):
        value = globals().get(name)
        value = getattr(value, "__wrapped__", value)
        if hasattr(value, "__code__"):
            text += _source(value, seen)
        elif isinstance(value, (int, float, str, list, tuple)):
            text += name + repr(value)
    return text + repr(function.__defaults__)


def _key(value):
    if isinstance(value, cq.Shape):
        data = io.BytesIO()
        value.exportBrep(data)
        return hashlib.sha256(data.getvalue()).hexdigest()
    if isinstance(value, (list, tuple)):
        return "[" + ",".join(map(_key, value)) + "]"
    if isinstance(value, dict):
        return "{" + ",".join(f"{n}:{_key(v)}" for n, v in sorted(value.items())) + "}"
    if isinstance(value, V):
        return repr(value.toTuple())
    return repr(value)


def stored(function):
    """Keep the result as BREP; a change in the code or the arguments gives a new file."""
    @functools.wraps(function)
    def inner(*args, **options):
        text = cq.__version__ + function.__name__ + str(SKETCH) + _source(function, set()) + _key(args) + _key(options)
        path = CACHE / f"{function.__name__}-{hashlib.sha256(text.encode()).hexdigest()[:20]}.brep"
        if path.exists():
            return cq.Shape.importBrep(str(path))
        shape = function(*args, **options)
        CACHE.mkdir(parents=True, exist_ok=True)
        partial = path.with_suffix(f".{os.getpid()}")
        shape.exportBrep(str(partial))
        os.replace(partial, path)
        # Read back: a fresh shape and a stored one would give different keys further on.
        return cq.Shape.importBrep(str(path))
    return inner


# --- volumes -----------------------------------------------------------------

def ring(at, half, low, high, power=2.5, axis="z", grow=0.0):
    """Closed superellipse; `half` is the half width in X, low..high the span in the other direction."""
    centre, radius = (low + high) / 2, (high - low) / 2 + grow
    half += grow
    points = []
    for a in np.linspace(0, 2 * math.pi, RING_POINTS, endpoint=False):
        c, s = math.cos(a), math.sin(a)
        u = half * math.copysign(abs(c) ** (2 / power), c)
        v = centre + radius * math.copysign(abs(s) ** (2 / power), s)
        points.append(V(u, v, at) if axis == "z" else V(u, at, v))
    return cq.Wire.assembleEdges([cq.Edge.makeSpline(points, periodic=True)])


def loft(sections, grow=0.0, power=2.5, axis="z", ruled=False):
    """Loft through (position, half width, low, high); `grow` offsets the whole surface."""
    first, last = sections[0][0], sections[-1][0]
    middle, factor = (first + last) / 2, 1 + 2 * grow / abs(last - first)
    return cq.Solid.makeLoft(
        [ring(middle + (s[0] - middle) * factor, *s[1:], power=power, axis=axis, grow=grow) for s in sections], ruled)


def hull(points):
    points = np.array(points, float)
    shape = ConvexHull(points)
    faces = [cq.Face.makeFromWires(cq.Wire.makePolygon([V(*points[i]) for i in s], close=True)) for s in shape.simplices]
    solid = cq.Solid.makeSolid(cq.Shell.makeShell(faces))
    return solid.fix().clean()


def prism(points, start, end, axis="y"):
    """Extrude an outline; its coordinates are (x,z) for y, (y,z) for x and (x,y) for z."""
    place = {"y": lambda a, b: V(a, start, b), "x": lambda a, b: V(start, a, b), "z": lambda a, b: V(a, b, start)}[axis]
    along = {"y": V(0, end - start, 0), "x": V(end - start, 0, 0), "z": V(0, 0, end - start)}[axis]
    face = cq.Face.makeFromWires(cq.Wire.makePolygon([place(*p) for p in points], close=True))
    return cq.Solid.extrudeLinear(face, along)


def front(points, depth=0.0):
    return prism(points, -45, depth)


def back(points, depth=0.0):
    return prism(points, 45, depth)


def rod(start, end, r1, r2=None):
    start, end = V(*start), V(*end)
    r2 = r1 if r2 is None else r2
    if abs(r1 - r2) < 1e-6:
        return cq.Solid.makeCylinder(r1, (end - start).Length, start, end - start)
    return cq.Solid.makeCone(r1, r2, (end - start).Length, start, end - start)


def ball(centre, radius):
    return cq.Solid.makeSphere(radius, V(0, 0, 0), V(0, 0, 1), -90, 90, 360).translate(V(*centre))


def box(centre, size, fillet=0.0, edges=None):
    b = cq.Workplane("XY").box(*size)
    if fillet:
        b = b.edges(edges).fillet(fillet)
    return b.val().translate(V(*centre))


def mirror(shape):
    return shape.mirror("YZ")


# --- outlines ----------------------------------------------------------------

def smooth(points, count=14, closed=False):
    points = np.array(points + points[:1] if closed else points, float)
    if len(points) < 3:
        return [tuple(p) for p in points]
    knots, _ = splprep(points.T, s=0, k=min(3, len(points) - 1), per=closed)
    samples = np.array(splev(np.linspace(0, 1, count + (1 if closed else 0)), knots)).T
    return [tuple(p) for p in (samples[:-1] if closed else samples)]


def strip(points, width=LINE, taper=0.0, count=9):
    """Outline of a drawn line; taper 1 gives the narrow ends of a hair strand."""
    path = np.array(smooth(points, count), float)
    step = np.gradient(path, axis=0)
    normal = np.stack([-step[:, 1], step[:, 0]], 1) / np.linalg.norm(step, axis=1)[:, None]
    widths = width / 2 * (1 - taper * 0.7 * np.abs(np.linspace(-1, 1, len(path))) ** 3)
    return [tuple(p) for p in path + normal * widths[:, None]] + [tuple(p) for p in (path - normal * widths[:, None])[::-1]]


def oval(x, z, rx, rz=None, count=22):
    rz = rx if rz is None else rz
    return [(x + rx * math.cos(a), z + rz * math.sin(a)) for a in np.linspace(0, 2 * math.pi, count, endpoint=False)]


def star(x, z, outer, inner=0.42, tips=5):
    return [(x + r * math.sin(a), z + r * math.cos(a)) for i in range(2 * tips)
            for a, r in [(i * math.pi / tips, outer if i % 2 == 0 else outer * inner)]]


def rectangle(x, z, w, h, angle=0.0):
    c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    return [(x + a * w / 2 * c - b * h / 2 * s, z + a * w / 2 * s + b * h / 2 * c)
            for a, b in [(-1, -1), (1, -1), (1, 1), (-1, 1)]]


# --- relief that follows a surface -------------------------------------------

def raised(surface, prisms, height=RELIEF, **options):
    shell = loft(surface, height, **options)
    return [shell.intersect(p) for p in prisms]


def engraved(prisms, *cores):
    """Cutters that stop at the given cores, so every groove has the same depth."""
    return [p.cut(*cores) for p in prisms]


def join(*parts):
    flat = _flat(parts)
    if len(flat) == 1:
        return flat[0]
    result = flat[0].fuse(*flat[1:])
    # OCCT can silently drop parts; then the outline no longer covers all of them.
    have, boxes = result.BoundingBox(), [p.BoundingBox() for p in flat]
    for side, pick in (("min", min), ("max", max)):
        for axis in "xyz":
            want = pick(getattr(b, axis + side) for b in boxes)
            if abs(getattr(have, axis + side) - want) > 0.3:
                raise ValueError(f"samenvoegen verloor een deel: {axis}{side} is {getattr(have, axis + side):.2f}, hoort {want:.2f}")
    return result


def cut(shape, tools):
    return shape.cut(*tools) if tools else shape


# --- head and face -----------------------------------------------------------

SKULL = [(27.0, 1.9, -7.4, -2.0), (28.4, 3.7, -8.7, 1.0), (31, 5.8, -9.4, 4.5), (35, 8.0, -9.7, 7.5),
         (40, 9.2, -9.5, 9.0), (45, 9.4, -9.0, 9.3), (50, 8.4, -7.8, 8.4), (54, 5.8, -5.0, 6.0), (56, 2.6, -2.0, 3.0)]


@stored
def head(mouth=0.0, brow=0.0, ears=True, beard=False, hidden_eye=False):
    """mouth: height of the mouth corners (+ smiles); brow: how far the inner ends drop."""
    core, up, dents = loft(SKULL, -0.7, 2.3), [], []
    for side in (-1, 1):
        if hidden_eye and side < 0:
            continue
        x = 4.3 * side
        lid = [(x - 2.5 * side, 39.4), (x - 1.2 * side, 41.0), (x + 0.8 * side, 41.1), (x + 2.7 * side, 39.8)]
        almond = smooth(lid, 9) + smooth([(x + 2.4 * side, 39.7), (x, 38.2), (x - 2.4 * side, 39.3)], 7)[1:-1]
        dents.append(front(almond, -3))
        up.append(front(strip(lid, 0.85), -3))
        up.append(front(strip([(x - 2.6 * side, 42.5 - brow), (x + 0.4 * side, 43.5), (x + 3.0 * side, 42.5)], 1.0), -3))
    dents.append(front(strip([(-1.9, 31.2 + mouth), (0, 31.2 - mouth * 0.4), (1.9, 31.2 + mouth)], 0.95), -3))
    skull = cut(loft(SKULL, 0, 2.3), engraved(dents, core))
    shell = loft(SKULL, RELIEF, 2.3)
    parts = [shell.intersect(p) for p in up]
    if beard:
        edge = [(-10, 36.5), (-7.6, 34.6), (-4.6, 32.6), (-2.6, 33.2), (2.6, 33.2), (4.6, 32.6), (7.6, 34.6), (10, 36.5), (10, 24), (-10, 24)]
        whiskers = [front(strip([(x, 30.0 - abs(x) * 0.02), (x * 0.86, 27.2 + abs(x) * 0.25)], 0.85), -3) for x in (-4.6, -2.8, -0.95, 0.95, 2.8, 4.6)]
        patch = shell.intersect(prism(edge, -45, 1)).cut(front(rectangle(0, 31.2, 4.6, 1.05), -3))
        parts.append(cut(patch, engraved(whiskers, loft(SKULL, 0.1, 2.3))))
    eyes = loft(SKULL, 0.25, 2.3)
    for side in (-1, 1):
        if not (hidden_eye and side < 0):
            parts.append(eyes.intersect(front(oval(4.3 * side, 39.6, 1.35, 1.45), -3)).cut(
                front(oval(4.3 * side - 0.1, 39.7, 0.55, count=12), -3)))
    parts.append(hull([(-0.5, -8.6, 38.6), (0.5, -8.6, 38.6), (0, -9.9, 37.8), (0, -11.5, 34.7), (-1.3, -9.2, 34.3), (1.3, -9.2, 34.3), (0, -9.0, 33.4)]))
    if ears:
        ear = prism(oval(-0.4, 38.4, 1.9, 3.0), 7.5, 10.5, "x").cut(prism(oval(-0.5, 38.6, 0.9, 1.9, 14), 9.8, 12, "x"))
        parts += [ear, mirror(ear)]
    return join(skull, parts)


# --- hair --------------------------------------------------------------------

CAP = [(34, 10.6, -10.8, 11.2), (40, 11.3, -11.3, 11.8), (46, 11.5, -11.3, 11.8), (52, 11.0, -10.5, 11.0),
       (56, 9.3, -8.6, 9.3), (58.4, 6.6, -6.0, 6.6), (59.6, 3.8, -3.4, 3.8), (60, 1.1, -1.0, 1.1)]


@stored
def hair(hairline, strands, nape, slab, cap=CAP, depth=2.0, side_strands=(), locks=(), tips=7, power=2.7):
    """Cap and back hair cut to the drawn hairline.

    hairline: lower edge seen from the front, left to right; strands: grooves seen from the front;
    slab: back hair as sections from the nape up; side_strands: grooves seen from the side;
    locks: (root, tip, width) of loose pointed locks that stand out from the back hair."""
    shape = loft(cap, 0, power).fuse(loft(slab, 0, power))
    cores = [loft(cap, -RELIEF, power), loft(slab, -RELIEF, power)]
    tools = [prism(hairline + [(16, 14), (-16, 14)], -45, depth)]
    width = slab[0][1]
    teeth, xs = [], np.linspace(-width - 1, width + 1, 2 * tips + 1)
    for i, x in enumerate(xs):
        teeth.append((x, nape + (0 if i % 2 else 2.4) + 1.2 * (x / width) ** 2))
    tools.append(back(teeth + [(18, nape - 12), (-18, nape - 12)], depth))
    grooves = [front(strip(s, LINE, 1.0), 0) for s in strands]
    at = PchipInterpolator([s[0] for s in slab], [s[1] for s in slab])
    bottom, top = slab[0][0], 58.5
    for k in np.linspace(-0.78, 0.78, tips + 1):
        line = [(k * float(at(min(max(z, bottom), slab[-1][0]))) * f, z)
                for z, f in ((nape - 1, 1.0), ((nape + top) / 2, 1.0), (top - 7, 1.0), (top, 0.45))]
        grooves.append(back(strip(line, LINE, 0.9), 3))
    for s in side_strands:
        outline = strip(s, LINE, 0.8)
        grooves += [prism(outline, 5, 30, "x"), prism(outline, -5, -30, "x")]
    tools += engraved(grooves, *cores)
    shape = cut(shape, tools)
    return join(shape, [lock(*l) for l in locks]) if locks else shape


def lock(root, tip, width):
    """Leaf-shaped lock from inside the hair to a point just outside it."""
    root, tip = V(*root), V(*tip)
    out = V(root.x, root.y - 3, 0).normalized()
    side = V(-out.y, out.x, 0) * (width / 2)
    belly = root + (tip - root) * 0.45
    points = [root - out, belly + side - out * 0.5, belly - side - out * 0.5, belly + out * 0.55, belly - out * 2.4,
              tip + side * 0.22, tip - side * 0.22, tip - out * 1.3]
    return hull([p.toTuple() for p in points])


# --- body --------------------------------------------------------------------

COAT = [(10, 9.3, -6.5, 6.5), (11, 9.35, -6.55, 6.55), (13.5, 8.9, -6.2, 6.2), (17.5, 8.1, -5.7, 5.7), (22, 7.4, -5.3, 5.3), (25, 6.6, -4.8, 4.8),
        (27, 4.6, -3.8, 3.8), (27.8, 3.0, -2.6, 2.6)]
LONG_COAT = [(7, 10.2, -7.0, 7.0), (8, 10.2, -7.0, 7.0), (11, 9.6, -6.6, 6.6), (16, 8.5, -5.9, 5.9)] + COAT[4:]


@stored
def body(up=(), down=(), coat=COAT, right=(-12.4, -3.0, 20.6), left=(12.4, -3.0, 20.6), leg=2.55, leg_x=3.7, floor=0.0):
    """Coat with raised (`up`) and recessed (`down`) details, legs, neck, arms and hands."""
    hem = coat[0]
    shape = cut(loft(coat, 0, 2.7), engraved(down, loft(coat, -RELIEF, 2.7)))
    parts = raised(coat, up, power=2.7) if up else []
    # The bevel under the hem prints without support.
    parts.append(loft([(hem[0] - 1.8, hem[1] - 2.6, -3.6, 3.6), (hem[0] + 0.3, hem[1] - 0.25, hem[2] + 0.25, hem[3] - 0.25)], 0, 2.7, ruled=True))
    parts += [rod((x, 0, floor), (x, 0, hem[0] + 3), leg) for x in (-leg_x, leg_x)]
    parts.append(rod((0, 0.8, 24), (0, 0.8, 34), 3.6))
    for side, hand in ((-1, right), (1, left)):
        shoulder = V(5.6 * side, 0, 23.6)
        reach = V(*hand) - shoulder
        wrist = shoulder + reach * ((reach.Length - 1.6) / reach.Length)
        parts += [ball(shoulder.toTuple(), 2.3), rod(shoulder.toTuple(), wrist.toTuple(), 2.2, 2.45), ball(hand, 2.35)]
    return join(shape, parts)


def base():
    return cq.Solid.makeCylinder(BASE_RADIUS, BASE_HEIGHT, V(0, 0.5, -BASE_HEIGHT))


@stored
def shoe(profile, length=8.6, width=6.0, sole=1.2, heel=False, toe=-6.2, height=4.4):
    """Side profile crossed with a rounded plan; a wider sole gives the seam."""
    plan = lambda extra: smooth([(-width / 2 - extra, toe + length - 1.6), (-width / 2 - extra, toe + 3.4), (-width / 3 - extra * 0.7, toe + 0.9 - extra * 0.7),
                                 (0, toe - extra), (width / 3 + extra * 0.7, toe + 0.9 - extra * 0.7), (width / 2 + extra, toe + 3.4),
                                 (width / 2 + extra, toe + length - 1.6), (width / 3, toe + length + extra), (-width / 3, toe + length + extra)], 24, True)
    side = [(toe + a * length, sole - 0.2 + b * (height - sole + 0.2)) for a, b in smooth(profile, 12)]
    upper = prism(plan(0), 0, height + 3, "z").intersect(prism(side + [(toe + length + 1, side[-1][1]), (toe + length + 1, sole - 0.2), (toe - 1, sole - 0.2)], -9, 9, "x"))
    sole_shape = prism(plan(0.35), 0, sole, "z")
    if heel:
        sole_shape = sole_shape.cut(prism([(toe + 0.50 * length, -1), (toe + 0.66 * length, -1), (toe + 0.66 * length, 0.8), (toe + 0.50 * length, 0.8)], -9, 9, "x"))
    return join(upper, sole_shape)


SOCK = [(-0.02, 0.18), (0.10, 0.42), (0.34, 0.60), (0.52, 0.95), (0.75, 1.0), (1.0, 1.0)]
DRESS = [(-0.02, 0.05), (0.15, 0.30), (0.42, 0.52), (0.58, 0.95), (0.78, 1.0), (1.0, 1.0)]


def pair(one, x=3.7):
    return [one.translate(V(-x, 0, 0)), one.translate(V(x, 0, 0))]


def _flat(parts):
    return [p for part in parts for p in (part if isinstance(part, (list, tuple)) else [part])]


@stored
def _whole(parts):
    """Fuse and drop the tiny voids that stay enclosed between overlapping parts."""
    shape = join(*parts)
    solids = []
    for solid in shape.Solids():
        shells = solid.Shells()
        if len(shells) > 1:
            solid = cq.Solid.makeSolid(max(shells, key=lambda s: s.BoundingBox().DiagonalLength)).fix()
        solids.append(solid)
    return solids[0] if len(solids) == 1 else cq.Compound.makeCompound(solids)


def figure(*parts, with_base=True):
    """One solid standing on z=0."""
    if with_base:
        parts = [*parts, base()]
    shape = cq.Compound.makeCompound(_flat(parts)) if SKETCH else _whole(_flat(parts))
    return shape.translate(V(0, 0, BASE_HEIGHT if with_base else 0))


def text(value, size, height, centre, back_side=False):
    plane = cq.Plane(origin=centre, xDir=(-1 if back_side else 1, 0, 0), normal=(0, 1 if back_side else -1, 0))
    return cq.Workplane(plane).text(value, size, height, font="Arial Black", combine=False).vals()
