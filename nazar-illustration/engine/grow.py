#!/usr/bin/env python3
"""grow.py: publish a page that grows (one entry a day or week) as stable panels, without ever losing a finished day.

    python grow.py page.png root 2027-01-05 --cuts 1200,5400 [--redo] [--watch 0]
--cuts: panel boundaries in px (top | growing middle | bottom). Writes root/daily/<date>/ (page + panels) and
root/live_now/ (what is published now), and says which panels changed, i.e. the only ones to re-upload.
Everything is built in a working folder first; a date that exists is kept as <date>_v1, _v2 (--redo).
--watch N: panel number (1 = top) that must NOT change; warns if it did. Limits checked: 2800 px wide, 10 MB, 32 MP.
Cannot: upload anything, or see whether a seam shows on the platform (check that on a phone)."""
import datetime, os, shutil, sys
from PIL import Image, ImageChops
Image.MAX_IMAGE_PIXELS = None
WIDTH, MB, MP = 2800, 10, 32e6


def publish(page, root, date, cuts, redo=False, width=WIDTH):
    datetime.date.fromisoformat(date)
    im = Image.open(page).convert("RGB"); edges = [0, *sorted(cuts), im.height]
    if any(b <= a for a, b in zip(edges, edges[1:])): raise SystemExit(f"cuts must lie inside the page height {im.height}")
    day = os.path.join(root, "daily", date); now = os.path.join(root, "live_now"); work = os.path.join(root, "daily", ".making_" + date)
    if os.path.exists(day) and not redo: raise SystemExit(f"{day} exists. --redo keeps it as a version and makes a new one.")
    shutil.rmtree(work, ignore_errors=True); os.makedirs(work); im.save(os.path.join(work, "page.png"))
    names, changed, problems = [], [], []
    for i, (a, b) in enumerate(zip(edges, edges[1:]), 1):
        n = f"panel_{i}.jpg"; p = os.path.join(work, n); part = im.crop((0, a, im.width, b)); part.save(p, quality=92, subsampling=0); names.append(n)
        if part.width != width or os.path.getsize(p) > MB * 1e6 or part.width * part.height > MP: problems.append(n)
        old = os.path.join(now, n)
        if not os.path.exists(old) or Image.open(old).size != part.size or ImageChops.difference(Image.open(old).convert("RGB"), Image.open(p).convert("RGB")).getbbox(): changed.append(n)
    if problems:
        shutil.rmtree(work); raise SystemExit(f"outside the limits ({width} px wide, {MB} MB, {MP / 1e6:.0f} MP): {problems}. Nothing was changed.")
    if os.path.exists(day):
        v = 1
        while os.path.exists(f"{day}_v{v}"): v += 1
        os.rename(day, f"{day}_v{v}")
    os.rename(work, day); os.makedirs(now, exist_ok=True)
    for n in names: shutil.copy(os.path.join(day, n), now)
    return changed


def _selftest():
    import tempfile
    from PIL import ImageDraw
    r = tempfile.mkdtemp(); src = os.path.join(r, "p.png")
    def page(mark):
        im = Image.new("RGB", (2800, 900), "#FEF7E6"); ImageDraw.Draw(im).rectangle((100, 400, 100 + mark, 500), fill="#000000"); im.save(src)
    page(100); assert publish(src, r, "2027-01-01", [300, 600]) == ["panel_1.jpg", "panel_2.jpg", "panel_3.jpg"]
    page(400); assert publish(src, r, "2027-01-02", [300, 600]) == ["panel_2.jpg"], "only the growing panel changed"
    try: publish(src, r, "2027-01-02", [300, 600]); raise AssertionError("overwrote a finished day")
    except SystemExit: pass
    publish(src, r, "2027-01-02", [300, 600], redo=True); assert os.path.isdir(os.path.join(r, "daily", "2027-01-02_v1"))
    Image.new("RGB", (100, 900)).save(src)
    try: publish(src, r, "2027-01-03", [300, 600]); raise AssertionError("accepted a narrow page")
    except SystemExit: assert not os.path.exists(os.path.join(r, "daily", "2027-01-03"))
    print("grow selftest: 5 checks PASS")


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a or a[0] == "--selftest": _selftest(); sys.exit()
    ch = publish(a[0], a[1], a[2], [int(x) for x in a[a.index("--cuts") + 1].split(",")], "--redo" in a)
    print("re-upload only:", ", ".join(ch) or "nothing changed")
    if "--watch" in a and f"panel_{int(a[a.index('--watch') + 1])}.jpg" in ch: print("WARNING: a panel that should stay fixed changed")
