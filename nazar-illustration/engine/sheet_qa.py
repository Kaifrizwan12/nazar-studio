#!/usr/bin/env python3
"""sheet_qa.py: QA for a growing object-series sheet (a shelf/container filled day by day), run on EVERY daily render.

Measures what can be measured, then writes the eye-check sheet + checklist the reviewer (Claude's own eyes, then the
owner) fills in. P1 = blocks the post, P2 = fix before posting, P3 = note.

    python sheet_qa.py out/base            # needs base.svg, base_final.png (or base.png), base_layout.json
                       [--day N]           # the new day (1-based) to crop at 100 %; default = the last one

Machine checks
  font        no <text> in the SVG (system fonts break the hand-drawn look; letter with strokes)       P2
  palette     share of pixels far from the locked palette (off-palette colour creeping in)            P2 > 3 %
  fill        object box / cubby area, per day (too empty reads as a template, too full as cramped)   P3 < .30 or > 1.05
  poke        object above its cubby top (allowed a little: breaks the grid on purpose)              P3 > 18 %
  clash       neighbouring cubbies whose dominant object colour is the same                          P3
  balance     visual weight left vs right half and top vs bottom (ink + saturated area)              P3 > 18 %
  panels      Behance cut lines that slice through an object (P3 with zero-gap panels; P2 if gaps)    P3
  repeat      same object family on consecutive days in neighbouring cubbies                         P3
The palette is read from the layout JSON ("palette": [...]); without one a default pop palette is used.
Cannot: tell whether a drawing reads, is funny or looks human: that is what the eye checks are for.
Eye checks (the qa sheet; answer each PASS/FAIL in the report): see EYE below.
"""
import json, os, re, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps

PALETTE = ["#FEF7E6", "#DAFFDE", "#9CD1FC", "#FEC5D4", "#FE8A76", "#84B291", "#FDE8BA", "#899DB6", "#B57B71",
           "#2D1D1B", "#FFFFFF", "#F6C85F", "#5C94B5", "#B9A3E3", "#C2455A", "#5E9E7E", "#8A6A55", "#F2C9A0",
           "#4A2E26", "#FFE3EA", "#E3F1FF"]

EYE = [
    "READ  The new object reads as what it is in 1 second at phone size (squint view).",
    "TWIST There is one gag (face, pose, scale joke, stowaway) and it is visible, not buried.",
    "AFTER There is one after-state trace (stain, crumbs, steam, drips, cable, sweat): the day happened.",
    "HAND  Hands are one silhouette with split lines; a held thing sits between palm and fingers.",
    "LINE  One even warm-black line everywhere; no thin/thick mismatch between today and earlier days.",
    "SHAPE Lumpy, not ruler-straight; no blob that reads as a different object (cookie vs cheese).",
    "COLOUR Max ~4 colours on the object; it does not melt into its cubby colour.",
    "SHEET The whole sheet still balances; today's cubby does not shout louder than day 1.",
    "BREAK At least one thing crosses a boundary somewhere on the sheet (poke, cable, stowaway).",
    "AI    Nothing looks generated: no mush, no symmetric template, no stock clip-art pose.",
]


def hexrgb(h): h = h.lstrip("#"); return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)])


def load(base):
    png = base + "_final.png" if os.path.exists(base + "_final.png") else base + ".png"
    img = Image.open(png).convert("RGB")
    lay = json.load(open(base + "_layout.json"))
    svg = open(base + ".svg").read() if os.path.exists(base + ".svg") else ""
    return img, lay, svg, png


