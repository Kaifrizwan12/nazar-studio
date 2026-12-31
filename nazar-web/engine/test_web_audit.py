#!/usr/bin/env python3
"""Known-answer test for web_audit.py.

Proves: a sound page (black on white, 21:1) reports only ok; a broken page gets every fault: lang, title, viewport, two h1,
a skipped level, a missing alt, missing sizes, an image over twice its shown width (PNG and JPEG headers read), empty and
"click here" links, #777 on white (4.48:1, under 4.5); weight is the sum of the bytes.
Does not prove: CSS written other ways (minified body rules, rgb() colours, cascade) or anything needing a browser.
Run: python test_web_audit.py
"""
import os, sys, tempfile
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
import web_audit as wa

GOOD = """<!doctype html><html lang="en"><head><title>T</title><meta name="viewport" content="width=device-width">
<style>body { color: #000000; background: #ffffff; }</style></head><body><h1>A</h1><h2>B</h2>
<img src="ok.png" alt="x" width="200" height="200"><a href="/">Our work</a></body></html>"""
BAD = """<!doctype html><html><head><style>body { color: #777777; background: #ffffff; } .s { width: 100px; }</style></head>
<body><h1>A</h1><h1>B</h1><h3>C</h3><img src="big.png" class="s"><img src="big.jpg" alt="j" width="100" height="100">
<a href="/x"></a><a href="/y">click here</a></body></html>"""


def run():
    assert abs(wa.contrast("#000", "#fff") - 21) < 1e-6
    with tempfile.TemporaryDirectory() as tmp:
        tight = os.path.join(tmp, "tight.html")      # colour written first, and a linked picture: both were once misread
        open(tight, "w", encoding="utf-8").write('<style>body{color:#777777;background:#ffffff}</style><a href="/"><img alt="Home" src="x"></a><a href="/m" aria-label="Menu"></a>')
        got = " | ".join(m for _, m in wa.audit(tight)["findings"])
        assert "4.48:1" in got and "link has no text" not in got, got
        p = lambda n: os.path.join(tmp, n)
        Image.new("RGB", (400, 400), "red").save(p("ok.png"))      # exactly 2x: allowed
        Image.new("RGB", (401, 100), "red").save(p("big.png"))
        Image.new("RGB", (300, 100), "red").save(p("big.jpg"))
        assert wa.jpeg_png_size(p("big.png")) == (401, 100) and wa.jpeg_png_size(p("big.jpg")) == (300, 100)
        for n, h in (("good.html", GOOD), ("bad.html", BAD)):
            open(p(n), "w", encoding="utf-8").write(h)
        g, b = wa.audit(p("good.html")), wa.audit(p("bad.html"))
        total = os.path.getsize(p("ok.png")) + len(GOOD.encode())
        assert g["weight_kb"] == round(total / 1024) and g["images"] == 1 and g["largest"][0] == "ok.png", g
    assert {l for l, _ in g["findings"]} == {"ok"} and "21.00:1" in g["findings"][0][1], g["findings"]
    fails = " | ".join(m for l, m in b["findings"] if l == "fail")
    warns = " | ".join(m for l, m in b["findings"] if l == "warn")
    for want in ("no lang", "no <title>", "viewport", "2 <h1>", "h1 to h3", "1 of 2 images have no alt", "link has no text", "4.48:1"):
        assert want in fails, (want, fails)
    for want in ("1 images lack width/height", "2 images are over 2x", "click here"):
        assert want in warns, (want, warns)


if __name__ == "__main__":
    run()
    print("WEB_AUDIT SELFTEST PASS")
