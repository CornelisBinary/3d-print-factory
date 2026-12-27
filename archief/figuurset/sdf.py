"""Afstandsvelden: negatief is binnen, millimeters. Vormen zijn functies f(x, y, z)."""
import numpy as np
from scipy.interpolate import CubicSpline, PchipInterpolator
from vtkmodules.util.numpy_support import numpy_to_vtk, vtk_to_numpy
from vtkmodules.vtkCommonCore import vtkPoints
from vtkmodules.vtkCommonDataModel import vtkImageData
from vtkmodules.vtkFiltersCore import vtkFlyingEdges3D, vtkReverseSense

FAR = 6.0


def union(*fs, k=0.0):
    def f(x, y, z):
        d = fs[0](x, y, z)
        for g in fs[1:]:
            e = g(x, y, z)
            if k:
                h = np.maximum(k - np.abs(d - e), 0) / k
                d = np.minimum(d, e) - h * h * k / 4
            else:
                d = np.minimum(d, e)
        return d
    return f


def intersect(*fs, k=0.0):
    inner = union(*[invert(g) for g in fs], k=k)
    return invert(inner)


def invert(g):
    return lambda x, y, z: -g(x, y, z)


def cut(f, *tools, k=0.0):
    return intersect(f, *[invert(t) for t in tools], k=k)


def offset(f, d):
    return lambda x, y, z: f(x, y, z) - d


def mirror(f):
    return lambda x, y, z: f(np.abs(x), y, z)


def half(normal, point=(0, 0, 0)):
    """Halfruimte: alles aan de kant tegenover de normaal."""
    n = np.asarray(normal, float) / np.linalg.norm(normal)
    c = float(n @ np.asarray(point, float))
    return lambda x, y, z: x * n[0] + y * n[1] + z * n[2] - c


def ellipsoid(c, r):
    def f(x, y, z):
        a, b, g = x - c[0], y - c[1], z - c[2]
        k0 = np.sqrt((a / r[0]) ** 2 + (b / r[1]) ** 2 + (g / r[2]) ** 2)
        k1 = np.sqrt((a / r[0] ** 2) ** 2 + (b / r[1] ** 2) ** 2 + (g / r[2] ** 2) ** 2)
        return k0 * (k0 - 1) / (k1 + 1e-4)
    return f


def sweep(points, width, thick, normal=(0, 1, 0), p=2.0, n=22):
    """Vloeiende baan met verlopende doorsnede; p < 2 geeft een scherpe rug."""
    P = np.asarray(points, float)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    s /= s[-1]
    curve = CubicSpline(s, P) if len(P) > 2 else (lambda t: P[0] + np.outer(t, P[1] - P[0]))
    t = np.linspace(0, 1, n if len(P) > 2 else 2)
    N = np.broadcast_to(np.asarray(normal, float), P.shape)
    along = lambda v: PchipInterpolator(s, v)(t) if len(P) > 2 else np.interp(t, s, v)
    S = curve(t)
    W = along(np.broadcast_to(np.asarray(width, float), len(P)))
    H = along(np.broadcast_to(np.asarray(thick, float), len(P)))
    N = np.stack([np.interp(t, s, N[:, i]) for i in range(3)], 1)
    T = np.gradient(S, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None]
    N = N - (N * T).sum(1)[:, None] * T
    N /= np.linalg.norm(N, axis=1)[:, None]
    B = np.cross(T, N)
    reach = max(W.max(), H.max()) + FAR
    lo, hi = S.min(0) - reach, S.max(0) + reach

    def f(x, y, z):
        out = np.full(np.broadcast_shapes(x.shape, y.shape, z.shape), FAR, np.float32)
        pick = [np.nonzero((a.ravel() > l) & (a.ravel() < h))[0] for a, l, h in zip((x, y, z), lo, hi)]
        if min(map(len, pick)) == 0:
            return out
        X, Y, Z = x[pick[0]], y[:, pick[1]], z[:, :, pick[2]]
        best = np.full((len(pick[0]), len(pick[1]), len(pick[2])), FAR, np.float32)
        for i in range(len(S) - 1):
            a, d = S[i], S[i + 1] - S[i]
            h = np.clip(((X - a[0]) * d[0] + (Y - a[1]) * d[1] + (Z - a[2]) * d[2]) / (d @ d), 0, 1)
            q = (X - a[0] - h * d[0], Y - a[1] - h * d[1], Z - a[2] - h * d[2])
            dot = lambda A: sum(q[j] * (A[i, j] + h * (A[i + 1, j] - A[i, j])) for j in range(3))
            w, e = W[i] + h * (W[i + 1] - W[i]), H[i] + h * (H[i + 1] - H[i])
            r = (np.abs(dot(B) / w) ** p + np.abs(dot(N) / e) ** p + np.abs(dot(T) / e) ** p) ** (1 / p)
            np.minimum(best, (r - 1) * e, out=best)
        out[np.ix_(*pick)] = best
        return out
    return f


