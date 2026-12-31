"""proofs_pictures.py: measured tests of picture handling after the render. Plain Python with numpy and Pillow, no Blender.
  python proofs_pictures.py <out folder> [name ...]        writes proofs_pictures.json"""
import json, math, os, sys, time, traceback
import numpy as np
from PIL import Image, ImageFilter
import io

def cells(a, n=20): h, w = (x // n * n for x in a.shape[:2]); return a[:h, :w].reshape(h // n, n, w // n, n).mean((1, 3))
def box(a, r): q = np.pad(a, r, mode="edge"); c = np.pad(q, ((1, 0), (1, 0))).cumsum(0).cumsum(1); n = 2 * r + 1; return (c[n:, n:] - c[:-n, n:] - c[n:, :-n] + c[:-n, :-n]) / n ** 2
def big(a, size, how=Image.BILINEAR): return np.asarray(Image.fromarray(a.astype(np.float32)).resize((size, size), how))

def local_fault():
    """does a mean or a share of pixels notice a 40 x 40 px fault in a 2000 x 2000 picture?"""
    g = np.random.default_rng(0); a = .5 + g.normal(0, .02, (2000, 2000)); b = a.copy(); b[900:940, 900:940] += .2; d = abs(b - a)
    r = dict(mean=float(d.mean()), percent_over_0_016=float((d > .016).mean() * 100), largest_20px_cell=float(cells(d).max())); r["holds"] = r["percent_over_0_016"] < 1 and r["largest_20px_cell"] > .1; return r

def jpeg_lines():
    """a 1 px red line in a JPEG: 4:2:0 against 4:4:4 at three qualities"""
    c = (179, 32, 42); r = {}
    for bg in ((255, 255, 255), (20, 20, 20)):
        a = np.zeros((256, 256, 3), np.uint8) + np.uint8(bg); a[:, ::7] = c
        for sub in (2, 0):
            for q in (80, 92, 95): f = io.BytesIO(); Image.fromarray(a).save(f, "JPEG", quality=q, subsampling=sub); r["%s, %s, quality %d" % ("on white" if bg[0] > 99 else "on black", "4:2:0" if sub else "4:4:4", q)] = np.asarray(Image.open(f)).astype(float)[:, ::7].mean((0, 1)).round().tolist()
    far = lambda v: max(abs(x - y) for x, y in zip(v, c)); r["holds"] = all(far(v) > 40 for n, v in r.items() if "4:2:0" in n) and all(far(v) < 12 for n, v in r.items() if "4:4:4" in n and "80" not in n); return r

def pillow_alpha():
    """opaque blue beside hidden (alpha 0) red: which Pillow calls let the hidden red bleed in?"""
    a = np.zeros((64, 64, 4), np.uint8); a[:, :32] = (0, 0, 255, 255); a[:, 32:] = (255, 0, 0, 0); im = Image.fromarray(a); red = lambda i: int(np.asarray(i)[..., 0][np.asarray(i)[..., 3] > 0].max())
    r = dict(resize=red(im.resize((30, 30), Image.BICUBIC)), reduce=red(im.reduce(3)), rotate=red(im.rotate(20, Image.BICUBIC)), blur=red(im.filter(ImageFilter.GaussianBlur(3))), box_blur=red(im.filter(ImageFilter.BoxBlur(3))), blur_premultiplied=red(im.convert("RGBa").filter(ImageFilter.GaussianBlur(3)).convert("RGBA")))
    r["holds"] = max(r["resize"], r["reduce"], r["rotate"], r["blur_premultiplied"]) <= 2 and r["blur"] > 100; return r

def thin_alpha():
    """straight colour where alpha is tiny: colour 0.02 with noise 0.0005"""
    g = np.random.default_rng(1); r = {"alpha %g" % a: float(np.abs((.02 * a + g.normal(0, .0005, 20000)) / a).mean()) for a in (.5, .05, .005, .001)}; r["holds"] = r["alpha 0.001"] > 5 * .02 and r["alpha 0.05"] < 2 * .02; return r

def enlarge_light():
    """enlarging a step from 0.1 to 20 by 8: which filters go below zero?"""
    a = np.full((32, 32), .1, np.float32); a[:, 16:] = 20; r = {n: [float(x) for x in (lambda q: (q.min(), q.max()))(np.asarray(Image.fromarray(a).resize((256, 256), h)))] for n, h in dict(bilinear=Image.BILINEAR, bicubic=Image.BICUBIC, lanczos=Image.LANCZOS).items()}
    r["holds"] = r["bilinear"][0] >= .0999 and r["bicubic"][0] < 0 and r["lanczos"][0] < 0; return r

def _scene(n, seed=3):
    """a soft backdrop, a disc with fine lines and a strap like band: display values 0-1"""
    y, x = np.mgrid[0:n, 0:n] / n; a = .55 + .3 * y; d = np.hypot(x - .5, y - .45); a = np.where(d < .25, .25 + .12 * np.sin(260 * x) + .5 * np.clip((.25 - d) * 4, 0, 1), a); a = np.where((abs(x - .5) < .07) & (y > .72), .12 + .05 * np.sin(400 * y), a); return np.clip(a, 0, 1)

def look_transfer():
    """an approved small picture (curve v^0.7 and a shade) carried to a large render: enlarging the small one, frequency split, guided fit at several window sizes; worst 16 px cell, the mean, and the halo along the edge, in levels of 255. A second run has a fault in the small picture"""
    n, m = 1024, 256; I = _scene(n); q = np.round(255 * np.asarray(Image.fromarray((I).astype(np.float32)).reduce(4))) / 255; sh = lambda k: .85 + .15 * np.mgrid[0:k, 0:k][1] / k; p = np.round(255 * q ** .7 * sh(m)) / 255; want = I ** .7 * sh(n); r = {}
    def guided(p, w, eps): a = box(q, w); b = box(p, w); A = (box(q * p, w) - a * b) / (box(q * q, w) - a * a + eps); B = b - A * a; return big(box(A, w), n) * I + big(box(B, w), n)
    def split(p): return box(big(p, n), 12) + I - box(I, 12)
    y, x = np.mgrid[0:n, 0:n] / n; edge = abs(np.hypot(x - .5, y - .45) - .25) < .02
    def score(o): d = abs(o - want) * 255; return dict(worst_cell=float(cells(d, 16).max()), mean=float(d.mean()), along_the_edge=float(d[edge].mean()))
    r["enlarged"] = score(big(p, n)); r["frequency split"] = score(split(p))
    for w in (2, 4, 8, 16, 32):
        for eps in (1e-2, 1e-4, 1e-6): r["guided, window %d, eps %g" % (w, eps)] = score(guided(p, w, eps))
    f = p.copy(); f[60:64, 20:24] += .3; at = np.s_[240:256, 80:96]; r["fault of 0.30 comes through as"] = {a: float((x[at] - y[at]).max()) for a, x, y in (("enlarged", big(f, n), big(p, n)), ("frequency split", split(f), split(p)), ("guided 8", guided(f, 8, 1e-4), guided(p, 8, 1e-4)))}
    g = [v for a, v in r.items() if a.startswith("guided")]; r["holds"] = min(v["worst_cell"] for v in g) < .5 * r["enlarged"]["worst_cell"] and r["fault of 0.30 comes through as"]["guided 8"] < .1; return r

def dither():
    """a slow ramp (0.20 to 0.22 over 2000 px) in 8 bit: widest flat band without and with triangular noise of 2 levels peak to peak, and is the mean kept?"""
    g = np.random.default_rng(0); a = np.tile(np.linspace(.2, .22, 2000), (64, 1)); p = np.floor(a * 255 + .5); d = np.floor(a * 255 + .5 + g.random(a.shape) - g.random(a.shape)); run = lambda v: int(max(len(x) for x in np.split(v, np.nonzero(np.diff(v))[0] + 1)))
    r = dict(widest_band_plain=run(p[0]), widest_run_dithered=run(d[0]), column_mean_miss=float(abs(d.mean(0) - a[0] * 255).max()), added_noise_levels=float((d - a * 255).std())); r["holds"] = r["widest_band_plain"] > 300 and r["widest_run_dithered"] < 40; return r

def edge_and_noise():
    """can the edge softness and the noise of a photo be read back? Known blur 1.5 px and noise 0.02 on a step edge, a flat patch, and a patterned patch"""
    g = np.random.default_rng(2)
    def blur(a, s): R = int(5 * s + 1); q = np.exp(-np.arange(-R, R + 1) ** 2 / (2 * s * s)); q /= q.sum(); f = lambda v: np.convolve(np.pad(v, R, mode="edge"), q, "valid"); return np.apply_along_axis(f, 0, np.apply_along_axis(f, 1, a))
    def noise(a): N = np.array([[1, -2, 1], [-2, 4, -2], [1, -2, 1]]); h, w = a.shape; c = sum(N[i, j] * a[i:h - 2 + i, j:w - 2 + j] for i in range(3) for j in range(3)); return math.sqrt(math.pi / 2) / (6 * (w - 2) * (h - 2)) * abs(c).sum()
    def soft(a, s0, top=.9): G = lambda x: np.hypot(*np.gradient(x)); u, v = G(a), G(blur(a, s0)); M = u > top * u.max(); R = np.median(u[M] / v[M]); return float(s0 / math.sqrt(R * R - 1)) if R > 1 else None
    step = np.zeros((96, 96)) + .2; y, x = np.mgrid[0:96, 0:96]; step[x + .3 * y > 60] = .8; r = {}
    for s in (.8, 1.5, 3): e = blur(step, s); r["blur %g" % s] = {"clean, reblur %g" % q: soft(e, q) for q in (1, 2)}; r["blur %g" % s]["clean, all of the edge instead of its crest"] = soft(e, 2, .3); r["blur %g" % s]["with noise 0.02"] = soft(e + g.normal(0, .02, e.shape), 2)
    flat = .5 + g.normal(0, .02, (128, 128)); tex = flat + .05 * np.sin(np.mgrid[0:128, 0:128][1] * 1.1) * np.sin(np.mgrid[0:128, 0:128][0] * 1.3); r["noise, flat patch"] = float(noise(flat)); r["noise, fine pattern"] = float(noise(tex)); r["holds"] = abs(r["noise, flat patch"] / .02 - 1) < .04 and abs(r["blur 1.5"]["clean, reblur 2"] / 1.5 - 1) < .1 and abs(r["blur 3"]["clean, reblur 2"] / 3 - 1) < .1; return r

ALL = [local_fault, jpeg_lines, pillow_alpha, thin_alpha, enlarge_light, look_transfer, dither, edge_and_noise]
if __name__ == "__main__":
    a = sys.argv[1:]; os.makedirs(a[0], exist_ok=True); f = os.path.join(a[0], "proofs_pictures.json"); res = json.load(open(f)) if os.path.exists(f) else {}
    for q in ALL:
        if a[1:] and q.__name__ not in a[1:]: continue
        t = time.time()
        try: r = q()
        except Exception: r = dict(error=traceback.format_exc()[-900:], holds=None)
        res[q.__name__] = dict(question=" ".join(q.__doc__.split()), **json.loads(json.dumps(r, default=lambda o: o.item() if hasattr(o, "item") else str(o)), parse_float=lambda x: float("%.5g" % float(x))), seconds=round(time.time() - t, 1)); print("PROOF", q.__name__, json.dumps(res[q.__name__]))
        json.dump(res, open(f, "w"), indent=1)
    print("DOES NOT HOLD:", [n for n, v in res.items() if not v.get("holds")] or "none")