def dominant(arr, bg=None):
    """Most common saturated colour in a crop (ignores paper, ink, near-greys and the cubby's own background)."""
    a = arr.reshape(-1, 3).astype(int)
    sat = a.max(1) - a.min(1)
    keep = (sat > 40) & (a.sum(1) > 200)
    if bg is not None: keep &= np.abs(a - np.asarray(bg)).sum(1) > 45
    a = a[keep]
    if len(a) == 0: return None
    q = (a // 32) * 32 + 16
    vals, counts = np.unique(q, axis=0, return_counts=True)
    return tuple(int(v) for v in vals[counts.argmax()])


def run(base, day=None):
    img, lay, svg, png = load(base)
    W, H = lay["W"], lay["H"]; px = img.width / W
    A = np.asarray(img).astype(int)
    cubs, objs = lay["cubbies"], lay["objects"]
    names = lay.get("names", [None] * len(objs))
    n = len(objs); day = day or n
    F = []                                                                 # (level, check, message)

    if "<text" in svg: F.append(("P2", "font", f"{svg.count('<text')} system-font text element(s): letter with strokes"))

    pal = np.array([hexrgb(h) for h in lay.get("palette") or PALETTE])
    small = np.asarray(img.resize((img.width // 4, img.height // 4))).reshape(-1, 3).astype(int)
    d = np.min(np.abs(small[:, None, :] - pal[None]).sum(2), 1)
    off = (d > 90).mean()
    F.append(("P2" if off > 0.03 else "ok", "palette", f"{off:.1%} of pixels off-palette (grain and anti-aliasing included)"))

    doms = []
    for i, (cb, ob) in enumerate(zip(cubs, objs)):
        ca = (cb[2] - cb[0]) * (cb[3] - cb[1]); oa = max(0, ob[2] - ob[0]) * max(0, ob[3] - ob[1])
        r = oa / ca
        if r < 0.30 or r > 1.05: F.append(("P3", "fill", f"day {i + 1:02d}: object fills {r:.0%} of its cubby"))
        pk = (cb[1] - ob[1]) / (cb[3] - cb[1])
        if pk > 0.18: F.append(("P3", "poke", f"day {i + 1:02d}: pokes {pk:.0%} over the cubby top"))
        x0, y0, x1, y1 = [int(v * px) for v in (max(ob[0], cb[0]), max(ob[1], cb[1]), min(ob[2], cb[2]), min(ob[3], cb[3]))]
        bx, by = int((cb[0] + 3) * px), int((cb[1] + 3) * px)
        bg = np.median(A[by:by + 6, bx:bx + 6].reshape(-1, 3), 0)
        doms.append(dominant(A[y0:y1, x0:x1], bg) if x1 > x0 and y1 > y0 else None)
    for i in range(len(cubs)):
        for j in range(i + 1, len(cubs)):
            a, b = cubs[i], cubs[j]
            touch = (abs(a[2] - b[0]) < 8 or abs(b[2] - a[0]) < 8) and not (a[3] < b[1] or b[3] < a[1]) or \
                    (abs(a[3] - b[1]) < 8 or abs(b[3] - a[1]) < 8) and not (a[2] < b[0] or b[2] < a[0])
            if touch and doms[i] is not None and doms[i] == doms[j]:
                F.append(("P3", "clash", f"days {i + 1:02d} and {j + 1:02d} share their main colour {doms[i]}"))
            if touch and names[i] and names[i] == names[j] and abs(i - j) == 1:
                F.append(("P3", "repeat", f"days {i + 1:02d}/{j + 1:02d} are the same family ({names[i]}) side by side"))

    g = A.mean(2); sat = A.max(2) - A.min(2)
    wgt = (255 - g) / 255 * 0.6 + sat / 255 * 0.4
    hw, hh = wgt.shape[1] // 2, wgt.shape[0] // 2
    lr = abs(wgt[:, :hw].sum() - wgt[:, hw:].sum()) / wgt.sum(); tb = abs(wgt[:hh].sum() - wgt[hh:].sum()) / wgt.sum()
    F.append(("P3" if max(lr, tb) > 0.18 else "ok", "balance", f"left/right off by {lr:.0%}, top/bottom by {tb:.0%}"))

    cuts = lay.get("panel_cuts") or [H * k / 3 for k in (1, 2)]
    for y in cuts:
        hit = [i + 1 for i, ob in enumerate(objs) if ob[1] < y < ob[3]]
        if hit: F.append(("P3", "panels", f"panel cut at y={y:.0f} mm slices day(s) {hit}: move the cut to a lip"))

    # the QA sheet: full (fit), squint greyscale, phone width, and today's cubby at 100 %
    cb = cubs[day - 1]
    m = 6
    crop = img.crop(tuple(int(v * px) for v in (cb[0] - m, cb[1] - m * 2, cb[2] + m, cb[3] + m)))
    full = img.copy(); full.thumbnail((1600, 1600))
    squint = ImageOps.grayscale(img.filter(ImageFilter.GaussianBlur(img.width / 300))).convert("RGB"); squint.thumbnail((800, 800))
    phone = img.copy(); phone.thumbnail((360, 360))
    cw = max(full.width, squint.width + phone.width + 20)
    sheet = Image.new("RGB", (cw + crop.width + 40, max(full.height + squint.height + 40, crop.height + 20)), "#EEEEEE")
    sheet.paste(full, (0, 0)); sheet.paste(squint, (0, full.height + 20)); sheet.paste(phone, (squint.width + 20, full.height + 20))
    sheet.paste(crop, (cw + 30, 0))
    dr = ImageDraw.Draw(sheet)
    dr.text((cw + 34, crop.height + 4), f"day {day:02d} at 100%", fill="#000")
    qa_png = base + "_qa.jpg"; sheet.save(qa_png, quality=90)

    rep = [f"# Sheet QA: {os.path.basename(base)} (day {day:02d})", "", f"Image: {png}", f"QA sheet: {qa_png}", "",
           "## Machine checks", ""]
    for lv, ck, msg in F: rep.append(f"- **{lv}** `{ck}` {msg}")
    rep += ["", "## Eye checks (fill PASS/FAIL + one line why; P1 if it fails READ, HAND or AI)", ""]
    rep += [f"- [ ] {e}" for e in EYE]
    rep += ["", "## Verdict", "", "- [ ] post  - [ ] fix (list)  - [ ] owner to decide"]
    open(base + "_qa.md", "w").write("\n".join(rep))
    return F, qa_png


def _selftest():
    import tempfile
    d = tempfile.mkdtemp(); base = os.path.join(d, "t")
    im = Image.new("RGB", (200, 100), "#FEF7E6"); dr = ImageDraw.Draw(im)
    dr.rectangle((10, 10, 40, 40), fill="#FE8A76"); dr.rectangle((60, 10, 90, 40), fill="#FE8A76")   # clash
    dr.rectangle((120, 20, 125, 25), fill="#00FF00")
    im.save(base + ".png")
    open(base + ".svg", "w").write('<svg><text x="1">hi</text></svg>')
    json.dump({"W": 200, "H": 100, "cubbies": [[5, 5, 45, 45], [50, 5, 95, 45]], "objects": [[10, 10, 40, 40], [60, 10, 90, 40]],
               "panel_cuts": [30]}, open(base + "_layout.json", "w"))
    F, _ = run(base)
    got = {ck for lv, ck, _ in F if lv != "ok"}
    ok = [("font caught", "font" in got), ("clash caught", "clash" in got), ("panel cut caught", "panels" in got),
          ("report written", os.path.exists(base + "_qa.md")), ("qa sheet written", os.path.exists(base + "_qa.jpg"))]
    lay = json.load(open(base + "_layout.json")); lay["palette"] = ["#000000"]; json.dump(lay, open(base + "_layout.json", "w"))
    ok.append(("project palette used", any(lv == "P2" and ck == "palette" for lv, ck, _ in run(base)[0])))
    for k, v in ok: print(("PASS " if v else "FAIL ") + k)
    assert all(v for _, v in ok); print(f"sheet_qa selftest: {len(ok)}/{len(ok)}")


if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] == "--selftest": _selftest(); sys.exit()
    day = int(sys.argv[sys.argv.index("--day") + 1]) if "--day" in sys.argv else None
    F, q = run(sys.argv[1], day)
    for lv, ck, msg in F: print(f"{lv:3} {ck:8} {msg}")
    print("sheet:", q)
