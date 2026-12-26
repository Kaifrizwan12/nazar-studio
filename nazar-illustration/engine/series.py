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
Free placement (packed shelves, like a real one): instead of a fixed slot, a filled entry can be a pose
    {"file": "pieces/014.svg", "row": 0, "x": 120, "rot": -12, "scale": 1.1, "z": 3, "dy": 0, "pivot": "bottom"}
on a shelf row ("rows": [{"y": baseline_mm, "x0": .., "x1": ..}]). x is the bottom-centre on the plank; "lie": "right"|"left" lays it on its side
on the plank (footprint centred on x); rot tilts it about the pivot (bottom | bottom-left | bottom-right: lean on a neighbour); z orders overlaps (higher = in front); dy lifts it
(lying on top of another piece). `autopack` fills in x for poses without one, shoulder to shoulder (negative gap = overlap).
    python series.py pose state.json 14 pieces/014.svg --row 0 --rot -12 --z 3      # x from autopack when omitted
Pieces need a tight viewBox (the object fills its sheet's width and stands on its bottom edge).
Repeats that GROW instead of duplicating (one object carries every day it happened):
    "grows": {"books": {"file": "pieces/books_{n}.svg", "days": [3, 17, 40], "label": "study", "row": 0, "x": 60, ...pose}}
  the piece for n = len(days) is placed (draw one file per count: books_1, books_2 ...).
    python series.py grow state.json books 41               # add a day to a growing object (never removes one)
    python series.py index state.json                       # day -> what was added -> where, as Markdown
Day tags: a pose may carry "tag": "043" (or a grows entry tags its newest day) drawn small beside the piece.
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

def _vb(svg):
    return [float(v) for v in re.search(r'viewBox="([^"]+)"', svg).group(1).split()]

def place_pose(svg, pose, row_y):
    """A piece at its pose: bottom-centre on (x, row_y - dy), scaled, rotated about the pivot, in the piece's own units."""
    vb, body = _inner(svg); vx, vy, vw, vh = _vb(svg)
    k = pose.get("scale", 1.0); w, h = vw * k, vh * k
    bx, by = pose["x"], row_y - pose.get("dy", 0.0)
    if pose.get("lie"):                       # lying on its side on the plank, footprint (= its height) centred on x
        if pose["lie"] == "left": sx = pose["x"] - h / 2 - w; rot, px = 90.0, sx + w      # top points right
        else: sx = pose["x"] + h / 2; rot, px = -90.0, sx                                  # top points left
        bx = sx + w / 2
    else:
        rot = pose.get("rot", 0.0)
        px = {"bottom": bx, "bottom-left": bx - w / 2, "bottom-right": bx + w / 2}[pose.get("pivot", "bottom")]
    return (f'<g transform="rotate({rot:.3f} {px:.3f} {by:.3f})">'
            f'<svg x="{bx - w / 2:.3f}" y="{by - h:.3f}" width="{w:.3f}" height="{h:.3f}" viewBox="{vb}" overflow="visible">{body}</svg></g>')

def autopack(state, gap=0.6, base_dir="."):
    """Give every pose without an x a place right after the previous piece on its row (in day order)."""
    ends = {}
    for key in sorted(state["filled"], key=int):
        e = state["filled"][key]
        if not isinstance(e, dict): continue
        r = state["rows"][e["row"]]; svg = open(os.path.join(base_dir, e["file"])).read()
        vb = _vb(svg); w = (vb[3] if e.get("lie") else vb[2]) * e.get("scale", 1.0)   # lying: footprint = height
        if "x" not in e: e["x"] = ends.get(e["row"], r.get("x0", 0)) + gap + w / 2
        ends[e["row"]] = max(ends.get(e["row"], r.get("x0", 0)), e["x"] + w / 2)
    return state

def grown_entries(state):
    """Growing objects as ordinary poses, using the file for their current count; newest day as the tag."""
    out = []
    for gid, g in state.get("grows", {}).items():
        n = len(g["days"])
        if not n: continue
        e = {k: v for k, v in g.items() if k not in ("days", "file", "label")}
        e["file"] = g["file"].format(n=n); e.setdefault("tag", f'{max(g["days"]):03d}'); out.append((max(g["days"]), e))
    return out

def tag_svg(e, row_y, colour="#2A2522", size=2.4):
    if not e.get("tag"): return ""
    x, y = e["x"] + e.get("tag_dx", 0), row_y - e.get("dy", 0) + size * 1.3 + e.get("tag_dy", 0)
    return (f'<text x="{x:.3f}" y="{y:.3f}" font-family="Space Mono, monospace" font-size="{size}" text-anchor="middle" '
            f'fill="{colour}">{e["tag"]}</text>')

def index(state):
    rows = [(int(k), e.get("label") or os.path.basename(e["file"]), "row %d" % e.get("row", 0)) for k, e in state["filled"].items() if isinstance(e, dict)]
    for gid, g in state.get("grows", {}).items():
        for i, d in enumerate(sorted(g["days"]), 1): rows.append((d, f'{g.get("label", gid)} ({i})', gid))
    return "| day | added | where |\n|---|---|---|\n" + "\n".join(f"| {d:03d} | {a} | {w} |" for d, a, w in sorted(rows))

def compose(state, labels=None, base_dir="."):
    W, H = state["size"]
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}mm" height="{H}mm" viewBox="0 0 {W} {H}">']
    if state.get("background"):
        parts.append(place(open(os.path.join(base_dir, state["background"])).read(), [0, 0, W, H], "centre"))
    poses = [(int(k), e) for k, e in state["filled"].items() if isinstance(e, dict)] + grown_entries(state)
    tags = []
    for _, e in sorted(poses, key=lambda t: (t[1].get("z", 0), t[0])):
        ry = state["rows"][e["row"]]["y"]
        parts.append(place_pose(open(os.path.join(base_dir, e["file"])).read(), e, ry)); tags.append(tag_svg(e, ry, state.get("tag_colour", "#2A2522"), state.get("tag_size", 2.4)))
    parts += tags
    for i, rect in enumerate(state.get("slots", []), 1):
        f = state["filled"].get(str(i))
        if isinstance(f, dict): continue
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
    pz = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 10 20"><rect width="10" height="20"/></svg>'
    for n in ("a", "b", "c"): open(os.path.join(d, n + ".svg"), "w").write(pz)
    st2 = {"size": [100, 50], "rows": [{"y": 40, "x0": 5}], "filled": {
        "1": {"file": "a.svg", "row": 0}, "2": {"file": "b.svg", "row": 0, "rot": -15, "pivot": "bottom-right", "z": 2},
        "3": {"file": "c.svg", "row": 0, "scale": 0.5, "dy": 20}}}
    autopack(st2, gap=0, base_dir=d)
    assert st2["filled"]["1"]["x"] == 10 and st2["filled"]["2"]["x"] == 20, "autopack: shoulder to shoulder"
    g = place_pose(pz, st2["filled"]["2"], 40)
    assert 'rotate(-15.000 25.000 40.000)' in g and 'x="15.000" y="20.000"' in g, "pose: bottom-right pivot, stands on the plank"
    svg2 = compose(st2, base_dir=d)
    assert svg2.index('rotate(-15') > svg2.index('y="10.000"'), "higher z is drawn later (in front)"
    lie = place_pose(pz, {"x": 50, "lie": "right"}, 40)
    assert 'rotate(-90.000 60.000 40.000)' in lie and 'x="60.000"' in lie, "lie: rotated onto the plank, footprint centred on x"
    for n in (1, 2): open(os.path.join(d, f"bk_{n}.svg"), "w").write(pz)
    st3 = {"size": [100, 50], "rows": [{"y": 40}], "filled": {}, "grows": {"bk": {"file": "bk_{n}.svg", "days": [3, 9], "row": 0, "x": 20, "label": "study"}}}
    g3 = compose(st3, base_dir=d)
    assert ">009<" in g3 and g3.count("<svg") == 2, "a growing object is drawn once, tagged with its newest day"
    assert "| 003 | study (1) |" in index(st3) and "| 009 | study (2) |" in index(st3), "index lists every day of a growing object"
    print("series.py selftest: 16 checks PASS")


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
    elif a[0] == "pose":
        st = json.load(open(a[1]))
        if a[2] in st["filled"]: sys.exit(f"day {a[2]} already placed; never overwritten")
        e = {"file": a[3], "row": (opt("--row", 1, int) or [0])[0]}
        if "--lie" in a: e["lie"] = opt("--lie", 1, str)[0]
        for k in ("x", "rot", "scale", "dy"):
            if f"--{k}" in a: e[k] = opt(f"--{k}")[0]
        if "--z" in a: e["z"] = opt("--z", 1, int)[0]
        if "--pivot" in a: e["pivot"] = opt("--pivot", 1, str)[0]
        st["filled"][a[2]] = e; autopack(st, base_dir=os.path.dirname(os.path.abspath(a[1])))
        json.dump(st, open(a[1], "w"), indent=1); print(f"day {a[2]} ← {e}")
    elif a[0] == "grow":
        st = json.load(open(a[1])); g = st.setdefault("grows", {})[a[2]]
        if int(a[3]) in g["days"]: sys.exit(f"day {a[3]} already on {a[2]}")
        g["days"].append(int(a[3])); json.dump(st, open(a[1], "w"), indent=1); print(f"{a[2]}: {len(g['days'])} days")
    elif a[0] == "index":
        print(index(json.load(open(a[1]))))
    elif a[0] == "render":
        st = json.load(open(a[1])); px = (opt("--px", 1, int) or [2800])[0]
        print(render(st, a[2], px, (opt("--labels", 1, str) or [None])[0], os.path.dirname(os.path.abspath(a[1]))))
    elif a[0] == "strips":
        at = [float(v) for v in a[a.index("--at") + 1:] if not v.startswith("--")] if "--at" in a else None
        for p, h, mb in strips(a[1], at, (opt("--rows", 1, int) or [None])[0], (opt("--profile", 1, str) or ["behance"])[0]):
            print(f"{p}  {h}px tall  {mb} MB")
