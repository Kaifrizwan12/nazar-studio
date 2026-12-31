"""mesh_check.py: faults in a mesh that a render shows as black wedges, flicker or folds. Works on plain lists: V = [(x, y, z)], F = [(i, j, k, ...)].

  from mesh_check import report, shared_planes, crossing
  report(V, F)                       open edges, mixed winding, inside-out, zero-size faces, folds
  shared_planes((V1, F1), (V2, F2))  faces of two parts that lie on one plane and overlap: they flicker in a path tracer
  crossing(points)                   does a flat outline cross itself? (check before extruding it)
  after_cut(before, after)           a boolean cut may only take volume away
  python mesh_check.py --selftest

What it cannot do: it does not find two parts that run through each other at an angle, and a fold is only a hint: sharp designs have them on
purpose. In Blender, `blender/scene_kit.py` reads an evaluated object into V, F."""
import math, sys
from collections import Counter
import numpy as np

def normal(V, f):
    p = V[list(f)]; q = np.roll(p, -1, 0); return np.cross(p, q).sum(0) / 2          # length = area (Newell)

def volume(V, F):
    V = np.asarray(V, float); return float(sum(np.dot(V[f[0]], np.cross(V[f[i]], V[f[i + 1]])) for f in F for i in range(1, len(f) - 1)) / 6)

def report(V, F, fold_deg=100.0, tiny=1e-10):
    V = np.asarray(V, float); size = float(np.ptp(V, 0).max()) or 1.0
    d = Counter((f[i], f[(i + 1) % len(f)]) for f in F for i in range(len(f))); e = Counter(tuple(sorted(k)) for k in d.elements())
    N = [normal(V, f) for f in F]; A = [float(np.linalg.norm(n)) for n in N]; by = {}
    for k, f in enumerate(F):
        for i in range(len(f)): by.setdefault(tuple(sorted((f[i], f[(i + 1) % len(f)]))), []).append(k)
    folds = [k for k, v in by.items() if len(v) == 2 and min(A[v[0]], A[v[1]]) > tiny * size ** 2
             and np.dot(N[v[0]], N[v[1]]) / (A[v[0]] * A[v[1]]) < math.cos(math.radians(fold_deg))]
    r = dict(open_edges=sum(v == 1 for v in e.values()), many_faced_edges=sum(v > 2 for v in e.values()), mixed_winding=sum(v > 1 for v in d.values()),
             tiny_faces=[k for k, a in enumerate(A) if a <= tiny * size ** 2], folds=folds, volume=volume(V, F))
    r["inside_out"] = not r["open_edges"] and not r["mixed_winding"] and r["volume"] < 0
    r["ok"] = not (r["open_edges"] or r["many_faced_edges"] or r["mixed_winding"] or r["tiny_faces"] or r["inside_out"])
    return r

def _overlap(P, Q, eps):
    """do two flat convex polygons overlap by more than eps? (separating axis)"""
    for A in (P, Q):
        for i in range(len(A)):
            t = A[(i + 1) % len(A)] - A[i]; n = np.array([-t[1], t[0]]); l = np.linalg.norm(n)
            if l < 1e-15: continue
            a, b = P @ n / l, Q @ n / l
            if min(a.max(), b.max()) - max(a.min(), b.min()) <= eps: return False
    return True

def shared_planes(one, two, gap=None, contact=False):
    """pairs (face of one, face of two) in one plane, overlapping and looking the SAME way: both are seen, so they fight. gap = how close counts,
    default 1/10000 of the size. contact=True lists the faces that look at each other instead (a part resting on another: normal, but bad in glass)."""
    (V, F), (W, G) = ((np.asarray(v, float), f) for v, f in (one, two)); size = max(np.ptp(V, 0).max(), np.ptp(W, 0).max()); gap = size * 1e-4 if gap is None else gap
    def tris(P, H): return [(k, P[[f[0], f[i], f[i + 1]]]) for k, f in enumerate(H) for i in range(1, len(f) - 1)]
    out = set(); B = [(k, t, np.cross(t[1] - t[0], t[2] - t[0])) for k, t in tris(W, G)]
    for k, t in tris(V, F):
        n = np.cross(t[1] - t[0], t[2] - t[0]); l = np.linalg.norm(n)
        if l < 1e-15: continue
        n = n / l; ax = np.argsort(abs(n))[:2]
        for j, u, m in B:
            q = np.linalg.norm(m)
            if q < 1e-15 or np.dot(n, m / q) * (-1 if contact else 1) < 0.99999 or abs((u - t[0]) @ n).max() > gap: continue
            if _overlap(t[:, ax], u[:, ax], size * 1e-6): out.add((k, j))
    return sorted(out)

def crossing(points):
    """indices of the first two edges of a closed flat outline that cross, or None"""
    P = [tuple(map(float, p[:2])) for p in points]; n = len(P); s = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    for i in range(n):
        for j in range(i + 2, n):
            if i == 0 and j == n - 1: continue
            a, b, c, d = P[i], P[(i + 1) % n], P[j], P[(j + 1) % n]
            if s(a, b, c) * s(a, b, d) < 0 and s(c, d, a) * s(c, d, b) < 0: return i, j
    return None

def after_cut(before, after, eps=1e-6):
    a, b = volume(*before), volume(*after); return dict(before=a, after=b, ok=bool(eps * a < a - b and b > 0), why="the part grew" if b > a * (1 + eps) else "nothing was cut" if a - b <= eps * a else "nothing is left" if b <= 0 else "")

def box(a, b):
    x, y, z = zip(a, b); V = [(x[i], y[j], z[k]) for k in (0, 1) for j in (0, 1) for i in (0, 1)]
    return V, [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]

def selftest():
    V, F = box((0, 0, 0), (1, 2, 3)); r = report(V, F); assert r["ok"] and abs(r["volume"] - 6) < 1e-12 and not r["folds"], r
    assert report(V, F[1:])["open_edges"] == 4 and report(V, [f[::-1] for f in F])["inside_out"] and report(V, [F[0][::-1]] + F[1:])["mixed_winding"] == 4
    assert report(V + [(0.5, 0, 0)], F + [(0, 1, 8)])["tiny_faces"] == [6]
    assert report([(0, 0, 0), (1, 0, 0), (1, 1, 0), (.5, 1, .1)], [(0, 1, 2), (1, 0, 3)])["folds"] == [(0, 1)], "a flap folded back over its neighbour"
    a, b = box((0, 0, 0), (1, 1, 1)), box((.5, .5, .2), (2, 2, 1)); s = shared_planes(a, b); assert s == [(1, 1)], s
    assert not shared_planes(a, box((.5, .5, .2), (2, 2, 1.01))) and not shared_planes(a, box((3, 0, 0), (4, 1, 1)))
    b = box((1, .1, .1), (2, .9, .9)); assert not shared_planes(a, b) and shared_planes(a, b, contact=True) == [(5, 4)], "side by side = contact, not a fight"
    assert crossing([(0, 0), (1, 0), (1, 1), (0, 1)]) is None and crossing([(0, 0), (1, 1), (1, 0), (0, 1)]) == (0, 2)
    assert after_cut(a, box((0, 0, 0), (1, 1, .5)))["ok"] and after_cut(a, a)["why"] == "nothing was cut" and after_cut(a, box((0, 0, 0), (1, 1, 2)))["why"] == "the part grew"
    print("mesh_check selftest PASS")

if __name__ == "__main__": selftest() if "--selftest" in sys.argv else print(__doc__)
