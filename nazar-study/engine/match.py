#!/usr/bin/env python3
"""match.py - does our render match an approved one? Measure it, don't eyeball it (numpy + Pillow only).

Two jobs that kept failing by eye:
  1. A shade the client approved in one render (a cream tip, a label white) drifts in the next because the light changed.
     Measure a region in both: mean RGB, luminance and the B/R ratio (warmth). Fix by light colour and exposure, never by
     editing the approved material, and re-measure after every light change.
  2. "Make it chic / low-key like that reference" is a number: mean luminance and the share of near-black pixels.

  python match.py stats img.png [--box x0,y0,x1,y1]                    # region stats (box in 0..1 fractions or pixels)
  python match.py compare ours.png ref.png --box ... [--ref-box ...] [--tol-br 0.03 --tol-l 0.08]
  python match.py lowkey ours.png ref.png [--dark 30] [--tol 6]         # whole-frame low-key: mean + % near-black
  python match.py --selftest

compare prints PASS/FAIL per check, the exposure change in stops (log2 of the luminance ratio) and which way to move
the key colour (B/R low = too warm: cool the key; high = too cold: warm it). Exit code 1 on FAIL.
It cannot see texture, sharpness or shape; pair it with look.py and a 100% crop by eye.
"""
import argparse
import math
import sys

import numpy as np
from PIL import Image

LUMA = np.array([0.2126, 0.7152, 0.0722])


def _load(p):
    return np.asarray(Image.open(p).convert("RGB")).astype(np.float64) if isinstance(p, str) else np.asarray(p, np.float64)


def _box(a, box):
    if box is None:
        return a
    h, w = a.shape[:2]; x0, y0, x1, y1 = box
    if max(box) <= 1.0:
        x0, x1, y0, y1 = x0 * w, x1 * w, y0 * h, y1 * h
    return a[int(y0):int(y1), int(x0):int(x1)]


def stats(img, box=None, lit=True, dark=30):
    """Mean RGB, luminance, B/R and % near-black of a region. lit=True keeps only the region's lit half (above its
    median luminance), so shadowed facets don't pull a material's colour down."""
    a = _box(_load(img), box).reshape(-1, 3); L = a @ LUMA
    near = float((L < dark).mean() * 100)
    if lit and len(a) > 8:
        a = a[L >= np.median(L)]; L = a @ LUMA
    m = a.mean(0)
    return dict(rgb=[round(float(v), 1) for v in m], lum=round(float(L.mean()), 2), br=round(float(m[2] / max(m[0], 1e-6)), 3),
                near_black_pct=round(near, 1))


def compare(ours, ref, box=None, ref_box=None, tol_br=0.03, tol_l=0.08):
    """Region of ours vs the same (or ref_box) region of the reference. Returns (ok, report dict)."""
    o, r = stats(ours, box), stats(ref, ref_box if ref_box is not None else box)
    stops = math.log2(max(r["lum"], 1e-6) / max(o["lum"], 1e-6))
    dbr = o["br"] - r["br"]
    checks = {"warmth (B/R)": abs(dbr) <= tol_br, "brightness": abs(o["lum"] / max(r["lum"], 1e-6) - 1) <= tol_l}
    fix = []
    if not checks["brightness"]:
        fix.append(f"exposure {stops:+.2f} stops")
    if not checks["warmth (B/R)"]:
        fix.append("cool the key (more blue)" if dbr < 0 else "warm the key (less blue)")
    return all(checks.values()), dict(ours=o, ref=r, checks=checks, stops=round(stops, 2), fix=fix or ["none"])


def lowkey(ours, ref, dark=30, tol=6.0):
    """Whole-frame low-key match: mean luminance within tol levels and near-black share within 2*tol points."""
    o, r = stats(ours, lit=False, dark=dark), stats(ref, lit=False, dark=dark)
    checks = {"mean": abs(o["lum"] - r["lum"]) <= tol, "near-black %": abs(o["near_black_pct"] - r["near_black_pct"]) <= 2 * tol}
    fix = []
    if not checks["mean"]:
        fix.append(f"exposure {math.log2(max(r['lum'], 1e-6) / max(o['lum'], 1e-6)):+.2f} stops, or less fill")
    if not checks["near-black %"]:
        fix.append("too few blacks: link fills to the hero only, flag the floor, cut ambient" if o["near_black_pct"] < r["near_black_pct"]
                   else "too many blacks: add a small fill on the hero")
    return all(checks.values()), dict(ours=o, ref=r, checks=checks, fix=fix or ["none"])


