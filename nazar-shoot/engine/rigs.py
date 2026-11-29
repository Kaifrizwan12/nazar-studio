#!/usr/bin/env python3
"""rigs.py - light rigs and focus for small-product renders, as data first, Blender second (plain Python).

  lowkey(subject, albedo)   the "chic, premium" low-key still life: one small warm key raking low from the left, a cool
                            rim, and fills (top soft, foot/cut-end fill, optional specular strip) that reach ONLY the
                            hero objects (light linking), so the floor and the pack stay near-black. Fill power scales
                            with the hero's albedo: white paper needs ~1/4 the fill of dark leaf or the hero burns.
  focus_distance(cam, target, point)   focus on a world point (distance along the view axis), never a guessed number.
  plane_check(cam, target, points, focal, n)   are all hero details (a number, a cut end) inside the depth of field?
                            A detail 40 mm off the focal plane dissolves and reads as "missing", not "soft".
  apply_blender(rig, hero_objects)     builds the rig in a running Blender (import inside Blender only).

  python rigs.py lowkey --at 0,-0.125,0.008 --albedo 0.8
  python rigs.py focus --cam 0,-0.46,0.17 --target 0,0,0.02 --point 0.005,-0.13,0.01 [--check 0,-0.10,0.01 ...] --focal 85 --n 16
  python rigs.py --selftest

Units: metres, watts (Cycles area lights), colours as linear RGB multipliers. Measured target for this rig on its
reference (a dark cigar pair): mean luminance ~24/255, ~72% of pixels below 30/255; check with nazar-study/engine/match.py
lowkey. Not a substitute for looking at a 100% crop.
"""
import argparse
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from shotplan import dof  # noqa: E402


def _add(a, b):
    return tuple(x + y for x, y in zip(a, b))


def lowkey(subject, albedo=0.2, gain=1.0, key_rgb=(1.0, 0.88, 0.74), foot=None, strip=0.0, top=None, foot_fill=None):
    """Rig as a list of light dicts. subject = hero centre (m); foot = the cut end / detail to kiss (defaults to subject)."""
    fill_k = min(1.0, 0.2 / max(albedo, 0.02))            # dark hero (albedo <= 0.2): full fill; white paper (0.8): 1/4
    foot = foot or subject
    L = [dict(name="key", loc=_add(subject, (-0.45, -0.11, 0.12)), size=0.15, power=9 * gain, rgb=key_rgb, hero_only=False),
         dict(name="rim", loc=_add(subject, (0.30, 0.19, 0.11)), size=0.10, size_y=0.04, power=2 * gain, rgb=(0.88, 0.92, 1.0), hero_only=False),
         dict(name="top soft", loc=_add(subject, (0.0, -0.01, 0.29)), size=0.30, power=(top if top is not None else 3 * fill_k) * gain,
              rgb=(1.0, 0.90, 0.80), hero_only=True),
         dict(name="foot fill", loc=_add(foot, (0.12, -0.25, 0.05)), size=0.10, power=(foot_fill if foot_fill is not None else 1.5) * gain,
              rgb=(1.0, 0.90, 0.80), hero_only=True, target=foot)]
    if strip > 0:                                          # one crisp specular streak along a cylinder; never on the pack
        L.append(dict(name="strip", loc=_add(subject, (-0.04, -0.10, 0.20)), size=0.40, size_y=0.008, power=strip * gain,
                      rgb=(1.0, 0.96, 0.90), hero_only=True))
    for l in L:
        l.setdefault("target", subject)
    return L


def _sub(a, b):
    return tuple(x - y for x, y in zip(a, b))


def _dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def _unit(v):
    n = math.sqrt(_dot(v, v)); return tuple(x / n for x in v)


def focus_distance(cam, target, point):
    """Blender's focus distance for a world point: its depth along the camera's view axis."""
    return _dot(_sub(point, cam), _unit(_sub(target, cam)))


def plane_check(cam, target, points, focal=85, n=16, coc=0.03, focus=None):
    """Focus between the nearest and farthest hero point (or at `focus`), then report each point's depth vs the DOF."""
    ds = [focus_distance(cam, target, p) for p in points]
    s = focus if focus is not None else 2 * min(ds) * max(ds) / (min(ds) + max(ds))     # harmonic mean: splits the zone
    _, near, far = dof(focal, n, coc, s)
    rows = [dict(point=p, depth_mm=round(d * 1000, 1), sharp=near <= d <= far) for p, d in zip(points, ds)]
    return dict(focus_m=round(s, 4), near_m=round(near, 4), far_m=round(far, 4) if far != float("inf") else "inf",
                zone_mm=round((far - near) * 1000, 1) if far != float("inf") else "inf", points=rows, ok=all(r["sharp"] for r in rows))


