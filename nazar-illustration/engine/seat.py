#!/usr/bin/env python3
"""seat.py: size and centre a drawing by what is REALLY drawn, not by an estimated footprint.

    from seat import drawn_box, seat
    box = drawn_box(image, background)             # (x0, y0, x1, y1, visual centre x) of the pixels that differ
    k, dx, dy = seat(box, cell, fill=.88)          # scale and move so it stands on the cell floor, optically centred
Cannot: know what the object stands on (a trailing cable or shadow counts as the base), or judge likeness and style.
Render the object ALONE on one flat key colour, measure it, then draw it into the page with k, dx, dy (x' = x*k + dx)."""
import sys
import numpy as np
from PIL import Image


def drawn_box(im, bg, tol=40):
    a = np.asarray(im.convert("RGB"), np.int32); g = np.array([int(bg.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)])
    ys, xs = np.where(np.abs(a - g).sum(2) > tol)
    if not len(xs): raise ValueError("nothing drawn: the picture is all background")
    return (float(xs.min()), float(ys.min()), float(xs.max() + 1), float(ys.max() + 1), float(xs.mean()))


def seat(box, cell, fill=.88, floor=0.0, weight=.5):
    """cell = (x0, y0, x1, y1). weight: 0 centres the bounding box, 1 centres the visual mass."""
    x0, y0, x1, y1, mx = box; a, b, c, d = cell
    k = min((c - a) * fill / (x1 - x0), (d - b - floor) * fill / (y1 - y0))
    cx = (x0 + x1) / 2 * (1 - weight) + mx * weight
    dx = (a + c) / 2 - cx * k
    dx = min(max(dx, a - x0 * k), c - x1 * k)                  # never pushed out through a side
    return k, dx, d - floor - y1 * k


def _selftest():
    from PIL import ImageDraw
    im = Image.new("RGB", (200, 200), "#FF00FF"); d = ImageDraw.Draw(im)
    d.rectangle((20, 100, 59, 139), fill="#000000"); d.rectangle((60, 135, 119, 139), fill="#000000")   # heavy on the left
    box = drawn_box(im, "#FF00FF"); assert box[:4] == (20, 100, 120, 140) and box[4] < 60
    k, dx, dy = seat(box, (0, 0, 300, 100))
    assert abs((box[3] * k + dy) - 100) < 1e-6 and abs((box[3] - box[1]) * k - 88) < 1e-6, "stands on the floor, fills the height"
    assert box[0] * k + dx >= 0 and box[2] * k + dx <= 300
    assert (box[0] * k + dx + box[2] * k + dx) / 2 > 150, "box shifted right so the heavy side looks centred"
    print("seat selftest: 4 checks PASS")


if __name__ == "__main__":
    _selftest()
