#!/usr/bin/env python3
"""scroll.py - build a Behance scroll that reads as one continuous piece, not a stack of slides (numpy + Pillow only).

A Behance project is one long column: every page's bottom meets the next page's top. These are the pieces that made a
long product case study read as one scroll on a real job:

  chapter_ground(plate, W, heights)   one tall ground per chapter: the plate tiled with vertical mirrors (every tile meets
                                      its neighbour edge to edge), sliced per page, so page joints inside a chapter vanish.
                                      Change ground only at a chapter change.
  product_top(img) / opener_base(hero, need)   a chapter opener set in the hero render's own headroom: find where the
                                      product starts, and only if the headroom is short, extend the render's top edge with a
                                      per-column ground profile plus grain measured from the render (no blur band).
  edge_tone / chain / chapter_order   order inside a chapter: opener -> renders -> flats last. Renders greedily by edge
                                      tone (next top ~ previous bottom); the render before the flats is the one whose bottom
                                      matches the flat paper.
  flat_page(art, W, paper, tint)      every flat (dieline, net) on one paper recipe: paper blended with the SKU tint, the
                                      art multiplied on, trimmed to its ink. A flat made any other way reads foreign.
  justified_grid(rows, W, gutter)     family page: justified rows of WHOLE renders (equal height per row, exact width);
                                      never auto-zoom crops, they cut products.
  joints(pages) / crop100(img, out)   QA: colour jump at every page joint of the whole scroll, and 100% crops of a changed
                                      page for the reviewer (downscaled views miss collisions).
  export(pages, folder, prefix)       numbered Behance files; the previous build is moved to _rejected/, never deleted.

  python scroll.py joints <folder> [--tol 18]
  python scroll.py crop100 page.png out_dir [--tile 1400]
  python scroll.py demo out.jpg            # synthetic scroll: two chapters, opener, renders, flat, family grid
  python scroll.py --selftest

What it can't judge: whether the order tells the story, or whether a page earns its place. That is the case-study
playbook's job (references/sequence.md).
"""
import argparse
import glob
import os
import re
import shutil
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

EXTS = (".png", ".jpg", ".jpeg")


def _rgb(im):
    return im.convert("RGB") if isinstance(im, Image.Image) else Image.open(im).convert("RGB")


def _fitw(im, W):
    return im if im.width == W else im.resize((W, round(im.height * W / im.width)), Image.LANCZOS)


# ---- E1 chapter grounds -------------------------------------------------------------------------------------------
def chapter_ground(plate, W, heights):
    """Slices (one per page height) cut from one tall ground: plate, flipped plate, plate... (seamless by construction)."""
    p = _fitw(_rgb(plate), W); tot = sum(heights); tiles, k = [], 0
    while sum(t.height for t in tiles) < tot:
        tiles.append(p if k % 2 == 0 else p.transpose(Image.FLIP_TOP_BOTTOM)); k += 1
    tall = Image.new("RGB", (W, sum(t.height for t in tiles))); y = 0
    for t in tiles:
        tall.paste(t, (0, y)); y += t.height
    out, y = [], 0
    for h in heights:
        out.append(tall.crop((0, y, W, y + h))); y += h
    return out


# ---- E2 opener on the hero's headroom ----------------------------------------------------------------------------
def product_top(img, thr=14, frac=0.01):
    """First row where the render departs from its own empty top ground (> thr levels on > frac of the row)."""
    a = np.asarray(_rgb(img)).astype(np.float32); ref = np.median(a[:12], 0)
    dev = (np.abs(a - ref[None]).max(2) > thr).mean(1)
    hit = np.nonzero(dev > frac)[0]
    return int(hit[0]) if len(hit) else a.shape[0]


