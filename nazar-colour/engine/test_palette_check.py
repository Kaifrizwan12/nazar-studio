#!/usr/bin/env python3
"""Known-answer test for palette_check.py.

Proves: WCAG contrast (21:1 black/white, the published #767676 / #777777 boundary on white), OKLab of white and sRGB red
(Ottosson's values), a three-colour image comes back with its exact hexes, shares and roles, a red/green pair is flagged for
deutan viewers while blue/yellow is not, and derive_tokens complains when nothing is readable.
Does not prove: the colour-blind matrices against the paper, or that k-means is good on real photographs.
Run: python test_palette_check.py
"""
import os, sys, tempfile
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
import palette_check as pc


def h(x):
    return [int(x[i:i + 2], 16) / 255 for i in (1, 3, 5)]


def sw(x, share=0.5):
    L, a, b = pc.oklab(h(x))
    return {"hex": x, "rgb": h(x), "oklch": [float(L), float(np.hypot(a, b)), 0.0], "share": share}


def run():
    assert abs(pc.contrast(h("#000000"), h("#FFFFFF")) - 21) < 1e-6
    assert abs(pc.contrast(h("#767676"), h("#FFFFFF")) - 4.54) < 0.01
    assert abs(pc.contrast(h("#777777"), h("#FFFFFF")) - 4.48) < 0.01
    assert np.allclose(pc.oklab(h("#FFFFFF")), [1, 0, 0], atol=1e-3)
    assert np.allclose(pc.oklab(h("#FF0000")), [0.62796, 0.22486, 0.12585], atol=1e-3)

    # the WCAG labels on each side of the line
    assert pc.checks([sw("#767676"), sw("#FFFFFF")])[0]["wcag"] == "AA text"
    assert pc.checks([sw("#777777"), sw("#FFFFFF")])[0]["wcag"] == "large text / UI only"
    assert pc.checks([sw("#BBBBBB"), sw("#FFFFFF")])[0]["wcag"] == "fails"

    # FLAG: red and olive green collapse without the M or L cone; blue and yellow never do for them
    rg = pc.checks([sw("#B04000"), sw("#6B6B00")])[0]["collapses_for"]
    assert "deutan (no green)" in rg, rg
    by = pc.checks([sw("#0000FF"), sw("#FFFF00")])[0]["collapses_for"]
    assert not [n for n in by if n.startswith(("protan", "deutan"))], by

    with tempfile.TemporaryDirectory() as tmp:
        a = np.zeros((100, 100, 3), np.uint8)
        a[:] = (232, 228, 220); a[62:88] = (40, 60, 90); a[88:] = (220, 30, 30)
        Image.fromarray(a).save(os.path.join(tmp, "src.png"))
        r = pc.run(tmp, k=3)
    assert r["n_images"] == 1 and len(r["pairs"]) == 3
    got = [(p["hex"], p["role"]) for p in r["palette"]]
    assert got == [("#E8E4DC", "ground"), ("#283C5A", "support"), ("#DC1E1E", "accent")], got
    assert all(abs(p["share"] - s) < 0.03 for p, s in zip(r["palette"], (0.62, 0.26, 0.12))), r["palette"]

    tok, notes = pc.derive_tokens([sw("#000000"), sw("#FFFFFF"), sw("#1A1AB0")])
    assert (tok["base"], tok["light"]) == ("#000000", "#FFFFFF") and tok["accent"] == "#1A1AB0"
    assert any("accent is only" in n for n in notes), notes       # deep blue on black is under 3:1
    _, notes = pc.derive_tokens([sw("#666666"), sw("#777777"), sw("#888888")])
    assert any("4.5:1" in n for n in notes), notes


if __name__ == "__main__":
    run()
    print("PALETTE_CHECK SELFTEST PASS")
