"""grounding.py: nothing floats. Finds loose parts that touch nothing that is held, and says how far the whole thing stands off the ground. Used INSIDE Blender.

    import grounding as g
    r = g.check(s, [case, strap, crown], ground=0.0)                # r["ok"], r["floating"], r["ground_gap_mm"]
    r = g.check(s, parts, ground=None)                              # held in a hand, hanging, or the floor is one of the parts: only the parts are compared

  A part = one connected piece of mesh, so a loose bit inside one object is found too. Parts that touch form a group; a group is held when it reaches the
  ground, or, if none does or ground is None, when it holds the biggest part. All others float, also two that only touch each other.
  floating = [{object, centre, gap_mm, inside}]: gap_mm to the nearest other thing, inside = the closed part around it (a stone in glass still floats:
  allow_inside=True lets such parts pass). ground_gap_mm: above 0 = hovers, below 0 = sunk in. tol_mm is what counts as touching; a coarse mesh in a round seat
  leaves gaps of its own, so raise it there. Millimetres come from scene_kit.clean(unit_mm), else from the scene's unit scale.
  blender -b --factory-startup --python-exit-code 1 -P grounding.py -- --selftest          (needs Blender, so it is not in CI)

What it cannot do: it does not say if a part would tip over, slide, or runs through another (that counts as touching: see mesh_check.py for shared planes), and
it does not see contact shadows or geometry node instances. gap_mm is measured from vertices, so between two long edges it can read too large."""

# Parts of this file are ported and changed from EL4CTEO/blender-skills, commit 04fbfe6, skills/blender-asset-qa/scripts/qa_check.py. Their licence:
#
# MIT License. Copyright (c) 2026 EL4CTEO
# Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the "Software"), to deal
# in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions:
# The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software.
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
# FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
# LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
# SOFTWARE.

import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.dirname(HERE)]
import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import scene_kit as k

def _root(up, i):
    while up[i] != i: up[i] = up[up[i]]; i = up[i]
    return i

def pieces(o):
    """the connected pieces of one evaluated object, in world space"""
    V, F = k.as_lists(o); up = list(range(len(V))); by = {}
    for f in F:
        for v in f[1:]: up[_root(up, v)] = _root(up, f[0])
    for f in F: by.setdefault(_root(up, f[0]), []).append(f)
    for G in by.values():
        n = {v: i for i, v in enumerate(dict.fromkeys(v for f in G for v in f))}; P = np.array([V[v] for v in n]); G = [tuple(n[v] for v in f) for f in G]
        yield dict(object=o.name, P=P, F=G, tree=BVHTree.FromPolygons(P.tolist(), G), lo=P.min(0), hi=P.max(0))

def _touch(a, b, tol):
    for p, q in ((a, b), (b, a)):
        if any(q["tree"].find_nearest(v, tol)[0] is not None for v in p["P"][((p["P"] >= q["lo"] - tol) & (p["P"] <= q["hi"] + tol)).all(1)].tolist()): return True
    # crossed edges, or a face over a smaller part, have no vertex near: move one by the tolerance each way and see if the surfaces cut
    return any(BVHTree.FromPolygons((a["P"] + d).tolist(), a["F"]).overlap(b["tree"]) for d in np.concatenate([np.zeros((1, 3)), np.eye(3), -np.eye(3)]) * tol)

def _inside(a, b):
    """is part a in the solid of closed part b? an odd number of walls on the way out"""
    if (a["lo"] < b["lo"]).any() or (a["hi"] > b["hi"]).any(): return False
    p, d, step, n = Vector(a["P"][0]), Vector((.137, .271, .953)).normalized(), float(np.ptp(b["P"], 0).max()) * 1e-5, 0
    while n < 64 and (hit := b["tree"].ray_cast(p, d)[0]) is not None: n += 1; p = hit + d * step
    return n % 2 == 1

