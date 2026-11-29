#!/usr/bin/env python3
"""render_math.py - the geometry a product render must get right before Blender runs (plain Python + numpy).

  rest_pose()      one cylinder (a cigarette, pen, cigar, tube) resting across another that lies on the floor, with its
                   foot on the floor. Solves the tilt by bisection so the gap between the two axes is exactly r1 + r2
                   (touching, not floating, not intersecting) and checks it won't tip: the centre of mass must lie between
                   the foot and the contact. Returns the pose to apply in the scene script.
  rerender_list()  after an artwork change, which shots actually show the changed face (face normal vs camera), so only
                   those re-render. Shots on no page are flagged optional.

  python render_math.py rest --r1 3.9 --r2 3.9 --len 84 --dist 30 --yaw 35      # mm and degrees
  python render_math.py rerender shots.json --changed back,left
  python render_math.py --selftest

shots.json: {"name": {"cam": [x,y,z], "target": [x,y,z], "yaw": deg, "on_page": true}, ...}; the object is a box whose
faces are front(-y) back(+y) left(-x) right(+x) top(+z) bottom(-z) in its own space, turned by yaw about z.
Not modelled: friction (a steep lean can slide), deformation, rolling of the lower cylinder (wedge it or say so).
"""
import argparse
import json
import math
import sys

import numpy as np


def _axis_gap(theta, r1, r2, dist, yaw):
    """Distance between the axes. Lower cylinder A: axis along x at height r1. Upper B: foot rim on the floor at
    horizontal distance `dist` from A's axis, heading `yaw` from A's normal (0 = square across A), tilted theta."""
    a0, a = np.array([0.0, 0.0, r1]), np.array([1.0, 0.0, 0.0])
    ph = math.radians(yaw)
    d = np.array([math.sin(ph) * math.cos(theta), math.cos(ph) * math.cos(theta), math.sin(theta)])
    foot = np.array([-dist * math.sin(ph), -dist * math.cos(ph), r2 * math.cos(theta)])   # rim touches floor: axis end at r2*cos
    n = np.cross(d, a)
    return abs(np.dot(foot - a0, n)) / np.linalg.norm(n), foot, d


def rest_pose(r1, r2, length, dist, yaw=0.0, tol=1e-9):
    """Solve the tilt so B just touches A. Returns dict(tilt_deg, foot, dir, contact_t, stable, gap_err).
    contact_t = distance along B's axis from its foot to the touching point; stable when length/2 <= contact_t <= length."""
    if abs(yaw) >= 89.0:
        raise ValueError("yaw near 90: B runs along A, there is no crossing contact")
    lo, hi = 1e-6, math.radians(89.0)
    f = lambda t: _axis_gap(t, r1, r2, dist, yaw)[0] - (r1 + r2)
    if f(lo) > 0:
        raise ValueError("foot too far: B lies flat on the floor before it reaches A (move the foot closer)")
    if f(hi) < 0:
        raise ValueError("foot too close: B can't clear A (move the foot out)")
    for _ in range(200):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if f(mid) < 0 else (lo, mid)
        if hi - lo < tol:
            break
    t = (lo + hi) / 2; gap, foot, d = _axis_gap(t, r1, r2, dist, yaw)
    # closest point on B's axis to A's axis
    a0, a = np.array([0.0, 0.0, r1]), np.array([1.0, 0.0, 0.0]); w = foot - a0
    b_ = np.dot(d, a); dd, e = np.dot(d, w), np.dot(a, w)
    tc = (b_ * e - dd) / (1 - b_ * b_)
    return dict(tilt_deg=round(math.degrees(t), 4), foot=[round(float(v), 4) for v in foot], dir=[round(float(v), 6) for v in d],
                contact_t=round(float(tc), 4), stable=bool(length / 2 <= tc <= length), gap_err=float(gap - (r1 + r2)),
                note=("ok" if length / 2 <= tc <= length else
                      "tips over the lower object: contact is before the centre of mass, move the foot further out" if tc < length / 2 else "contact past the end"))


FACES = {"front": (0, -1, 0), "back": (0, 1, 0), "left": (-1, 0, 0), "right": (1, 0, 0), "top": (0, 0, 1), "bottom": (0, 0, -1)}


