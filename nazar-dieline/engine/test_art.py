#!/usr/bin/env python3
"""Known-answer test for art.py: its helpers and the automatic window checks.

Proves: 21:1 black/white, window outline corners, the upright frame of a panel and of the same panel turned 180 degrees, and
that a window is cut cleanly when it has room, warned when it is near a crease, failed when it crosses one or sits on an
opaque white film.
Does not prove: the artwork layout or the rendered files.
Run: python test_art.py
"""
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import art as A
import dieline as dl


def windows(substrate="board", **block):
    """One window on the front of a 100 x 60 x 150 carton."""
    job = {"style": "rte", "L": 100, "W": 60, "D": 150, "caliper": 0.5, "safe": 3,
           "art": {"substrate": substrate, "patch_margin": 12, "panels": {"Front": {"blocks": [dict(block, type="window")]}}}}
    d = dl.Drawing("w", "rte", job)
    dl.STYLES["rte"](d, job)
    A.collect_windows(d)
    return d, [q[0] for q in d.art_qa]


def run():
    assert abs(A.contrast("#000000", "#FFFFFF") - 21) < 1e-6
    assert A.shape_poly(1, 2, 3, 4) == [(1, 2), (4, 2), (4, 6), (1, 6)]
    assert A.match_panel("Side A", {"Side": 1}) == 1 and A.match_panel("Back", {"Front": 1}) is None
    poly = [(10, 20), (40, 20), (40, 70), (10, 70)]
    assert A.panel_frame(poly, (0, -1)) == ("translate(10.000,20.000) rotate(0.0)", 30, 50)
    tr, pw, ph = A.panel_frame(poly, (0, 1))
    assert tr.startswith("translate(40.000,70.000) rotate(") and abs(pw - 30) < 1e-9 and abs(ph - 50) < 1e-9, tr

    d, lv = windows(x=0.25, y=0.25, w=0.5, h=0.4, shape="rect")
    assert lv == [] and len(d.holes) == 1 and "patch" in d.windows[0], d.art_qa
    d, lv = windows(x=0.0, y=0.3, w=0.5, h=0.3)                   # 3 mm from the crease
    assert "P2" in lv and "P1" not in lv, d.art_qa
    d, lv = windows(x=0.106, y=0.3, w=0.4, h=0.3)                 # 13 mm: clears the 12 mm film patch, not the 15 mm rule
    assert lv == ["P2"], d.art_qa
    d, lv = windows(x=0.5, y=0.3, w=0.8, h=0.3)                   # runs off the panel
    assert "P1" in lv, d.art_qa
    d, lv = windows(substrate="white", x=0.25, y=0.25, w=0.5, h=0.4)
    assert lv == ["P1"] and not d.holes, d.art_qa


if __name__ == "__main__":
    run()
    print("ART SELFTEST PASS")