def _gap(a, b): return min(q["tree"].find_nearest(v)[3] for p, q in ((a, b), (b, a)) for v in p["P"][::max(1, len(p["P"]) // 2000)].tolist())

def check(s, objects, ground=0.0, tol_mm=0.1, allow_inside=False):
    mm = s.get(k.UNIT, s.unit_settings.scale_length * 1000); tol = tol_mm / mm; A = [p for o in objects for p in pieces(o)]
    if not A: raise ValueError("no faces in these objects")
    up = list(range(len(A))); lo, hi = np.array([p["lo"] for p in A]), np.array([p["hi"] for p in A])
    for i in range(len(A)):
        for j in np.nonzero(((lo <= hi[i] + tol) & (hi >= lo[i] - tol)).all(1))[0]:
            if j > i and _root(up, i) != _root(up, j) and _touch(A[i], A[j], tol): up[_root(up, j)] = _root(up, i)
    held = {_root(up, i) for i in range(len(A)) if ground is not None and lo[i][2] <= ground + tol} or {_root(up, int(np.linalg.norm(hi - lo, axis=1).argmax()))}; out = []
    for i, p in enumerate(A):
        if _root(up, i) in held: continue
        rest = [q for j, q in enumerate(A) if _root(up, j) != _root(up, i)]; gap = min([_gap(p, q) for q in rest] + ([lo[i][2] - ground] if ground is not None else []))
        out.append(dict(object=p["object"], centre=[round(float(c), 6) for c in (p["lo"] + p["hi"]) / 2], gap_mm=round(float(gap) * mm, 4), inside=next((q["object"] for q in rest if _inside(p, q)), None)))
    off = None if ground is None else round(float(lo[:, 2].min() - ground) * mm, 4)
    return dict(ok=not [f for f in out if not (allow_inside and f["inside"])] and (off is None or abs(off) <= tol_mm), pieces=len(A), floating=out, ground_gap_mm=off)

def selftest():
    from mesh_check import box
    def run(*boxes, unit=1.0, **a):
        """boxes in mm: (name, low corner, high corner)"""
        s = k.clean(unit); return check(s, [k.mesh(s, n, *box(np.divide(p, unit).tolist(), np.divide(q, unit).tolist())) for n, p, q in boxes], **a)
    names = lambda r: [f["object"] for f in r["floating"]]; low = ("low", (0, 0, 0), (20, 20, 20))
    for u in (1.0, 1000.0):                       # the same answers in a millimetre and in a metre scene
        r = run(low, ("top", (0, 0, 21), (20, 20, 41)), unit=u); assert not r["ok"] and names(r) == ["top"] and abs(r["floating"][0]["gap_mm"] - 1) < .01 and r["ground_gap_mm"] == 0, (u, r)
        r = run(low, ("top", (0, 0, 20), (20, 20, 40)), unit=u); assert r["ok"] and r["pieces"] == 2, (u, r)
    # the whole thing 1 mm up or 1 mm down; two things side by side on the ground; the same two without a ground
    up, down = run(("a", (0, 0, 1), (9, 9, 9))), run(("a", (0, 0, -1), (9, 9, 9))); assert not up["ok"] and up["ground_gap_mm"] == 1 and not up["floating"] and not down["ok"] and down["ground_gap_mm"] == -1, (up, down)
    two = low, ("beside", (30, 0, 0), (40, 9, 9)); assert run(*two)["ok"] and names(run(*two, ground=None)) == ["beside"]
    # two parts that touch only each other both float; a part one of them carries down to the ground does not
    pair = ("b", (0, 0, 25), (9, 9, 30)), ("c", (0, 0, 30), (9, 9, 35)); assert names(run(low, *pair)) == ["b", "c"] and run(low, ("post", (3, 3, 20), (5, 5, 25)), *pair)["ok"]
    # contact with no vertex near it: crossed bars, and a plate on a thin post, resting and lifted 1 mm
    bar = ("bar", (-50, -2, 0), (50, 2, 4)); post = ("post", (-1, -1, 0), (1, 1, 30))
    for lift in (0, .04, 1):
        for r, n in ((run(bar, ("over", (-2, -50, 4 + lift), (2, 50, 8 + lift))), "over"), (run(post, ("plate", (-40, -40, 30 + lift), (40, 40, 33 + lift))), "plate")): assert names(r) == ([n] if lift == 1 else []), (lift, r)
    # a loose bit inside one object, and a part in a closed solid
    s = k.clean(1); (V, F), (W, G) = box((0, 0, 0), (20, 20, 20)), box((0, 0, 23), (3, 3, 26)); r = check(s, [k.mesh(s, "one", V + W, F + [tuple(i + 8 for i in f) for f in G])]); assert names(r) == ["one"] and abs(r["floating"][0]["gap_mm"] - 3) < .01, r
    stone = low, ("stone", (8, 8, 8), (12, 12, 12)); r = run(*stone); assert not r["ok"] and r["floating"][0]["inside"] == "low" and run(*stone, allow_inside=True)["ok"] and run(low, ("top", (0, 0, 21), (9, 9, 30)))["floating"][0]["inside"] is None, r
    print("grounding SELFTEST PASS")

if __name__ == "__main__": selftest() if "--selftest" in sys.argv else print(__doc__)