def extend_top(img, rows, k=401, seed=7):
    """`rows` of new ground above the render: its top-edge colour per column (box-smoothed over k px) plus grain with
    the render's own measured noise (high-pass std of its empty top). Returns the band only."""
    a = np.asarray(_rgb(img)).astype(np.float32); top = np.median(a[:12], 0); k = min(k, a.shape[1] // 2 * 2 - 1)
    pad = np.pad(top, ((k // 2, k // 2), (0, 0)), mode="edge"); cs = np.cumsum(np.vstack([np.zeros((1, 3)), pad]), 0)
    prof = (cs[k:] - cs[:-k]) / k
    t = a[:min(240, a.shape[0])]
    hp = t - np.asarray(Image.fromarray(t.astype(np.uint8)).filter(ImageFilter.GaussianBlur(3))).astype(np.float32)
    sd = max(0.6, float(hp.std())); g = np.random.default_rng(seed).normal(0, sd, (rows, a.shape[1], 1))
    return Image.fromarray(np.clip(prof[None] + g, 0, 255).astype(np.uint8))


def opener_base(hero, need, W=None):
    """The opener canvas: the hero whole, with ground added above only when its headroom < need px.
    Returns (canvas, added_rows, text_box_height). Set the number/quote/headline/body inside the top `need` px."""
    h = _rgb(hero); h = _fitw(h, W) if W else h
    add = max(0, need - product_top(h))
    if not add:
        return h, 0, need
    cv = Image.new("RGB", (h.width, h.height + add)); cv.paste(extend_top(h, add), (0, 0)); cv.paste(h, (0, add))
    return cv, add, need


# ---- E3 sequence ------------------------------------------------------------------------------------------------
def edge_tone(im, top, rows=16):
    a = np.asarray(_rgb(im)); s = a[:rows] if top else a[-rows:]
    return np.median(s.reshape(-1, 3), 0).astype(float)


def chain(prev, pages):
    """Greedy order: next = the page whose top edge is closest in tone to the current bottom. pages = [(key, img)]."""
    pages, out, cur = list(pages), [], prev
    while pages:
        j = min(range(len(pages)), key=lambda i: np.abs(edge_tone(pages[i][1], True) - edge_tone(cur, False)).sum())
        out.append(pages.pop(j)); cur = out[-1][1]
    return out


def chapter_order(opener, renders, flats, flat_paper=None):
    """opener -> renders (edge-tone chain, the last one chosen to meet the flat paper) -> flats. Items are (key, img)."""
    renders = list(renders); last = None
    if renders and flats:
        paper = np.array(flat_paper if flat_paper is not None else edge_tone(flats[0][1], True), float)
        j = min(range(len(renders)), key=lambda i: np.abs(edge_tone(renders[i][1], False) - paper).sum())
        last = renders.pop(j)
    body = chain(opener[1], renders) if renders else []
    return [opener] + body + ([last] if last else []) + list(flats)


# ---- E5 flats on one paper --------------------------------------------------------------------------------------
def flat_page(art, W, paper=(222, 214, 200), tint=None, mix=0.3, side=170, pad=150, max_h=2600, ink=238):
    """Trim the sheet to its ink, lay it as large as the width allows, multiply it onto paper x tint."""
    im = _rgb(art); g = np.asarray(im.convert("L")); ys, xs = np.nonzero(g < ink)
    if len(xs):
        m = 30; im = im.crop((max(0, xs.min() - m), max(0, ys.min() - m), min(im.width, xs.max() + m), min(im.height, ys.max() + m)))
    side = min(side, W // 8); pad = min(pad, W // 8)              # margins scale down on narrow pages
    s = (W - 2 * side) / im.width; ah = round(im.height * s)
    if ah > max_h:
        s = max_h / im.height; ah = max_h
    im = im.resize((round(im.width * s), ah), Image.LANCZOS); H = ah + 2 * pad
    pap = np.array(paper, np.float32) if tint is None else np.array(paper, np.float32) * (1 - mix) + np.array(tint, np.float32) * mix
    cv = np.zeros((H, W, 3), np.float32) + pap; x = (W - im.width) // 2
    cv[pad:pad + ah, x:x + im.width] *= np.asarray(im).astype(np.float32) / 255
    return Image.fromarray(np.clip(cv, 0, 255).astype(np.uint8))


# ---- E4 family grid ---------------------------------------------------------------------------------------------
def justified_grid(rows, W, gutter=18, bg=(14, 12, 11), crop_bottom=0):
    """rows = [[img, ...], ...]. Each row's height is solved so the whole images fill W exactly (no crop but an optional
    baked caption strip of crop_bottom px per 1500 px of height)."""
    out = []
    for r in rows:
        ims = [_rgb(i) for i in r]
        if crop_bottom:
            ims = [i.crop((0, 0, i.width, i.height - crop_bottom * i.height // 1500)) for i in ims]
        h = (W - gutter * (len(ims) - 1)) / sum(i.width / i.height for i in ims)
        row = Image.new("RGB", (W, round(h)), bg); x = 0
        for k, i in enumerate(ims):
            w = W - x if k == len(ims) - 1 else round(i.width * h / i.height)
            row.paste(i.resize((w, round(h)), Image.LANCZOS), (x, 0)); x += w + gutter
        out.append(row)
    cv = Image.new("RGB", (W, sum(o.height for o in out) + gutter * (len(out) - 1)), bg); y = 0
    for o in out:
        cv.paste(o, (0, y)); y += o.height + gutter
    return cv


# ---- E6 QA over the whole scroll --------------------------------------------------------------------------------
def joints(pages, tol=18, rows=8):
    """[(i, delta, flagged)] colour jump between page i's bottom and page i+1's top, for the whole stacked scroll.
    A jump is fine at a chapter change; inside a chapter it shows as a seam."""
    out = []
    for i, (a, b) in enumerate(zip(pages, pages[1:])):
        d = float(np.abs(edge_tone(a, False, rows) - edge_tone(b, True, rows)).max()); out.append((i, round(d, 1), d > tol))
    return out


def crop100(img, out_dir, tile=1400, name=None):
    """Write 100% tiles of a page (no scaling) so a reviewer sees what the viewer sees at full size."""
    im = _rgb(img); os.makedirs(out_dir, exist_ok=True); base = name or (os.path.splitext(os.path.basename(img))[0] if isinstance(img, str) else "page")
    paths = []
    for y in range(0, im.height, tile):
        for x in range(0, im.width, tile):
            p = os.path.join(out_dir, f"{base}_y{y:05d}_x{x:05d}.png"); im.crop((x, y, min(x + tile, im.width), min(y + tile, im.height))).save(p); paths.append(p)
    return paths


def export(pages, folder, prefix):
    """Write pages as NN_<prefix>-<key>.png; files already there are moved to folder/_rejected/ first (never deleted)."""
    os.makedirs(folder, exist_ok=True); rej = os.path.join(folder, "_rejected"); old = [f for f in os.listdir(folder) if f.lower().endswith(EXTS)]
    if old:
        os.makedirs(rej, exist_ok=True)
        for f in old:
            dst = os.path.join(rej, f)
            while os.path.exists(dst):
                dst = dst[:-4] + "_old" + dst[-4:]
            shutil.move(os.path.join(folder, f), dst)
    out = []
    for n, (key, im) in enumerate(pages, 1):
        p = os.path.join(folder, f"{n:02d}_{prefix}-{key}.png"); _rgb(im).save(p, compress_level=3); out.append(p)
    return out


# ---- synthetic stand-ins (no brands) ----------------------------------------------------------------------------
def _plate(W=600, H=500, base=(24, 21, 19), seed=1):
    r = np.random.default_rng(seed); y = np.linspace(0, 1, H)[:, None, None]
    a = np.zeros((H, W, 3)) + np.array(base) * (0.8 + 0.4 * y) + r.normal(0, 3, (H, W, 1))
    a += 18 * np.sin(np.linspace(0, 3, W))[None, :, None] * y
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def _render(W=600, H=700, ground=(20, 18, 17), prod=(200, 168, 98), top=0.45, seed=2):
    a = np.zeros((H, W, 3)) + ground + np.random.default_rng(seed).normal(0, 2.5, (H, W, 1))
    a[int(H * top):int(H * 0.92), int(W * 0.35):int(W * 0.65)] = prod
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def _flat(W=800, H=500):
    im = Image.new("RGB", (W, H), "white"); d = ImageDraw.Draw(im)
    d.rectangle((120, 80, 680, 420), outline=(30, 30, 30), width=4); d.line((400, 80, 400, 420), fill=(200, 40, 30), width=3)
    return im


def demo(out, W=900):
    ch1 = chapter_ground(_plate(base=(26, 22, 20)), W, [500, 420])
    hero = _render(seed=3, top=0.2); op, add, _ = opener_base(hero, 380, W)
    rs = [("r1", _render(seed=4, ground=(18, 17, 16))), ("r2", _render(seed=5, ground=(60, 52, 44)))]
    fl = [("flat", flat_page(_flat(), W, tint=(56, 56, 56)))]
    seq = [("ground-a", ch1[0]), ("ground-b", ch1[1])] + chapter_order(("opener", op), rs, fl)
    fam = justified_grid([[_render(seed=6), _render(W=900, H=600, seed=7), _render(seed=8)]], W)
    pages = [im for _, im in seq] + [fam]
    cv = Image.new("RGB", (W, sum(p.height for p in pages))); y = 0
    for p in pages:
        cv.paste(_fitw(p, W), (0, y)); y += _fitw(p, W).height
    cv.thumbnail((W // 2, 100000)); cv.save(out, quality=88); return out


def selftest():
    import tempfile
    errs = []
    def check(name, cond, info=""):
        print(("ok   " if cond else "FAIL ") + name + (f"  ({info})" if info is not None and str(info) != "" else "")); errs.extend([] if cond else [name])
    sl = chapter_ground(_plate(), 600, [300, 450, 700])
    check("slices have the asked heights", [s.height for s in sl] == [300, 450, 700])
    j = joints(sl, tol=3); check("joints inside one chapter ground are seamless", not any(f for _, _, f in j), j)
    h = _render(top=0.45); pt = product_top(h); check("product top found at 45%", abs(pt - 315) <= 2, pt)
    cv, add, _ = opener_base(h, 500); check("headroom 315 < 500: adds 185 rows", add == 185 and cv.height == h.height + 185, add)
    _, add2, _ = opener_base(h, 200); check("enough headroom: adds nothing", add2 == 0)
    band = np.asarray(cv)[:185].astype(float); top = np.asarray(h)[:12].astype(float)
    check("extension matches the render's ground and grain", abs(band.mean() - top.mean()) < 2 and 1.0 < band.std() < 5, (round(band.mean(), 1), round(band.std(), 2)))
    dark, mid, light = _render(ground=(15, 15, 15)), _render(ground=(90, 90, 90)), _render(ground=(200, 200, 200))
    fl = flat_page(_flat(), 600, tint=(56, 56, 56))
    order = [k for k, _ in chapter_order(("op", dark), [("light", light), ("mid", mid), ("dark2", _render(ground=(18, 18, 18)))], [("flat", fl)])]
    check("opener first, flat last, dark chain, the render meeting the paper sits before the flat", order == ["op", "dark2", "mid", "light", "flat"], order)
    paper = np.asarray(fl)[5, 5].astype(float); exp = np.array((222, 214, 200)) * 0.7 + np.array((56, 56, 56)) * 0.3
    check("flat paper = paper x tint recipe", np.abs(paper - exp).max() <= 1, paper.tolist())
    check("a narrow flat page keeps its art (margins scale)", flat_page(_flat(), 260).width == 260)
    g = justified_grid([[_render(), _render(W=900, H=600)], [_render()]], 1200)
    check("justified rows fill the width exactly", g.width == 1200)
    tmp = tempfile.mkdtemp(); ps = crop100(g, tmp, tile=500, name="g"); check("crop100 writes unscaled tiles", Image.open(ps[0]).size == (500, 500) and len(ps) == 3 * ((g.height + 499) // 500))
    ex = os.path.join(tmp, "be"); export([("a", dark), ("b", mid)], ex, "CS"); export([("a", light)], ex, "CS")
    check("re-export moves the old build to _rejected", sorted(os.listdir(os.path.join(ex, "_rejected"))) == ["01_CS-a.png", "02_CS-b.png"]
          and [f for f in os.listdir(ex) if f.endswith(".png")] == ["01_CS-a.png"])
    print("SELFTEST", "PASS" if not errs else f"FAIL {errs}"); return errs


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0]); ap.add_argument("--selftest", action="store_true")
    sp = ap.add_subparsers(dest="cmd")
    a1 = sp.add_parser("joints"); a1.add_argument("folder"); a1.add_argument("--tol", type=float, default=18)
    a2 = sp.add_parser("crop100"); a2.add_argument("page"); a2.add_argument("out"); a2.add_argument("--tile", type=int, default=1400)
    a3 = sp.add_parser("demo"); a3.add_argument("out")
    a = ap.parse_args(argv)
    if a.selftest:
        sys.exit(1 if selftest() else 0)
    if a.cmd == "joints":
        fs = sorted(f for f in glob.glob(os.path.join(a.folder, "*")) if f.lower().endswith(EXTS) and re.match(r"\d+_", os.path.basename(f)))
        bad = 0
        for i, d, f in joints(fs, a.tol):
            bad += f; print(f"{os.path.basename(fs[i])[:3]}|{os.path.basename(fs[i + 1])[:3]}  delta {d:6.1f}{'  JUMP (ok only at a chapter change)' if f else ''}")
        print(f"{bad} joint(s) over {a.tol}"); return
    if a.cmd == "crop100":
        print("\n".join(crop100(a.page, a.out, a.tile))); return
    if a.cmd == "demo":
        print(demo(a.out)); return
    ap.print_help()


if __name__ == "__main__":
    main()
