#!/usr/bin/env python3
"""series: a collection that fills one slot at a time (daily or weekly series, advent grids, specimen walls, shelves),
rendered whole every time and cut into seamless strips for a platform.

The container art (shelf, rack, cabinet, wall) is ONE background SVG drawn by the project; the engine only knows slots.
Pieces are transparent SVGs (ink.Sheet(paper=None) or style_lock sheet(transparent=True)), placed bottom-centre in
their slot so every object stands on the same baseline.

    python series.py init state.json --size 600 900 --grid 16 24 --slot 34 34 --origin 12 40 --gutter 2 2 \
                      --sections 8 4 2 --count 365 [--background shelf.svg]
    python series.py add state.json 14 pieces/014.svg      # fill slot 14 (1-based); refuses to overwrite a filled slot
    python series.py render state.json out/shelf --px 2800 [--labels "{n:03d}"]
    python series.py strips out/shelf.png --at 0.25 0.5 0.75 --profile behance    # or --rows 4 (equal cuts)
    python series.py --selftest
Profiles: behance (2800 px wide, under 32 MP and 10 MB per image; the project's spacing must be set to 0 by hand).
Never deletes; every write goes to a new file or a new slot.
"""
import json, math, os, re, sys

PROFILES = {"behance": {"width": 2800, "max_px": 32_000_000, "max_mb": 10.0}}


# ---------------------------------------------------------------- layout
def grid_slots(cols, rows, slot_w, slot_h, origin=(0, 0), gutter=(0, 0), sections=None, count=None):
    """Slot rects [x, y, w, h], in reading order. sections=(sec_cols, sec_rows, sec_across) orders the slots section
    by section (e.g. a month block of 8 x 4, two blocks across), so slot n+1 sits next to slot n inside its block."""
    ox, oy = origin; gx, gy = gutter
    cell = lambda c, r: [ox + c * (slot_w + gx), oy + r * (slot_h + gy), slot_w, slot_h]
    out = []
    if sections:
        sc, sr, across = sections
        n_sec = math.ceil(cols / sc) * math.ceil(rows / sr)
        for k in range(n_sec):
            bc, br = (k % across) * sc, (k // across) * sr
            for r in range(sr):
                for c in range(sc):
                    if bc + c < cols and br + r < rows: out.append(cell(bc + c, br + r))
    else:
        out = [cell(c, r) for r in range(rows) for c in range(cols)]
    return out[:count] if count else out


# ---------------------------------------------------------------- svg composition
def _inner(svg):
    m = re.search(r"<svg\b[^>]*>(.*)</svg>", svg, re.S)
    vb = re.search(r'viewBox="([^"]+)"', svg)
    if not (m and vb): raise ValueError("piece must be an <svg> with a viewBox")
    return vb.group(1), m.group(1)

def place(svg, rect, align="bottom"):
    """A piece's content as a nested <svg> fitted into rect, centred, standing on the slot's bottom edge."""
    vb, body = _inner(svg); x, y, w, h = rect
    par = {"bottom": "xMidYMax meet", "centre": "xMidYMid meet"}[align]
    return f'<svg x="{x:.3f}" y="{y:.3f}" width="{w:.3f}" height="{h:.3f}" viewBox="{vb}" preserveAspectRatio="{par}">{body}</svg>'

def compose(state, labels=None, base_dir="."):
    W, H = state["size"]
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}mm" height="{H}mm" viewBox="0 0 {W} {H}">']
    if state.get("background"):
        parts.append(place(open(os.path.join(base_dir, state["background"])).read(), [0, 0, W, H], "centre"))
    for i, rect in enumerate(state["slots"], 1):
        f = state["filled"].get(str(i))
        if f: parts.append(place(open(os.path.join(base_dir, f)).read(), rect, state.get("align", "bottom")))
        elif labels:
            x, y, w, h = rect
            parts.append(f'<text x="{x + w / 2:.3f}" y="{y + h - 1:.3f}" font-family="Space Mono, monospace" font-size="{h * 0.12:.3f}" '
                         f'text-anchor="middle" fill="{state.get("label_colour", "#9C8F7A")}">{labels.format(n=i)}</text>')
    parts.append("</svg>")
    return "".join(parts)


# ---------------------------------------------------------------- export
def render(state, out, px=2800, labels=None, base_dir="."):
    import cairosvg
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    svg = compose(state, labels, base_dir)
    open(out + ".svg", "w").write(svg)
    W, H = state["size"]
    cairosvg.svg2png(bytestring=svg.encode(), write_to=out + ".png", output_width=px, output_height=round(px * H / W))
    return out + ".png"

def cut_rows(height, at=None, rows=None):
    """Pixel row boundaries for strips: contiguous, no gap, no overlap. at = fractions (0-1) or pixel rows."""
    if rows: at = [i / rows for i in range(1, rows)]
    ys = sorted({round(a * height) if a <= 1 else int(a) for a in (at or [])})
    ys = [y for y in ys if 0 < y < height]
    return list(zip([0] + ys, ys + [height]))

