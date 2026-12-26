#!/usr/bin/env python3
"""lift_ink.py: real handwriting from a phone photo -> clean ink mask. See references/handwriting.md.

    python lift_ink.py photo.jpg ink.png [--pen 0]     # white ink on black; --pen N adds N px to both sides of every stroke
Removes shadows and paper (divides by the paper brightness), drops specks, keeps dots and full stops.
Cannot: read the words, flatten a tilted page (do that first), or lift faint pencil. Very small dots (under 20 px) are dropped as specks. Needs scipy.
collide(a, b) says whether two placed word masks touch (tails into the next line)."""
import sys
import numpy as np
from PIL import Image, ImageOps
from scipy import ndimage as nd


def lift(im, pen=0.0, speck=20):
    g = np.asarray(ImageOps.exif_transpose(im).convert("L"), np.float32)
    s = max(1, max(g.shape) // 600)
    small = np.asarray(Image.fromarray(g.astype(np.uint8)).reduce(s), np.float32)
    paper = nd.gaussian_filter(nd.grey_closing(small, size=(15, 15)), 5)
    paper = np.asarray(Image.fromarray(paper.astype(np.uint8)).resize((g.shape[1], g.shape[0]), Image.BILINEAR), np.float32)
    m = np.clip((1 - g / np.maximum(paper, 1) - .22) / .28, 0, 1)
    lab, n = nd.label(m > .3); size = nd.sum(m > .3, lab, range(n + 1)); keep = size >= speck; keep[0] = False
    m = np.where(nd.binary_dilation(keep[lab], iterations=2), m, 0)
    if pen: m = np.clip(pen + .5 - nd.distance_transform_edt(m < .5), 0, 1)
    return m.astype(np.float32)


def collide(a, at_a, b, at_b, air=3):
    """a, b: ink masks; at_a, at_b: (x, y) of their top-left corners. True if closer than `air` px."""
    a = nd.binary_dilation(np.pad(a > .35, air), iterations=air); ax, ay = at_a[0] - air, at_a[1] - air; bx, by = at_b
    x0, y0 = max(ax, bx), max(ay, by); x1, y1 = min(ax + a.shape[1], bx + b.shape[1]), min(ay + a.shape[0], by + b.shape[0])
    if x1 <= x0 or y1 <= y0: return False
    return bool((a[y0 - ay:y1 - ay, x0 - ax:x1 - ax] & (b[y0 - by:y1 - by, x0 - bx:x1 - bx] > .35)).any())


def _selftest():
    from PIL import ImageDraw
    shade = np.tile(np.linspace(235, 130, 600).astype(np.uint8), (300, 1))                 # a shadow across the page
    im = Image.fromarray(shade); d = ImageDraw.Draw(im)
    for x in (60, 500): d.line((x, 100, x + 40, 200), fill=30, width=9)
    d.point((300, 150), fill=20)                                                           # a speck
    m = lift(im)
    assert m[150, 80] > .9 and m[150, 520] > .9, "ink found in light and in shadow"
    assert m[150, 300] == 0 and m[50, 560] == 0, "speck and shadow removed"
    assert (lift(im, pen=3) > .5).sum() > (m > .5).sum()
    one = np.ones((10, 10), np.float32)
    assert collide(one, (0, 0), one, (12, 0)) and not collide(one, (0, 0), one, (20, 0))
    print("lift_ink selftest: 4 checks PASS")


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a or a[0] == "--selftest": _selftest(); sys.exit()
    m = lift(Image.open(a[0]), pen=float(a[a.index("--pen") + 1]) if "--pen" in a else 0)
    Image.fromarray((m * 255).astype(np.uint8)).save(a[1]); print("saved", a[1], m.shape[::-1])
