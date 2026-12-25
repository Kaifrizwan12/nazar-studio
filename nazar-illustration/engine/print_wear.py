#!/usr/bin/env python3
"""print_wear.py: turns a clean render into a well-handled, hand-pulled print. No dots or specks.
  1 hand wobble   2 colour printed slightly off the line   3 patchy, dry colour   4 broken, thirsty ink line
Every mark is tied to its place on the page, so on a growing page a finished part never changes when something is added below.

    python print_wear.py in.png out.png [--k 1.0] [--y0 0] [--width-ref 2800] [--ink 2D1D1B] [--paper FEF7E6]
Cannot: judge whether the look suits the job, or keep fine detail under about 8 px at full size. Needs scipy (the warp and distance maps).
k: 0 clean .. 1 worn .. 1.5 battered. y0: where this picture starts on the full page (px), so separate panels share one print."""
import sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd


def field(H, W, cell, seed, y0=0):
    """Smooth random field, about -1..1, fixed by position (rows are made top-down, so extra height changes nothing above)."""
    cell = max(2, int(cell)); r, c = (H + y0) // cell + 5, W // cell + 5
    g = np.random.default_rng(seed).random((r, c)).astype(np.float32) * 2 - 1
    y = np.arange(y0, y0 + H, dtype=np.float32) / cell + 1; x = np.arange(W, dtype=np.float32) / cell + 1
    yi, xi = y.astype(int), x.astype(int); fy, fx = y - yi, x - xi; fy, fx = fy * fy * (3 - 2 * fy), fx * fx * (3 - 2 * fx)
    a = g[yi][:, xi] * (1 - fx) + g[yi][:, xi + 1] * fx; b = g[yi + 1][:, xi] * (1 - fx) + g[yi + 1][:, xi + 1] * fx
    return a * (1 - fy)[:, None] + b * fy[:, None]


def _rgb(h): h = h.lstrip("#"); return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32)


def wear(im, k=1.0, u=None, seed=11, y0=0, ink="2D1D1B", paper="FEF7E6"):
    """PIL image -> PIL image. u = size of the marks (default: picture width / 2800)."""
    a = np.asarray(im.convert("RGB"), np.float32); H, W = a.shape[:2]; u = u or W / 2800
    INK, PAPER = _rgb(ink), _rgb(paper); F = lambda cell, s: field(H, W, cell * u, seed + s, y0)
    dy = (5.5 * F(170, 1) + 2.6 * F(38, 2) + 1.2 * F(7, 3)) * u * k; dx = (5.5 * F(170, 4) + 2.6 * F(38, 5) + 1.2 * F(7, 6)) * u * k
    yy, xx = np.meshgrid(np.arange(H, dtype=np.float32), np.arange(W, dtype=np.float32), indexing="ij")
    a = np.stack([nd.map_coordinates(a[..., i], [yy + dy, xx + dx], order=1, mode="nearest") for i in range(3)], -1)
    line = np.clip((130 - a.max(2)) / 65, 0, 1); solid = nd.binary_dilation(line > .02, iterations=2)     # ink plate
    idx = nd.distance_transform_edt(solid, return_distances=False, return_indices=True); col = a[idx[0], idx[1]]   # colour plate
    sy, sx = int(round(3.5 * u * k)), int(round(4.5 * u * k)); col = np.pad(col, ((sy, 0), (sx, 0), (0, 0)), "edge")[:H, :W]
    tooth = F(3, 7) * .6 + F(6, 8) * .4; patch = F(230, 9) * .4 + F(97, 10) * .3 + F(41, 16) * .3
    col = col * (1 + .03 * k * patch)[..., None]
    dry = (np.clip((tooth - (.62 - .42 * np.clip(patch, 0, 1) * k)) / .22, 0, 1) * .42 * k)[..., None]
    col = col * (1 - dry) + PAPER * dry
    press = F(120, 12) * .6 + F(34, 13) * .4; t2 = F(3, 14) * .55 + F(8, 15) * .45
    gap = np.clip((t2 - (0.62 - .36 * np.clip(press, 0, 1) * k)) / .18, 0, 1) * .85 * k
    line = np.clip(line * (1 - gap) * (.95 + .05 * press), 0, 1)[..., None]
    out = col * (1 - line) + INK * line
    out += np.random.default_rng((seed, y0)).normal(0, 6.5 * min(k, 1), (H, W, 1)).astype(np.float32)
    return Image.fromarray(np.clip(out * .97 + PAPER * .03, 0, 255).astype(np.uint8))


def _selftest():
    from PIL import ImageDraw
    def page(h):
        im = Image.new("RGB", (400, h), "#FEF7E6"); d = ImageDraw.Draw(im)
        d.rectangle((40, 40, 200, 160), fill="#FF8A76", outline="#2D1D1B", width=8); return im
    a, b = np.asarray(wear(page(240), u=.5)).astype(int), np.asarray(wear(page(600), u=.5)).astype(int)
    assert np.array_equal(a[:180], b[:180]), "a finished part must not change when the page grows"
    clean = np.asarray(page(240)).astype(int)
    assert np.abs(a - clean).mean() > 2, "it changes the picture"
    assert np.abs(a[190:230, 300:380] - clean[190:230, 300:380]).mean() < 12, "bare paper stays clean"
    print("print_wear selftest: 3 checks PASS")


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a or a[0] == "--selftest": _selftest(); sys.exit()
    o = lambda f, d, t=float: t(a[a.index(f) + 1]) if f in a else d
    ref = o("--width-ref", 2800.0); im = Image.open(a[0])
    wear(im, k=o("--k", 1.0), u=im.width / ref, y0=o("--y0", 0, int), ink=o("--ink", "2D1D1B", str), paper=o("--paper", "FEF7E6", str)).save(a[1])