def strips(png, at=None, rows=None, profile="behance"):
    from PIL import Image
    pr = PROFILES[profile]; img = Image.open(png).convert("RGB")
    if img.width != pr["width"]: img = img.resize((pr["width"], round(img.height * pr["width"] / img.width)), Image.LANCZOS)
    base = os.path.splitext(png)[0]; out = []
    for i, (y0, y1) in enumerate(cut_rows(img.height, at, rows), 1):
        if img.width * (y1 - y0) > pr["max_px"]: raise ValueError(f"strip {i} is {img.width}x{y1 - y0}: over {pr['max_px']:,} px; add a cut")
        p = f"{base}_strip{i:02d}.png"; img.crop((0, y0, img.width, y1)).save(p, optimize=True)
        mb = os.path.getsize(p) / 1e6
        if mb > pr["max_mb"]:
            p2 = p[:-4] + ".jpg"; img.crop((0, y0, img.width, y1)).save(p2, quality=92, subsampling=0); p = p2
        out.append((p, y1 - y0, round(os.path.getsize(p) / 1e6, 2)))
    return out


def _selftest():
    import tempfile
    sl = grid_slots(16, 24, 10, 10, sections=(8, 4, 2), count=365)
    assert len(sl) == 365, "count trims the grid"
    assert sl[0][:2] == [0, 0] and sl[7][:2] == [70, 0] and sl[8][:2] == [0, 10], "slot 9 wraps inside its 8x4 block"
    assert sl[32][:2] == [80, 0], "block 2 sits to the right of block 1"
    assert sl[64][:2] == [0, 40], "block 3 starts the next band"
    plain = grid_slots(3, 2, 5, 5, origin=(1, 2), gutter=(1, 1))
    assert plain[4] == [7, 8, 5, 5], "row-major with origin and gutter"
    assert cut_rows(1000, rows=4) == [(0, 250), (250, 500), (500, 750), (750, 1000)], "equal cuts"
    cuts = cut_rows(997, at=[0.3, 0.3, 0.71]); assert sum(b - a for a, b in cuts) == 997, "strips cover every row once"
    piece = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 20 40"><rect width="20" height="40"/></svg>'
    assert 'preserveAspectRatio="xMidYMax meet"' in place(piece, [5, 5, 10, 10]), "pieces stand on the slot's bottom"
    d = tempfile.mkdtemp(); open(os.path.join(d, "p.svg"), "w").write(piece)
    st = {"size": [40, 20], "slots": grid_slots(4, 2, 10, 10), "filled": {"2": "p.svg"}}
    svg = compose(st, labels="{n:03d}", base_dir=d)
    assert svg.count("<svg") == 2 and ">001<" in svg and ">002<" not in svg, "filled slot gets the piece, empty ones the label"
    print("series.py selftest: 10 checks PASS")


if __name__ == "__main__":
    a = sys.argv[1:]
    opt = lambda k, n=1, cast=float: [cast(v) for v in a[a.index(k) + 1:a.index(k) + 1 + n]] if k in a else None
    if not a or a[0] in ("-h", "--help"): print(__doc__)
    elif a[0] == "--selftest": _selftest()
    elif a[0] == "init":
        if os.path.exists(a[1]): sys.exit(f"{a[1]} exists; never overwritten")
        g, sz, s_ = opt("--grid", 2, int), opt("--size", 2), opt("--slot", 2)
        st = {"size": sz, "slots": grid_slots(g[0], g[1], s_[0], s_[1], opt("--origin", 2) or (0, 0), opt("--gutter", 2) or (0, 0),
                                               opt("--sections", 3, int), (opt("--count", 1, int) or [None])[0]),
              "filled": {}, "background": (opt("--background", 1, str) or [None])[0], "align": "bottom"}
        json.dump(st, open(a[1], "w"), indent=1); print(f"wrote {a[1]}: {len(st['slots'])} slots")
    elif a[0] == "add":
        st = json.load(open(a[1]))
        if a[2] in st["filled"]: sys.exit(f"slot {a[2]} already holds {st['filled'][a[2]]}; never overwritten")
        st["filled"][a[2]] = a[3]; json.dump(st, open(a[1], "w"), indent=1); print(f"slot {a[2]} ← {a[3]}")
    elif a[0] == "render":
        st = json.load(open(a[1])); px = (opt("--px", 1, int) or [2800])[0]
        print(render(st, a[2], px, (opt("--labels", 1, str) or [None])[0], os.path.dirname(os.path.abspath(a[1]))))
    elif a[0] == "strips":
        at = [float(v) for v in a[a.index("--at") + 1:] if not v.startswith("--")] if "--at" in a else None
        for p, h, mb in strips(a[1], at, (opt("--rows", 1, int) or [None])[0], (opt("--profile", 1, str) or ["behance"])[0]):
            print(f"{p}  {h}px tall  {mb} MB")
