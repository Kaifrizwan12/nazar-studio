#!/usr/bin/env python3
"""Known-answer test for base_fold.py, which needs a project's `art` module: a stand-in is written to a temp folder.

Proves: the diagram is 2400 x 1350 and view 3 shows the gusset strip of the print art (magenta here, between a green front and
a blue back), so the crop is taken from the right place; an unknown SKU stops the script.
Does not prove: the drawing itself, its type or a real project's art module.
Run: python test_base_fold.py
"""
import os, subprocess, sys, tempfile
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))

STUB = '''import os
HERE = os.path.dirname(os.path.abspath(__file__))
W, HP, G, SS = 100, 150, 60, 1
T = {"skus": [{"id": "demo", "tint": "#CC8844"}]}
class _F:
    def cap(self, s, w): return 70.0
    def path(self, *a, **k): return "", 0
FONT = _F()
'''


def run():
    try:
        import cairosvg  # noqa: F401
    except (ImportError, OSError) as e:
        print(f"skipped: CairoSVG missing ({e.__class__.__name__})")
        return
    from PIL import Image
    with tempfile.TemporaryDirectory() as tmp:
        open(os.path.join(tmp, "art.py"), "w").write(STUB)
        os.makedirs(os.path.join(tmp, "out"))
        flat = Image.new("RGB", (106, 366), (0, 200, 0))             # 1 px per mm: (W + 6) x (2 HP + G + 6)
        flat.paste((255, 0, 255), (0, 153, 106, 213))                # the gusset
        flat.paste((0, 0, 255), (0, 213, 106, 366))
        flat.save(os.path.join(tmp, "out", "demo_print-art.png"))
        code = (f"import sys,runpy; sys.path[:0]=[{tmp!r},{HERE!r}]; sys.argv=['base_fold.py',sys.argv[1]]; "
                f"runpy.run_path({os.path.join(HERE, 'base_fold.py')!r}, run_name='__main__')")
        go = lambda sku: subprocess.run([sys.executable, "-B", "-c", code, sku], cwd=tmp, capture_output=True, text=True)
        r = go("demo")
        assert r.returncode == 0, r.stderr[-800:]
        im = Image.open(os.path.join(tmp, "out", "demo_base-fold.png")).convert("RGB")
        assert im.size == (2400, 1350)
        for xy in ((1870, 680), (1870, 540)):                         # inside the eye-shaped foot, both halves
            assert im.getpixel(xy) == (255, 0, 255), (xy, im.getpixel(xy))
        assert go("nope").returncode != 0


if __name__ == "__main__":
    run()
    print("BASE_FOLD SELFTEST PASS")