def visible_faces(cam, target, yaw=0.0, min_cos=0.08):
    """Faces of the object whose normal points towards the camera (cosine above min_cos), with that cosine."""
    v = np.asarray(cam, float) - np.asarray(target, float); v /= np.linalg.norm(v)
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); out = {}
    for k, (x, y, z) in FACES.items():
        n = np.array([c * x - s * y, s * x + c * y, z]); cs = float(np.dot(n, v))
        if cs > min_cos:
            out[k] = round(cs, 3)
    return out


def rerender_list(shots, changed, min_cos=0.08):
    """[(name, faces seen of the changed set, optional)] for every shot that shows a changed face."""
    out = []
    for name, sh in shots.items():
        vis = visible_faces(sh["cam"], sh.get("target", [0, 0, 0]), sh.get("yaw", 0.0), min_cos)
        hit = {f: vis[f] for f in changed if f in vis}
        if hit:
            out.append((name, hit, not sh.get("on_page", True)))
    return out


def selftest():
    errs = []
    def check(name, cond, info=""):
        print(("ok   " if cond else "FAIL ") + name + (f"  ({info})" if info else "")); errs.extend([] if cond else [name])
    p = rest_pose(3.9, 3.9, 84, 30, 0)
    check("square crossing touches: gap error < 1e-6 mm", abs(p["gap_err"]) < 1e-6, p["gap_err"])
    # independent closed form for yaw 0: d*sin(t) - (r1 - r2*cos t)*cos t = r1 + r2  -> scan
    ts = np.linspace(1e-4, math.radians(89), 200000); g = 30 * np.sin(ts) - (3.9 - 3.9 * np.cos(ts)) * np.cos(ts) - 7.8
    check("tilt matches a brute-force scan", abs(math.degrees(ts[np.argmin(abs(g))]) - p["tilt_deg"]) < 0.01, p["tilt_deg"])
    check("84 mm stick, foot 30 mm out: contact at 29 mm < centre 42 mm -> tips over the lower stick", not p["stable"], p["contact_t"])
    s50 = rest_pose(3.9, 3.9, 84, 50, 0); check("foot 50 mm out: contact past the centre -> rests", s50["stable"], s50["contact_t"])
    q = rest_pose(3.9, 3.9, 84, 50, 35); check("yawed 35 deg still touches", abs(q["gap_err"]) < 1e-6, q["gap_err"])
    try:
        rest_pose(3.9, 3.9, 84, 3, 0); check("foot inside the lower stick is refused", False)
    except ValueError:
        check("foot inside the lower stick is refused", True)
    shots = {"hero": {"cam": [0, -1, 0.3]}, "back3q": {"cam": [0.7, 1, 0.4], "on_page": False}, "top": {"cam": [0, 0, 1]},
             "turned": {"cam": [0, -1, 0.3], "yaw": 180}}
    r = {n: (h, o) for n, h, o in rerender_list(shots, ["back"])}
    check("back change: front hero skipped, back 3/4 and the 180-turned shot listed", set(r) == {"back3q", "turned"}, r)
    check("a shot on no page is flagged optional", r["back3q"][1] is True)
    print("SELFTEST", "PASS" if not errs else f"FAIL {errs}"); return errs


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0]); ap.add_argument("--selftest", action="store_true")
    sp = ap.add_subparsers(dest="cmd")
    a1 = sp.add_parser("rest")
    for k in ("r1", "r2", "len", "dist"):
        a1.add_argument("--" + k, type=float, required=True)
    a1.add_argument("--yaw", type=float, default=0.0)
    a2 = sp.add_parser("rerender"); a2.add_argument("shots"); a2.add_argument("--changed", required=True)
    a = ap.parse_args(argv)
    if a.selftest:
        sys.exit(1 if selftest() else 0)
    if a.cmd == "rest":
        print(json.dumps(rest_pose(a.r1, a.r2, a.len, a.dist, a.yaw), indent=1)); return
    if a.cmd == "rerender":
        for n, hit, opt in rerender_list(json.load(open(a.shots)), a.changed.split(",")):
            print(f"{n:24s} {hit}{'  (optional: on no page)' if opt else ''}")
        return
    ap.print_help()


if __name__ == "__main__":
    main()