def limb(points, radii, p=2.0, normal=(0, 1, 0)):
    return sweep(points, radii, radii, normal, p)


def smooth_loop(points, n=60):
    P = np.asarray(points + points[:1], float)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    return CubicSpline(s, P, bc_type="periodic")(np.linspace(0, s[-1], n, endpoint=False))


def polygon(points):
    """2D-afstand tot een gesloten veelhoek; geeft g(a, b)."""
    P = np.asarray(points, float)

    def g(a, b):
        d = np.full(np.broadcast_shapes(a.shape, b.shape), 1e6)
        inside = np.zeros(d.shape, bool)
        for (ax, ay), (bx, by) in zip(P, np.roll(P, -1, axis=0)):
            ex, ey = bx - ax, by - ay
            h = np.clip(((a - ax) * ex + (b - ay) * ey) / (ex * ex + ey * ey + 1e-9), 0, 1)
            d = np.minimum(d, (a - ax - h * ex) ** 2 + (b - ay - h * ey) ** 2)
            if by != ay:
                inside ^= ((ay > b) != (by > b)) & (a < ex * (b - ay) / ey + ax)
        return (np.sqrt(d) * np.where(inside, -1, 1)).astype(np.float32)
    return g


def stroke(points, radii, n=14):
    """2D-penseelstreek met verlopende dikte; geeft g(a, b)."""
    P = np.asarray(points, float)
    s = np.linspace(0, 1, len(P))
    t = np.linspace(0, 1, n)
    S = CubicSpline(s, P)(t) if len(P) > 2 else np.stack([np.interp(t, s, P[:, i]) for i in (0, 1)], 1)
    R = np.interp(t, s, radii)

    def g(a, b):
        d = np.float32(1e6)
        for i in range(n - 1):
            ex, ey = S[i + 1] - S[i]
            h = np.clip(((a - S[i, 0]) * ex + (b - S[i, 1]) * ey) / (ex * ex + ey * ey), 0, 1)
            d = np.minimum(d, np.hypot(a - S[i, 0] - h * ex, b - S[i, 1] - h * ey) - R[i] - h * (R[i + 1] - R[i]))
        return d
    return g


def front(g, both=False):
    """2D-vorm in het vooraanzicht (x, z), alleen aan de voorkant (y < 0)."""
    return lambda x, y, z: np.maximum(g(np.abs(x) if both else x, z), y)


def mesh(f, bounds, voxel=0.4):
    """vtkPolyData van het nulvlak; zoekt eerst grof waar de vorm zit."""
    def axes(b, h):
        return [np.arange(lo, hi + h, h, dtype=np.float32) for lo, hi in b]

    def sample(ax):
        x, y, z = ax
        v = f(x[:, None, None], y[None, :, None], z[None, None, :])
        return np.broadcast_to(v, (len(x), len(y), len(z)))
    ax = axes(bounds, 1.5)
    hit = np.nonzero(sample(ax) < 1.5)
    tight = [(max(lo, a[i.min()] - 2), min(hi, a[i.max()] + 2)) for a, i, (lo, hi) in zip(ax, hit, bounds)]
    ax = axes(tight, voxel)
    v = np.array(sample(ax), np.float32)
    for i in range(3):
        edge = np.moveaxis(v, i, 0)
        edge[0], edge[-1] = np.maximum(edge[0], .01), np.maximum(edge[-1], .01)
    img = vtkImageData(dimensions=v.shape, spacing=(voxel,) * 3, origin=[float(a[0]) for a in ax])
    img.GetPointData().SetScalars(numpy_to_vtk(v.ravel(order="F"), deep=True))
    fe = vtkFlyingEdges3D()
    fe.SetInputData(img)
    fe.SetValue(0, 0)
    fe.ComputeNormalsOn()
    fe.ComputeGradientsOff()
    fe.ComputeScalarsOff()
    fe.Update()
    return fe.GetOutput()


def mirrored(poly):
    """Spiegelbeeld in x, met de vlakken weer naar buiten gericht."""
    turn = vtkReverseSense()
    turn.SetInputData(poly)
    turn.ReverseCellsOn()
    turn.ReverseNormalsOff()
    turn.Update()
    out = turn.GetOutput()
    flip = np.array([-1, 1, 1], np.float32)
    pts = vtkPoints()  # eigen punten: de filteruitvoer deelt ze met het origineel
    pts.SetData(numpy_to_vtk(vtk_to_numpy(poly.GetPoints().GetData()) * flip, deep=True))
    out.SetPoints(pts)
    out.GetPointData().SetNormals(numpy_to_vtk(vtk_to_numpy(poly.GetPointData().GetNormals()) * flip, deep=True))
    return out
