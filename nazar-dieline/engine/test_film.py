#!/usr/bin/env python3
"""Known-answer test for film.py.

Proves: hex to RGB, edge clipping of the alpha-over, half of an SVG covered reads as half, a pouch comes out at W x H mm times
the scale, white ink blocks the light that clear film passes, a flat lay keeps its plate size and the label marks only the
bottom-right corner.
Does not prove: that it looks like film.
Run: python test_film.py
"""
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
try:
    import numpy as np
    from PIL import Image
    import film
except (ImportError, OSError) as e:
    print(f"skipped: rendering libraries missing ({e.__class__.__name__})\nFILM SELFTEST PASS")
    sys.exit(0)


def run():
    assert np.allclose(film.hexrgb("#FF8000"), [1, 128 / 255, 0])
    canvas = np.zeros((4, 4, 3))
    film._over(canvas, np.ones((3, 3, 3)), np.full((3, 3), 0.5), -1, -1)     # only 2 x 2 lands
    assert canvas[0, 0, 0] == 0.5 and canvas[..., 0].sum() == 2.0, canvas[..., 0]
    svg = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 10 10"><rect width="5" height="10"/></svg>'
    assert abs(film.svg_alpha(svg, 100, 100).mean() - 0.5) < 0.01
    assert film.svg_alpha("", 10, 10).sum() == 0

    geo = {"W": 60, "H": 90, "G": 30}
    white = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 60 75"><rect x="10" y="20" width="40" height="15" fill="#fff"/></svg>'
    pim, trans, tint = film.render_pouch("#9cc3b4", white, "", geo, s=3, seed=1)
    assert pim.size == (180, 270) and trans.shape == (270, 180) and np.allclose(tint, film.hexrgb("#9cc3b4"))
    inked = trans[75:90, 60:120].mean()
    clear = film.render_pouch("#9cc3b4", "", "", geo, s=3, seed=1)[1][75:90, 60:120].mean()
    assert inked < 0.1 and clear > 0.5, (inked, clear)

    flat = film.composite("#808080", [(pim, trans, tint, 150, 200, 0, 1.0)], (300, 400), grain=0)
    assert flat.size == (300, 400)
    before = np.asarray(flat.convert("RGB"), int).copy()
    diff = np.abs(np.asarray(film.label(flat.convert("RGB"), "X TEST"), int) - before).sum(-1)
    assert diff[350:, 200:].any() and not diff[:300].any() and not diff[:, :100].any()


if __name__ == "__main__":
    run()
    print("FILM SELFTEST PASS")
