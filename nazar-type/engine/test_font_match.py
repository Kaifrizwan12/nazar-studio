#!/usr/bin/env python3
"""Known-answer test for font_match.py, using only the fonts shipped in nazar-core/engine/fonts.

Proves: a headline drawn in Anton comes back as Anton (strong candidate); the same crop stretched 40% wide, or matched with
Anton taken out of the pool, is never a strong candidate; the verdict thresholds on hand-made rows; a blank crop stops.
The engine's system font folders are switched off, so the answer does not depend on the machine.
Does not prove: accuracy on photographs, small type or look-alike families.
Run: python test_font_match.py
"""
import os, shutil, sys, tempfile
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from PIL import Image, ImageDraw, ImageFont
import font_match as fm

FONTS = os.path.join(HERE, "..", "..", "nazar-core", "engine", "fonts")
TEXT = "SAME BRANDS."


def run():
    rows = lambda iou, ar, second: [(iou, iou, ar, "A", "a.ttf"), (second, second, 1.0, "B", "b.ttf")]
    assert fm.verdict(rows(0.95, 1.0, 0.80)).startswith("strong candidate")
    for bad in (rows(0.95, 1.10, 0.80), rows(0.85, 1.0, 0.60), rows(0.95, 1.0, 0.94)):
        assert fm.verdict(bad).startswith("near match"), fm.verdict(bad)
    assert fm.verdict(rows(0.60, 1.0, 0.50)).startswith("no installed font")
    assert fm.verdict([]) == "no candidates"

    fm.DIRS = []                                   # no system fonts
    with tempfile.TemporaryDirectory() as tmp:
        pool, rest = os.path.join(tmp, "pool"), os.path.join(tmp, "rest")
        os.makedirs(pool); os.makedirs(rest)
        for f in os.listdir(FONTS):
            if f.endswith(".ttf"):
                shutil.copy(os.path.join(FONTS, f), pool)
                if not f.startswith("Anton"):
                    shutil.copy(os.path.join(FONTS, f), rest)
        font = ImageFont.truetype(os.path.join(pool, "Anton-Regular.ttf"), 120)
        l, t, r, b = font.getbbox(TEXT)
        im = Image.new("RGB", (r - l + 40, b - t + 40), "white")
        ImageDraw.Draw(im).text((20 - l, 20 - t), TEXT, font=font, fill="black")
        crop, wide, blank = (os.path.join(tmp, n) for n in ("c.png", "w.png", "b.png"))
        im.save(crop)
        im.resize((int(im.width * 1.4), im.height), Image.LANCZOS).save(wide)
        Image.new("RGB", (200, 80), "white").save(blank)

        got, n = fm.match(crop, TEXT, [pool])
        assert n == 5 and got[0][4] == "Anton-Regular.ttf", got
        assert got[0][1] >= 0.90 and abs(got[0][2] - 1) <= 0.05, got[0]
        assert fm.verdict(got).startswith("strong candidate: Anton"), fm.verdict(got)
        got, _ = fm.match(wide, TEXT, [pool])
        assert not fm.verdict(got).startswith("strong candidate"), fm.verdict(got)
        got, _ = fm.match(crop, TEXT, [rest])
        assert not fm.verdict(got).startswith("strong candidate"), fm.verdict(got)
        try:
            fm.match(blank, TEXT, [pool])
            raise AssertionError("a blank crop should stop")
        except SystemExit as e:
            assert "no text" in str(e)


if __name__ == "__main__":
    run()
    print("FONT_MATCH SELFTEST PASS")
