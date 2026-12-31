"""picture_check.py: is this render good, fresh and unchanged where it should be? numpy + Pillow.

  python picture_check.py exposure shot.png [--max-blown 0.01]
  python picture_check.py local old.png new.png [--parts mask.npy] [--cell 12] [--limit 8]
  python picture_check.py noise seed1.png seed2.png            two renders of one scene that differ only in the seed
  python picture_check.py metal shot.png mask.npy --part 3     dark end, middle and bright end inside one part
  python picture_check.py --selftest

`local` lists the places that moved most in every part. A part's average hides them: a black strip can leave the mean of a large part almost
unchanged. `noise` correlates the fine detail of both pictures: near 1 = it belongs to the scene, more samples will not remove it; near 0 =
it is noise, more samples or a denoiser will. Between the two it says "mixed".
What it cannot do: it does not know what looks good or real. It needs same-size pictures from the same camera."""
import sys
import numpy as np              # Pillow is loaded only where a picture is opened: Blender's own Python does not have it

def grey(p, ground=128):
    from PIL import Image
    im = Image.open(p).convert("RGBA"); g = Image.new("RGB", im.size, (ground,) * 3); g.paste(im, (0, 0), im)
    return np.asarray(g, float) @ np.array([0.2126, 0.7152, 0.0722])

def exposure(p, max_blown=0.01, hi=252, lo=3):
    from PIL import Image
    top = np.asarray(Image.open(p).convert("RGB")).max(2)
    return dict(blown=float((top >= hi).mean()), crushed=float((top <= lo).mean()), ok=bool((top >= hi).mean() <= max_blown))

def local(a, b, parts=None, cell=12, limit=8.0, most=5):
    """per part: mean change, share of cells that moved by `limit` levels or more, and the worst places (x, y, old, new)"""
    if a.shape != b.shape: raise ValueError("the pictures differ in size: %s and %s" % (a.shape, b.shape))
    m = np.ones(a.shape, int) if parts is None else parts.astype(int)
    if m.shape != a.shape: raise ValueError("the part map has another size")
    pad = [(0, -s % cell) for s in a.shape]                          # the right and bottom edges are checked too
    fold = lambda x: np.pad(x, pad).reshape((x.shape[0] + pad[0][1]) // cell, cell, -1, cell).sum((1, 3))
    out = {}
    for r in [int(v) for v in np.unique(m) if v]:
        s = m == r; n = fold(s * 1.0); need = min(0.25 * cell * cell, n.max())
        A, B = (fold(np.where(s, x, 0.0)) / np.maximum(n, 1) for x in (a, b)); d = np.where(n >= need, B - A, 0.0); places = []
        for k in np.argsort(-abs(d), axis=None):
            y, x = divmod(int(k), d.shape[1])
            if abs(d[y, x]) < limit or len(places) == most: break
            if all(abs(y - q[4]) + abs(x - q[5]) > 6 for q in places):
                places.append((int((x + .5) * cell), int((y + .5) * cell), float(A[y, x]), float(B[y, x]), y, x))
        out[r] = dict(mean=float((b - a)[s].mean()), moved=float((abs(d) >= limit).sum() / (n >= need).sum()), places=[q[:4] for q in places])
    return out

def fine(x):
    p = np.pad(x, 1, mode="edge"); h, w = x.shape
    return x - sum(p[i:i + h, j:j + w] for i in range(3) for j in range(3)) / 9.0

def noise(a, b):
    if a.shape != b.shape: raise ValueError("the pictures differ in size")
    x, y = fine(a).ravel(), fine(b).ravel()
    if x.std() < 1e-9 or y.std() < 1e-9: return dict(correlation=None, verdict="no fine detail")
    if np.array_equal(a, b): return dict(correlation=1.0, verdict="identical pictures: the seed did not change, test not valid")
    c = float(np.corrcoef(x, y)[0, 1])
    return dict(correlation=c, verdict="scene" if c > .9 else "noise" if c < .3 else "mixed")

def spread(a, parts, part):
    v = a[parts == part]
    if not v.size: raise ValueError("part %s is not in the map" % part)
    lo, mid, hi = np.percentile(v, (5, 50, 95)); return dict(p5=float(lo), p50=float(mid), p95=float(hi), run=float(hi - lo))

def selftest():
    a = np.full((240, 246), 40.0); m = np.ones(a.shape, int); m[:, 120:] = 2; b = a.copy(); b[60:72, 24:36] = 8
    r = local(a, b, m); assert abs(r[1]["mean"]) < .3 and r[1]["places"][0] == (30, 66, 40.0, 8.0) and not r[2]["places"], r
    b = a.copy(); b[:, 240:] = 200; assert local(a, b, m)[2]["places"], "a fault on the right edge is found"
    rng = np.random.default_rng(1); s = rng.normal(0, 20, (200, 200)); n = lambda k: rng.normal(0, k, (200, 200))
    assert noise(s + n(1), s + n(1))["verdict"] == "scene" and noise(n(20), n(20))["verdict"] == "noise" and noise(s + n(15), s + n(15))["verdict"] == "mixed"
    assert "not valid" in noise(s, s)["verdict"]
    import tempfile, os
    from PIL import Image
    with tempfile.TemporaryDirectory() as d:
        im = np.full((100, 100, 3), 128, np.uint8); im[:2] = 255; p = os.path.join(d, "x.png"); Image.fromarray(im).save(p); e = exposure(p)
        assert abs(e["blown"] - .02) < 1e-9 and not e["ok"]
    g = np.tile(np.linspace(0, 100, 101), (10, 1)); q = spread(g, np.ones(g.shape, int), 1); assert abs(q["run"] - 90) < 1e-6
    print("picture_check selftest PASS")

def main(a):
    g = lambda k, d=None: a[a.index("--" + k) + 1] if "--" + k in a else d
    if a[0] == "exposure":
        e = exposure(a[1], float(g("max-blown", .01))); print(e); return 0 if e["ok"] else 1
    if a[0] == "local":
        r = local(grey(a[1]), grey(a[2]), np.load(g("parts")) if g("parts") else None, int(g("cell", 12)), float(g("limit", 8)))
        for k, v in r.items(): print("part %-4s mean %+6.1f  cells moved %5.1f %%  %s" % (k, v["mean"], 100 * v["moved"], "; ".join("(%d,%d) %.0f>%.0f" % p for p in v["places"])))
        return 1 if any(v["places"] for v in r.values()) else 0
    if a[0] == "noise": print(noise(grey(a[1]), grey(a[2]))); return 0
    if a[0] == "metal": print(spread(grey(a[1]), np.load(a[2]), int(g("part", 1)))); return 0
    sys.exit(__doc__)

if __name__ == "__main__":
    selftest() if "--selftest" in sys.argv else sys.exit(main(sys.argv[1:])) if len(sys.argv) > 1 else print(__doc__)
