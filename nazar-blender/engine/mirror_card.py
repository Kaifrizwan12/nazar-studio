"""mirror_card.py: where a card or lamp must stand so that a polished face shows it. Polished surfaces show what they mirror.

  python mirror_card.py card --face "x,y,z x,y,z x,y,z" --camera x,y,z --distance 300 [--margin 0.15]
      the exact card for ONE flat polished face: its centre, size and corners, `distance` along the mirrored view
  from mirror_card import card_for_face, mirror, family
  family(directions, weights)      for curved or many-faced parts: mirrored view directions -> the few cards that cover them
  python mirror_card.py --selftest

How: the camera is mirrored in the plane of the face; every line from that mirror camera through a corner of the face goes on to the place the
face reflects. A card smaller than that leaves part of the face dark; a much larger one gives one flat tone.
What it cannot do: it does not see what stands in the way, and a matt surface is not a mirror (light it by the lamp's angle)."""
import math, sys
import numpy as np

def mirror(point, on, n):
    n = np.asarray(n, float) / np.linalg.norm(n); p = np.asarray(point, float); return p - 2 * np.dot(p - np.asarray(on, float), n) * n

def card_for_face(corners, camera, distance, margin=0.15):
    P = np.asarray(corners, float); c = np.asarray(camera, float); mid = P.mean(0); n = np.cross(P, np.roll(P, -1, 0)).sum(0)
    if np.linalg.norm(n) < 1e-12: raise ValueError("the corners do not span a face")
    n = n / np.linalg.norm(n); n = n if np.dot(c - mid, n) > 0 else -n
    if abs((P - mid) @ n).max() > 1e-3 * np.ptp(P, 0).max(): raise ValueError("the face is not flat: use family()")
    if np.dot(c - mid, n) < 1e-9 * np.linalg.norm(c - mid): raise ValueError("the camera sees the face edge-on")
    v = mirror(c, mid, n); d = mid - v; d = d / np.linalg.norm(d); centre = mid + d * distance; Q = []
    for p in P:
        r = p - v; Q.append(v + r * np.dot(centre - v, d) / np.dot(r, d))
    Q = centre + (np.array(Q) - centre) * (1 + margin)
    up = np.array([0, 0, 1.0]) if abs(d[2]) < .95 else np.array([0, 1.0, 0]); x = np.cross(up, d); x /= np.linalg.norm(x); y = np.cross(d, x)
    return dict(centre=centre, facing=-d, corners=Q, width=float(np.ptp(Q @ x)), height=float(np.ptp(Q @ y)))

def family(D, W, sectors=8, share=0.06, pad=6.0):
    """D = unit directions a part mirrors, in camera space (x right, y up, z to the camera); W = their weights (visible area).
    One entry per busy sector round the lens: mean direction, polar range from the lens axis, turn range, share of the part."""
    D, W = np.asarray(D, float), np.asarray(W, float); th = np.degrees(np.arccos(np.clip(D[:, 2], -1, 1))); ph = np.degrees(np.arctan2(D[:, 1], D[:, 0])) % 360; w = 360 / sectors
    def q(x, k, f): o = np.argsort(x); c = np.cumsum(k[o]) / k.sum(); return float(x[o][min(np.searchsorted(c, f), len(x) - 1)])
    h = np.bincount(np.floor(ph).astype(int) % 360, W, 360)
    off = min(range(int(w)), key=lambda o: sum(h[(o + int(k * w) + j) % 360] for k in range(sectors) for j in range(-2, 3)))        # cut where nothing is mirrored
    out = []
    for i in range(sectors):
        a = off + i * w; m = ((ph - a) % 360) < w
        if not m.any() or W[m].sum() < share * W.sum(): continue
        v = (D[m] * W[m, None]).sum(0); t = (ph[m] - a) % 360
        out.append(dict(direction=v / np.linalg.norm(v), polar=(max(0, q(th[m], W[m], .1) - pad), q(th[m], W[m], .9) + pad), turn=(a + q(t, W[m], .1) - pad / 2, a + q(t, W[m], .9) + pad / 2), share=float(W[m].sum() / W.sum())))
    return sorted(out, key=lambda e: -e["share"])

def selftest():
    f = [(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)]; k = card_for_face(f, (0, 0, 10), 10, 0)          # straight above: mirror camera at -10, card at +10
    assert np.allclose(k["centre"], (0, 0, 10)) and abs(k["width"] - 4) < 1e-9 and abs(k["height"] - 4) < 1e-9, k
    k = card_for_face(f, (10, 0, 10), 14.142135623730951, 0); assert np.allclose(k["centre"], (-10, 0, 10)), k["centre"]                       # 45 degrees in, 45 degrees out
    for c in card_for_face(f, (3, -7, 9), 20, 0)["corners"]:                                               # each card corner obeys the law of reflection
        v = mirror((3, -7, 9), (0, 0, 0), (0, 0, 1)); t = -v[2] / (c[2] - v[2]); hit = v + (c - v) * t; a = np.array((3, -7, 9)) - hit; b = c - hit
        assert abs(a[2] / np.linalg.norm(a) - b[2] / np.linalg.norm(b)) < 1e-9 and max(abs(hit[:2])) < 1 + 1e-9
    try: card_for_face([(0, 0, 0), (1, 0, 0), (1, 1, 0.5), (0, 1, 0)], (0, 0, 9), 5); raise SystemExit("a bent face must be refused")
    except ValueError: pass
    r = np.random.default_rng(1); D = []
    for turn, polar, n in ((0, 60, 400), (180, 70, 300), (90, 20, 20)):
        a, t = np.radians(turn + r.normal(0, 8, n)), np.radians(polar + r.normal(0, 6, n)); D += list(np.stack([np.sin(t) * np.cos(a), np.sin(t) * np.sin(a), np.cos(t)], 1))
    p = family(D, np.ones(len(D))); assert len(p) == 2 and p[0]["direction"][0] > .6 and p[1]["direction"][0] < -.6, p
    print("mirror_card selftest PASS")

if __name__ == "__main__":
    a = sys.argv
    if "--selftest" in a: selftest()
    elif len(a) > 1 and a[1] == "card":
        g = lambda k: a[a.index("--" + k) + 1]; v = lambda s: tuple(float(x) for x in s.split(","))
        k = card_for_face([v(p) for p in g("face").split()], v(g("camera")), float(g("distance")), float(g("margin")) if "--margin" in a else .15)
        print("centre %s  facing %s  %.1f x %.1f" % (np.round(k["centre"], 2), np.round(k["facing"], 3), k["width"], k["height"]))
    else: print(__doc__)