def _print(ok, rep):
    for k, v in rep["checks"].items():
        print(f"  {'PASS' if v else 'FAIL'}  {k}")
    print("  ours", rep["ours"]); print("  ref ", rep["ref"]); print("  fix:", "; ".join(rep["fix"])); print("PASS" if ok else "FAIL")


def selftest():
    errs = []
    def check(name, cond):
        print(("ok   " if cond else "FAIL ") + name); errs.extend([] if cond else [name])
    cream = np.zeros((100, 100, 3)) + [220, 207, 178]
    s = stats(cream); check("B/R of a flat cream = 178/220", abs(s["br"] - 0.809) < 0.002)
    warm = cream * [1.0, 0.97, 0.88]; ok, r = compare(warm, cream); check("warmer render fails warmth, fix says cool the key", not ok and "cool" in r["fix"][-1])
    dim = cream * 0.5; ok, r = compare(dim, cream); check("half as bright = +1.00 stop", not ok and abs(r["stops"] - 1.0) < 0.01)
    ok, r = compare(cream * 1.02, cream); check("2% brighter, same hue passes", ok)
    shaded = cream.copy(); shaded[:, :50] *= 0.3; check("lit-half stats ignore the shadow side", abs(stats(shaded)["lum"] - stats(cream)["lum"]) < 0.5)
    dark = np.zeros((100, 100, 3)) + 12; dark[40:60, 30:70] = 200          # 8% lit product on near-black
    s = stats(dark, lit=False); check("near-black share 92%", abs(s["near_black_pct"] - 92.0) < 0.01)
    grey = np.zeros((100, 100, 3)) + 60; grey[40:60, 30:70] = 200; ok, r = lowkey(grey, dark)
    check("grey floor fails low-key, fix names the fills", not ok and "fills" in " ".join(r["fix"]))
    check("same frame passes low-key", lowkey(dark, dark)[0])
    check("box in fractions == box in pixels", stats(dark, (0.3, 0.4, 0.7, 0.6)) == stats(dark, (30, 40, 70, 60)))
    print("SELFTEST", "PASS" if not errs else f"FAIL {errs}"); return errs


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0]); ap.add_argument("--selftest", action="store_true")
    sp = ap.add_subparsers(dest="cmd")
    bx = lambda s: tuple(float(v) for v in s.split(","))
    a1 = sp.add_parser("stats"); a1.add_argument("img"); a1.add_argument("--box", type=bx)
    a2 = sp.add_parser("compare"); a2.add_argument("ours"); a2.add_argument("ref"); a2.add_argument("--box", type=bx); a2.add_argument("--ref-box", type=bx)
    a2.add_argument("--tol-br", type=float, default=0.03); a2.add_argument("--tol-l", type=float, default=0.08)
    a3 = sp.add_parser("lowkey"); a3.add_argument("ours"); a3.add_argument("ref"); a3.add_argument("--dark", type=int, default=30); a3.add_argument("--tol", type=float, default=6.0)
    a = ap.parse_args(argv)
    if a.selftest:
        sys.exit(1 if selftest() else 0)
    if a.cmd == "stats":
        print(stats(a.img, a.box)); return
    if a.cmd == "compare":
        ok, r = compare(a.ours, a.ref, a.box, a.ref_box, a.tol_br, a.tol_l); _print(ok, r); sys.exit(0 if ok else 1)
    if a.cmd == "lowkey":
        ok, r = lowkey(a.ours, a.ref, a.dark, a.tol); _print(ok, r); sys.exit(0 if ok else 1)
    ap.print_help()


if __name__ == "__main__":
    main()
