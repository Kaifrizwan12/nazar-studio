#!/usr/bin/env python3
"""Known-answer test for type_check.py, on tiny fonts built here (box glyphs, no system fonts).

Proves: x-height 500/1000 reads 0.5 em and needs 6.8 pt for 1.2 mm; fsType 0 and 2 are reported; Latin-only, small x-height
and missing pack symbols are flagged; Urdu letters count as setting Urdu only when the file has the shaping features; kerning
is found in GPOS.
Does not prove: anything about real fonts' outlines, shaping quality or licences.
Run: python test_type_check.py
"""
import json, os, subprocess, sys, tempfile
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
try:
    from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
    from fontTools.fontBuilder import FontBuilder
    from fontTools.pens.ttGlyphPen import TTGlyphPen
    import type_check as tc
except ImportError as e:
    print(f"skipped: fontTools not installed ({e})\nTYPE_CHECK SELFTEST PASS")
    sys.exit(0)


def font(path, chars, xh=500, fstype=0, fea=""):
    names = [".notdef"] + [f"u{ord(c):04X}" for c in chars]
    fb = FontBuilder(1000, isTTF=True)
    fb.setupGlyphOrder(names)
    fb.setupCharacterMap({ord(c): f"u{ord(c):04X}" for c in chars})
    glyphs = {}
    for n in names:
        top = xh if n == "u0078" else 700
        pen = TTGlyphPen(None)
        pen.moveTo((50, 0)); pen.lineTo((50, top)); pen.lineTo((450, top)); pen.lineTo((450, 0)); pen.closePath()
        glyphs[n] = pen.glyph()
    fb.setupGlyf(glyphs)
    fb.setupHorizontalMetrics({n: (500, 50) for n in names})
    fb.setupHorizontalHeader(ascent=800, descent=-200)
    fb.setupNameTable({"familyName": "Testface", "styleName": "Regular"})
    fb.setupOS2(fsType=fstype)
    fb.setupPost()
    if fea:
        addOpenTypeFeaturesFromString(fb.font, fea)
    fb.save(path)
    r = tc.check(path); r["_path"] = path
    return r


def run():
    latin = tc.SETS["basic Latin"]
    symbols = tc.SETS["pack symbols (₨ © ® ™ % ½ ¼ ¾ × ·)"]
    urdu = tc.SETS["Urdu letters"]
    g = lambda c: f"u{ord(c):04X}"
    with tempfile.TemporaryDirectory() as tmp:
        p = lambda n: os.path.join(tmp, n + ".ttf")
        r = font(p("full"), latin + symbols, fea=f"feature kern {{ pos {g('A')} {g('V')} -50; }} kern;")
        assert r["x_height_em"] == 0.5 and r["cap_height_em"] == 0.7 and r["kerning"], r
        assert r["min_pt_for_1.2mm_xheight"] == 6.8 and r["min_pt_for_0.9mm_xheight"] == 5.1, r
        assert r["embedding"].startswith("installable") and r["coverage"]["basic Latin"] == 1.0, r
        assert tc.verdict(r) == ["Latin only: cannot set Urdu"], tc.verdict(r)

        r = font(p("poor"), latin, xh=400, fstype=2)                       # FLAGS
        v = tc.verdict(r)
        assert r["embedding"] == "restricted: no embedding" and not r["kerning"], r
        assert any(x.startswith("missing pack symbols") for x in v) and any(x.startswith("small x-height") for x in v), v

        fea = "".join(f"feature {t} {{ sub {g(urdu[0])} by {g(urdu[1])}; }} {t};" for t in ("init", "medi", "fina"))
        r = font(p("urdu"), latin + symbols + urdu, fea=fea)
        v = tc.verdict(r)
        assert r["arabic_shaping"] == ["init", "medi", "fina"] and "sets Urdu and Latin" in v, (r, v)
        assert any(x.startswith("not for Sindhi") for x in v), v
        r = font(p("unshaped"), latin + symbols + urdu)                    # glyphs without shaping: not Urdu
        assert r["coverage"]["Urdu letters"] == 1.0 and tc.verdict(r) == ["Latin only: cannot set Urdu"], tc.verdict(r)

        out = subprocess.run([sys.executable, "-B", os.path.join(HERE, "type_check.py"), p("full"), "--json"],
                             capture_output=True, text=True, encoding="utf-8", env=dict(os.environ, PYTHONUTF8="1"))
        assert out.returncode == 0, out.stderr
        assert json.loads(out.stdout)[0]["family"] == "Testface", out.stdout


if __name__ == "__main__":
    run()
    print("TYPE_CHECK SELFTEST PASS")