def apply_blender(rig, hero_objects, clear=True):
    """Inside Blender: build the rig, link hero_only lights to a collection of hero_objects. Returns the light objects."""
    import bpy  # noqa: only available in Blender
    from mathutils import Vector
    sc = bpy.context.scene
    if clear:
        for o in [o for o in sc.objects if o.type == "LIGHT"]:
            bpy.data.objects.remove(o)
    hc = bpy.data.collections.new("hero (light-linked)")
    for o in hero_objects:
        hc.objects.link(o)
    out = []
    for l in rig:
        d = bpy.data.lights.new(l["name"], "AREA"); d.energy = l["power"]; d.color = l["rgb"]
        d.shape = "RECTANGLE"; d.size = l["size"]; d.size_y = l.get("size_y", l["size"])
        o = bpy.data.objects.new(l["name"], d); sc.collection.objects.link(o); o.location = l["loc"]
        o.rotation_euler = (Vector(l["target"]) - Vector(l["loc"])).to_track_quat("-Z", "Y").to_euler()
        if l["hero_only"]:
            o.light_linking.receiver_collection = hc
        out.append(o)
    return out


def selftest():
    errs = []
    def check(name, cond, info=""):
        print(("ok   " if cond else "FAIL ") + name + (f"  ({info})" if info else "")); errs.extend([] if cond else [name])
    dark, white = lowkey((0, 0, 0), albedo=0.08), lowkey((0, 0, 0), albedo=0.8)
    pw = lambda r, n: next(l["power"] for l in r if l["name"] == n)
    check("white hero gets 1/4 the top fill of a dark one", abs(pw(white, "top soft") / pw(dark, "top soft") - 0.25) < 1e-9)
    check("fills are hero-only, key and rim light everything", all(l["hero_only"] for l in dark if l["name"] in ("top soft", "foot fill"))
          and not any(l["hero_only"] for l in dark if l["name"] in ("key", "rim")))
    check("key sits low-left, raking (elevation < 20 deg)", math.degrees(math.atan2(0.12, math.hypot(0.45, 0.11))) < 20)
    check("strip only when asked", len(lowkey((0, 0, 0), strip=1.5)) == 5 and len(dark) == 4)
    cam, tgt = (0, -0.4, 0), (0, 0, 0)
    check("focus on a point 0.1 m beyond the target = 0.5 m", abs(focus_distance(cam, tgt, (0.05, 0.1, 0.02)) - 0.5) < 1e-9)
    r = plane_check((0, -0.2, 0), (0, 0, 0), [(0, 0, 0), (0, 0.002, 0)], focal=85, n=16)
    check("two details 2 mm apart at 0.2 m, f/16 (zone ~3 mm): both sharp", r["ok"], r["zone_mm"])
    r = plane_check((0, -0.2, 0), (0, 0, 0), [(0, -0.02, 0), (0, 0.02, 0)], focal=85, n=16)
    check("details 40 mm apart at 0.2 m, f/16: not both sharp -> put them in one plane", not r["ok"], r["zone_mm"])
    print("SELFTEST", "PASS" if not errs else f"FAIL {errs}"); return errs


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0]); ap.add_argument("--selftest", action="store_true")
    sp = ap.add_subparsers(dest="cmd"); v3 = lambda s: tuple(float(x) for x in s.split(","))
    a1 = sp.add_parser("lowkey"); a1.add_argument("--at", type=v3, required=True); a1.add_argument("--albedo", type=float, default=0.2)
    a1.add_argument("--strip", type=float, default=0.0); a1.add_argument("--gain", type=float, default=1.0)
    a2 = sp.add_parser("focus"); a2.add_argument("--cam", type=v3, required=True); a2.add_argument("--target", type=v3, required=True)
    a2.add_argument("--point", type=v3, required=True); a2.add_argument("--check", type=v3, nargs="*", default=[])
    a2.add_argument("--focal", type=float, default=85); a2.add_argument("--n", type=float, default=16)
    a = ap.parse_args(argv)
    if a.selftest:
        sys.exit(1 if selftest() else 0)
    if a.cmd == "lowkey":
        print(json.dumps(lowkey(a.at, a.albedo, a.gain, strip=a.strip), indent=1)); return
    if a.cmd == "focus":
        f = focus_distance(a.cam, a.target, a.point); print("focus_distance", round(f, 4))
        if a.check:
            print(json.dumps(plane_check(a.cam, a.target, [a.point, *a.check], a.focal, a.n, focus=f), indent=1))
        return
    ap.print_help()


if __name__ == "__main__":
    main()
