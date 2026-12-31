#!/usr/bin/env python3
"""Known-answer test for dieline.py.

Proves: flat sizes and crease positions worked out by hand for a reverse tuck end, a sleeve and an RSC case (inside size plus
caliper allowances), L/W swapping, the McKee compression figure (5.87 x ECT x sqrt(caliper x perimeter)), sheet nesting, over-long
dust flaps warned, an unknown style refused, and that the DXF and spec written to a temp folder carry the same size.
Does not prove: that the allowances suit a converter, or the geometry of the other styles.
Run: python test_dieline.py
"""
import os, sys, tempfile
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dieline as dl


def draw(**job):
    d = dl.Drawing("t", job["style"], job)
    dl.STYLES[job["style"]](d, job)
    return d


def size(d):
    x0, y0, x1, y1 = d.bbox()
    return round(x1 - x0, 3), round(y1 - y0, 3)


def creases_x(d):
    return sorted({round(l[0][0], 3) for l in d.lines["CREASE"] if abs(l[0][0] - l[-1][0]) < 1e-9 and l[0][0] > 0.01})


def run():
    assert dl.area([(0, 0), (10, 0), (10, 10), (0, 10)]) == 100 and dl.length([(0, 0), (3, 4)]) == 5
    a = dl.sag_arc(0, 10, 2)
    assert a[0] == (0, 0) and a[-1] == (10, 0) and abs(max(q[1] for q in a) - 2) < 1e-6
    assert dl.nest(400, 300, (1000, 1200), 0, 0) == (9, 3, 3, True)

    # 60 x 30 x 120, caliper 0.5: panels 30.5 / 60.5, depth 121, glue 18, closure 30.5 + tuck 13.725
    d = draw(style="rte", L=60, W=30, D=120, caliper=0.5)
    assert size(d) == (200.0, 209.45), size(d)
    assert creases_x(d)[:3] == [30.5, 91.0, 121.5], creases_x(d)
    assert len(d.outlines) == 1 and not d.warn
    assert size(draw(style="rte", L=30, W=60, D=120, caliper=0.5)) == size(d)
    assert size(draw(style="sleeve", L=60, W=30, D=120, caliper=0.5)) == (200.0, 120.0)
    assert any("collide" in w for w in draw(style="rte", L=60, W=30, D=120, caliper=0.5, dust=40).warn)

    # FEFCO 0201, C flute (4 mm): 35 joint + 2x304 + 2x204 wide; depth 158 + two flaps of 102
    r = draw(style="rsc", L=300, W=200, D=150, flute="C", ect=32)
    assert size(r) == (1051.0, 362.0), size(r)
    assert "468 lbf" in r.facts["McKee estimate"], r.facts["McKee estimate"]
    assert size(draw(style="hsc", L=300, W=200, D=150, flute="C"))[1] == 260.0

    with tempfile.TemporaryDirectory() as tmp:
        base = dl.build({"name": "box", "style": "rte", "L": 60, "W": 30, "D": 120, "caliper": 0.5}, tmp)
        assert "200.0 × 209." in open(base + "_spec.md", encoding="utf-8").read()
        assert os.path.getsize(base + ".svg") > 1000
        rows = open(base + ".dxf", encoding="utf-8").read().split("\n")
        xs, ys, i = [], [], 0
        while i < len(rows) - 1:
            if rows[i] == "0" and rows[i + 1] == "LINE":
                f = dict(zip(rows[i + 2:i + 14:2], rows[i + 3:i + 14:2]))
                if f["8"] == "CUT":
                    xs += [float(f["10"]), float(f["11"])]; ys += [float(f["20"]), float(f["21"])]
            i += 1
        assert abs(max(xs) - min(xs) - 200) < 0.01 and abs(max(ys) - min(ys) - 209.45) < 0.01, (min(xs), max(xs), min(ys), max(ys))
        try:
            dl.build({"style": "nope"}, tmp)
            raise AssertionError("unknown style accepted")
        except SystemExit as e:
            assert "Unknown style" in str(e)


if __name__ == "__main__":
    run()
    print("DIELINE SELFTEST PASS")
