#!/usr/bin/env python3
"""Known-answer test for backdrops.py, with a throwaway brand.json (black, white, one accent) in a temp folder.

Proves: the pack is rendered at the listed pixel sizes with the brand's ground colour and the accent band on the left (on the
right for rtl), each with a guide twin and a sheet; an accent that is invisible on a ground drops that mode and says so; an
accent with no readable ink gets no accent mode.
Does not prove: type layout, safe-zone figures against the platforms, or how it looks.
Run: python test_backdrops.py
"""
import json, os, subprocess, sys, tempfile
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.normpath(os.path.join(HERE, "..", "..", "nazar-core", "engine", "fonts"))


def brand(d, base="#000000", light="#FFFFFF", accent="#E8572A"):
    os.makedirs(d)
    cols = {"base": base, "light": light, "secondary": "#A39C90", "secondary_dark": "#6B655B", "accent": accent}
    open(os.path.join(d, "mark.svg"), "w").write(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 10 10"><rect width="10" height="10" fill="#888888"/></svg>')
    b = {"name": "Testco", "page": {"w": 1920, "h": 1080, "margin": 120}, "colours": {k: {"hex": v} for k, v in cols.items()},
         "fonts_dir": FONTS, "fonts": {"text": "SpaceGrotesk-Regular.ttf", "label": "SpaceMono-Regular.ttf"},
         "logos": {"mark": "mark.svg"}}
    json.dump(b, open(os.path.join(d, "brand.json"), "w"))
    return dict(os.environ, NAZAR_BRAND=os.path.join(d, "brand.json"), PYTHONUTF8="1", PYTHONDONTWRITEBYTECODE="1")


def py(env, *args, cwd):
    r = subprocess.run([sys.executable, *args], env=env, cwd=cwd, capture_output=True, text=True, encoding="utf-8")
    assert r.returncode == 0, r.stderr[-800:]
    return r.stdout


def modes(env, cwd):
    return json.loads(py(env, "-c", f"import sys,json;sys.path.insert(0,{HERE!r});import backdrops as b;print(json.dumps(list(b.modes())))", cwd=cwd))


def run():
    try:
        import cairosvg, uharfbuzz, fontTools  # noqa: F401
    except (ImportError, OSError) as e:
        print(f"skipped: rendering libraries missing ({e.__class__.__name__})")
        return
    from PIL import Image
    with tempfile.TemporaryDirectory() as tmp:
        env = brand(os.path.join(tmp, "a"))
        assert modes(env, tmp) == ["dark", "light", "accent"]
        for rtl in (False, True):
            out = os.path.join(tmp, f"out{int(rtl)}")
            cfg = os.path.join(tmp, "cfg.json")
            json.dump({"out": out, "formats": ["feed_4x5", "x_post"], "roles": ["single"], "handle": "@testco", "rtl": rtl}, open(cfg, "w"))
            log = py(env, os.path.join(HERE, "backdrops.py"), cfg, cwd=tmp)
            assert "4 backdrops" in log, log
            for fmt, size in (("feed4x5", (1080, 1350)), ("xpost", (1600, 900))):
                for mode, ground in (("dark", (0, 0, 0)), ("light", (255, 255, 255))):
                    stem = os.path.join(out, f"testco_{fmt}_single_{mode}")
                    im = Image.open(stem + ".png").convert("RGB")
                    assert im.size == size, im.size
                    band, plain = (size[0] - 3, 2) if rtl else (2, size[0] - 3)
                    y = size[1] // 2
                    assert im.getpixel((band, y)) == (232, 87, 42), (stem, im.getpixel((band, y)))
                    assert im.getpixel((plain, y)) == ground, (stem, im.getpixel((plain, y)))
                    assert Image.open(stem + "_guide.png").convert("RGB").tobytes() != im.tobytes()
            assert os.path.exists(os.path.join(out, "sheet.png"))

        # FAIL case: a peach accent on a white ground cannot be seen (under 2:1)
        env = brand(os.path.join(tmp, "b"), accent="#FFE0CC")
        assert "light" not in modes(env, tmp)
        cfg = os.path.join(tmp, "cfg_b.json")
        json.dump({"out": os.path.join(tmp, "outb"), "formats": ["x_post"]}, open(cfg, "w"))
        log = py(env, os.path.join(HERE, "backdrops.py"), cfg, cwd=tmp)
        assert "mode 'light' skipped" in log and "1 backdrops" in log, log
        # mid greys: neither ground colour reads at 4.5:1 on the accent, so no accent mode
        env = brand(os.path.join(tmp, "c"), base="#333333", light="#CCCCCC", accent="#808080")
        assert "accent" not in modes(env, tmp)


if __name__ == "__main__":
    run()
    print("BACKDROPS SELFTEST PASS")
