"""shelf.py: the 'cluttered shelf' container for a growing object series, in the pop-line look.

A bordered page (tile border: every tile a different pattern), a wall with sparse marks, and a soft shelf unit of
UNEVEN cubbies (some span two rows) that the series fills day by day. Objects are fitted into cubbies by rule
(measure → scale → seat on the floor → allowed to poke out), and each cubby gets a hand-drawn day number on its lip.

    from shelf import Page
    pg = Page(pop, kit, 320, 220)
    pg.border(t=14); pg.wall(); cubs = pg.unit(x0, y0, w, rows=[[1, 1, 1.1, .8], [1.3, 1, 1.2, (.8, 2)], ...], row_h=[..])
    pg.fit(cubs[0], "party", day=1)

Rules applied (see references/clutter_composition.md): uneven cubby widths; spans break the grid; objects fill 70-85%
of a cubby and are seated on its floor; tall things may poke 10% over the top lip; hero tilt ±6°; no two neighbouring
cubbies share the main object colour (checked by QA, not forced here); tags on the lip, not on the object.
"""
import math, sys
from ink import Sheet, ellipse_pts as E
from pop import Pop

# stroke glyphs on a 0.6 x 1.0 box (y down). Drawn with the even line, so numbers match the drawing, not a font.
GLYPHS = {
    "0": "E", "1": [[(0.15, 0.2), (0.38, 0), (0.38, 1)]],
    "2": [[(0.04, 0.24), (0.3, 0), (0.56, 0.22), (0.46, 0.5), (0.04, 1), (0.6, 1)]],
    "3": [[(0.04, 0.12), (0.3, 0), (0.55, 0.2), (0.28, 0.48), (0.57, 0.72), (0.3, 1), (0.03, 0.88)]],
    "4": [[(0.46, 1), (0.46, 0), (0.02, 0.68), (0.62, 0.68)]],
    "5": [[(0.56, 0), (0.1, 0), (0.06, 0.45), (0.36, 0.38), (0.58, 0.66), (0.38, 1), (0.04, 0.9)]],
    "6": [[(0.52, 0.04), (0.2, 0.22), (0.05, 0.66), (0.3, 1), (0.56, 0.74), (0.34, 0.48), (0.07, 0.62)]],
    "7": [[(0.02, 0), (0.6, 0), (0.24, 1)]],
    "8": [[(0.3, 0.47), (0.07, 0.24), (0.3, 0), (0.53, 0.24), (0.3, 0.47), (0.04, 0.74), (0.3, 1), (0.57, 0.74), (0.3, 0.47)]],
    "9": [[(0.54, 0.36), (0.3, 0.5), (0.05, 0.28), (0.3, 0), (0.56, 0.26), (0.44, 1)]],
    "z": [[(0.02, 0.35), (0.52, 0.35), (0.02, 1), (0.56, 1)]],
    "+": [[(0.3, 0.3), (0.3, 0.9)], [(0.02, 0.6), (0.58, 0.6)]],
    "!": [[(0.3, 0), (0.3, 0.68)]], "-": [[(0.08, 0.6), (0.52, 0.6)]],
}


def write(p, x, y, text, size=3.0, colour=None, w=None, gap=0.22):
    """Hand-lettered numbers/marks with the drawing's own line. (x, y) = top-left, size = cap height."""
    w = w or p.w * 0.8
    for ch in text:
        g = GLYPHS.get(ch)
        if g == "E":
            p.line(E(x + 0.3 * size, y + 0.5 * size, 0.27 * size, 0.5 * size, n=14), w=w, colour=colour, closed=True)
        elif g:
            for st in g:
                p.line([(x + u * size, y + v * size) for u, v in st], w=w, colour=colour)
                if ch == "!": p.dot(x + 0.3 * size, y + 0.92 * size, w * 0.7, colour)
        x += (0.6 + gap) * size


def ink_w(p, text, size, gap=0.22):
    return len(text) * (0.6 + gap) * size - gap * size


SIZE_KW = {"vessel": "h", "books": "w", "phone": "h", "laptop": "w", "cards": "h", "plant": "h", "shoe": "w",
           "party": "h", "figure_lying": "w", "figure_camera": "h", "wine": "h"}


class Page:
    def __init__(self, pop, kit, w, h):
        self.p, self.k, self.s, self.c = pop, kit, pop.s, kit.c
        self.w, self.h = w, h
        self.inner = (0, 0, w, h)
        self.cubbies = []
        self.tag_size = 2.6

    # ---------------------------------------------------------------- frame
    def border(self, t=14.0, motifs=None, seed=5):
        """Tile border: segments of uneven length, each its own pattern + colour pair; ink lines between."""
        import random
        r = random.Random(seed); p, c = self.p, self.c
        motifs = motifs or ["checker", "stripes", "rings", "polka", "spark", "vstripes", "wave", "solid"]
        cols = [c["coral"], c["sage"], c["sky"], c["pink"], c["mustard"], c["cobalt"], c["lilac"], c["butter"]]
        W, H = self.w, self.h
        p.part([(0, 0), (W, 0), (W, H), (0, H)], c["cream"], smooth=False, line=False)
        sides = [((0, 0), (W, 0), False), ((0, H - t), (W, H - t), False), ((0, t), (0, H - t), True), ((W - t, t), (W - t, H - t), True)]
        k = 0
        for (ax, ay), (bx, by), vert in sides:
            L = (by - ay) if vert else (bx - ax); pos = 0.0
            while pos < L - 0.5:
                seg = min(L - pos, t * r.choice([1.0, 1.6, 2.2, 3.0]))
                if L - pos - seg < t * 0.8: seg = L - pos
                x0, y0 = (ax, ay + pos) if vert else (ax + pos, ay)
                x1, y1 = (x0 + t, y0 + seg) if vert else (x0 + seg, y0 + t)
                self._tile(x0, y0, x1, y1, motifs[k % len(motifs)], cols[k % len(cols)], cols[(k * 3 + 2) % len(cols)], r)
                k += 1; pos += seg
        self.inner = (t, t, W - t, H - t)

    def frame(self, style="solid", t=10.0, c1=None, c2=None, c3=None, paper=None):
        """Calmer borders than the tile border. style:
        solid  - one flat colour band + an inner ink keyline (one loud thing, quiet page)
        thin   - a narrow paper band + keyline, for a page whose wall is the loud colour
        sign   - painted shop-sign frame: outer band, a diagonal stripe band, corner rosettes, keyline"""
        p, c = self.p, self.c
        W, H = self.w, self.h
        c1 = c1 or c["coral"]; c2 = c2 or c["cream"]; c3 = c3 or c["sage"]
        full = [(0, 0), (W, 0), (W, H), (0, H)]
        if style == "thin":
            p.part(full, paper or c["cream"], smooth=False, line=False)
        elif style == "solid":
            p.part(full, c1, smooth=False, line=False)
        elif style == "sign":
            p.part(full, c1, smooth=False, line=False)
            a = t * 0.38; b = t * 0.78
            band = [(a, a), (W - a, a), (W - a, H - a), (a, H - a)]
            with p.clip(band, smooth=False):
                step = t * 0.42; k = -H
                while k < W + H:
                    p.s.flat([(k, 0), (k + step * 0.5, 0), (k + step * 0.5 + H, H), (k + H, H)], c2, smooth=False)
                    k += step
            p.part([(b, b), (W - b, b), (W - b, H - b), (b, H - b)], c1, smooth=False, line=False)
            p.line(band, closed=True, smooth=False, w=p.w * 0.8)
            for x, y in ((t / 2, t / 2), (W - t / 2, t / 2), (W - t / 2, H - t / 2), (t / 2, H - t / 2)):
                p.part(E(x, y, t * 0.42, t * 0.42, 14), c3)
                p.part(E(x, y, t * 0.22, t * 0.22, 12), c2)
                p.dot(x, y, t * 0.07)
        self.inner = (t, t, W - t, H - t)

    def _tile(self, x0, y0, x1, y1, motif, c1, c2, r):
        p, c = self.p, self.c
        box = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        p.part(box, c1, smooth=False, line=False)
        w, h = x1 - x0, y1 - y0; m = min(w, h)
        with p.clip(box, smooth=False):
            if motif == "checker": p.checker(box, c["ink"], c["cream"], cell=m / 4, smooth=False)
            elif motif in ("stripes", "vstripes"): p.stripes(box, [c1, c2], n=max(3, int(max(w, h) / (m * 0.35))), vertical=(motif == "vstripes") == (w >= h), lines=True, smooth=False)
            elif motif == "rings":
                cx, cy = (x0, y1) if r.random() < 0.5 else (x1, y0)
                for i, col in enumerate([c2, c["cream"], c1, c2, c["cream"]]):
                    rr = m * (1.3 - i * 0.24); p.part(E(cx, cy, rr, rr, 16), col)
            elif motif == "polka":
                p.part(box, c["cream"], smooth=False, line=False)
                for i in range(int(w / (m * 0.5)) + 1):
                    for j in range(int(h / (m * 0.5)) + 1):
                        if (i + j) % 2 == 0: p.dot(x0 + (i + 0.5) * m * 0.5, y0 + (j + 0.5) * m * 0.5, m * 0.12, c["ink"])
            elif motif == "spark":
                for i in range(max(1, int(max(w, h) / m))):
                    cx = x0 + w / 2 if w < h else x0 + (i + 0.5) * m; cy = y0 + (i + 0.5) * m if w < h else y0 + h / 2
                    p.sparkle(cx, cy, m * 0.28, c2)
            elif motif == "wave":
                for j in range(3):
                    yy = y0 + h * (j + 0.5) / 3 if w >= h else None
                    if w >= h: p.line([(x0 + u, yy + math.sin(u / m * 6) * m * 0.08) for u in [i * m * 0.25 for i in range(int(w / (m * 0.25)) + 1)]], colour=c["ink"])
                    else:
                        xx = x0 + w * (j + 0.5) / 3
                        p.line([(xx + math.sin(v / m * 6) * m * 0.08, y0 + v) for v in [i * m * 0.25 for i in range(int(h / (m * 0.25)) + 1)]], colour=c["ink"])
            elif motif == "solid":
                p.part(E(x0 + w / 2, y0 + h / 2, m * 0.25, m * 0.25, 12), c2)
        p.line(box, closed=True, smooth=False)

    def wall(self, colour=None, marks=14, seed=9):
        """Flat wall + sparse brick 'T' marks and dashes (never an empty field, never a busy one)."""
        import random
        r = random.Random(seed); p = self.p
        x0, y0, x1, y1 = self.inner
        p.part([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], colour or self.c.get("mint", "#DAFFDE"), smooth=False, line=False)
        self.marks = []
        for _ in range(marks):
            x, y = r.uniform(x0 + 6, x1 - 6), r.uniform(y0 + 6, y1 - 6)
            self.marks.append((x, y))
        p.line([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], closed=True, smooth=False)

    def wall_marks(self, avoid):
        """Draw the T marks that don't fall inside any of the `avoid` boxes (call after the unit is laid out)."""
        p = self.p
        for x, y in self.marks:
            if any(a[0] - 3 < x < a[2] + 3 and a[1] - 3 < y < a[3] + 3 for a in avoid): continue
            p.line([(x - 3, y), (x + 3, y)], w=p.w * 0.7); p.line([(x, y), (x, y + 3)], w=p.w * 0.7)

    # ---------------------------------------------------------------- the unit
    def unit(self, x0, y0, w, rows, row_h, frame=3.2, colour=None, inside=None, legs=True, skip=()):
        """A soft shelf unit. rows = list of rows, each a list of relative widths; an item (w, 2) spans two rows.
        Returns cubby rects (x0, y0, x1, y1) in reading order (spanning cubbies sit where they start)."""
        p, c, L = self.p, self.c, self.p.lumpy
        colour = colour or c["pink"]; inside = inside or c["coral"]
        H = sum(row_h) + frame * (len(rows) + 1)
        if legs:
            for lx in (x0 + w * 0.08, x0 + w * 0.92):
                p.part(L([(lx - 2.2, y0 + H - 2), (lx + 2.2, y0 + H - 2), (lx + 1.6, y0 + H + 6), (lx - 1.6, y0 + H + 6)], r=0.8), c["ink"], smooth=False)
        outer = L([(x0, y0), (x0 + w, y0), (x0 + w, y0 + H), (x0, y0 + H)], r=frame * 2.6, bulge=0.004, vary=0.2)
        p.part(outer, colour, smooth=False)
        reserved = []; cubs = []
        inner_w = w - frame * 2
        y = y0 + frame
        for ri, row in enumerate(rows):
            items = [(it, 1) if not isinstance(it, tuple) else it for it in row]
            res_here = [(a, b) for (rr, a, b) in reserved if rr == ri]
            free_w = inner_w - sum(b - a + frame for a, b in res_here)
            tot = sum(it for it, _ in items)
            unit_w = (free_w - frame * (len(items) - 1)) / tot
            x = x0 + frame
            for it, span in items:
                for a, b in sorted(res_here):
                    if abs(x - a) < 0.01: x = b + frame
                cw = it * unit_w
                hgt = sum(row_h[ri:ri + span]) + frame * (span - 1)
                cubs.append((x, y, x + cw, y + hgt))
                for k in range(1, span): reserved.append((ri + k, x, x + cw))
                x += cw + frame
            y += row_h[ri] + frame
        insides = inside if isinstance(inside, (list, tuple)) else [inside]
        for i, (a, b, cc, d) in enumerate(cubs):
            if i in skip: continue
            hole = L([(a, b), (cc, b), (cc, d), (a, d)], r=frame * 0.9, bulge=0.003, vary=0.3)
            p.part(hole, insides[i % len(insides)], smooth=False, w=p.w * 0.9)
            dep = min(cc - a, d - b) * 0.07
            p.part([(a + 0.4, d - dep * 1.4), (cc - 0.4, d - dep * 1.4), (cc - 0.4, d - 0.4), (a + 0.4, d - 0.4)], colour, smooth=False, line=False)
            p.line([(a + 0.6, d - dep * 1.4), (cc - 0.6, d - dep * 1.4)], w=p.w * 0.6)
            p.plane([(a + 0.3, b + 1.5), (a + dep * 0.9, b + dep * 1.4), (a + dep * 0.9, d - dep * 1.4), (a + 0.3, d - 0.4)])
        self.unit_box = (x0, y0, x0 + w, y0 + H)
        self.cubbies = cubs
        return cubs

    # ---------------------------------------------------------------- filling
    def measure(self, name, kw, size):
        s2 = Sheet(10, 10, paper="#FFFFFF", ink="#000000", hand=0, seed=1)
        from objects import Kit
        k2 = Kit(Pop(s2, line=self.p.w, seed=1), self.k.c)
        return getattr(k2, name)(**dict(kw, **{SIZE_KW[name]: size}))

    def fit(self, cub, name, day=None, occupy=0.88, poke=0.1, tilt=0.0, dx=0.0, **kw):
        """Measure the object, scale its size so it fills `fill` of the cubby (height may poke `poke` over),
        seat it on the cubby floor, draw it, then the day number on the lip below the cubby."""
        a, b, c_, d = cub
        cw, ch = c_ - a, d - b
        dep = min(cw, ch) * 0.07
        fx0, fy0, fx1, fy1 = self.measure(name, kw, 10.0)
        fw, fh = fx1 - fx0, fy1 - fy0
        k = min(cw * occupy / fw, ch * (occupy + poke) / fh,
                ((cw * ch * occupy * 0.62) / (fw * fh)) ** 0.5)          # area cap: wide things don't balloon
        size = 10.0 * k
        ox = a + cw / 2 - (fx0 + fx1) / 2 * k + dx
        oy = d - dep * 0.9 - max(0.0, fy1 * k - 1.0)
        with self.s.group(ox, oy, rot=tilt, pivot=(0, 0)):
            getattr(self.k, name)(**dict(kw, **{SIZE_KW[name]: size}))
        if day is not None: self.tag(cub, day, size=self.tag_size)
        return (ox + fx0 * k, oy + fy0 * k, ox + fx1 * k, oy + fy1 * k)

    def tag(self, cub, day, size=2.6):
        """Day number on a small cream tab hung from the lip, centred under its cubby."""
        a, b, c_, d = cub
        t = f"{day:02d}"; tw = ink_w(self.p, t, size)
        x = (a + c_) / 2 - tw / 2; y = d + 0.5
        self.p.part(self.p.lumpy([(x - 1, y - 0.1), (x + tw + 1, y - 0.1), (x + tw + 1, y + size + 0.6), (x - 1, y + size + 0.6)], r=0.7, bulge=0.01),
                    self.c["cream"], smooth=False, w=self.p.w * 0.6)
        write(self.p, x, y + 0.25, t, size=size, w=self.p.w * 0.55)

    # ---------------------------------------------------------------- open planks (no cubbies: the dense look)
    def plank(self, x0, x1, y, colour=None, t=2.6, brackets=True):
        """A wall shelf board: top at y, lumpy, ink underside plane, two brackets."""
        p, L = self.p, self.p.lumpy
        if brackets:
            for bx in (x0 + (x1 - x0) * 0.12, x1 - (x1 - x0) * 0.12):
                p.part([(bx - 1.2, y + t), (bx + 1.2, y + t), (bx + 1.2, y + t + 5), (bx - 4.2, y + t)], self.c["ink"], smooth=False)
        p.part(L([(x0, y), (x1, y), (x1, y + t), (x0, y + t)], r=t * 0.4, bulge=0.002), colour or self.c["cobalt"], smooth=False)
        p.plane([(x0 + 0.6, y + t * 0.62), (x1 - 0.6, y + t * 0.62), (x1 - 0.8, y + t), (x0 + 0.8, y + t)])

    def pack(self, items, x0, x1, base, h, overlap=0.06, gap=1.0, rhythm=(1.0, 0.72, 0.9, 0.68, 0.84), tags=True, dry=False):
        """Pack objects shoulder to shoulder on a surface at y=base, left to right, tall/short rhythm, slight
        overlap (the later one in front). Size by height with an AREA cap (a shoe is long, not huge).
        items = [(family, kwargs, day), ...]. dry=True measures only. Returns (boxes, items left over)."""
        boxes = []; x = x0; i = 0
        while i < len(items):
            name, kw, day = items[i]
            fx0, fy0, fx1, fy1 = self.measure(name, kw, 10.0)
            fw, fh = fx1 - fx0, fy1 - fy0; rr = rhythm[i % len(rhythm)]
            k = min(h * rr / fh, ((h * h * 0.8 * rr) / (fw * fh)) ** 0.5)
            wd = fw * k
            if x + wd > x1 + 0.5: break
            if dry: boxes.append((x, base - fh * k, x + wd, base)); x += wd * (1 - overlap) + gap; i += 1; continue
            ox = x - fx0 * k; oy = base - max(0.0, fy1 * k - 1.0) * 0.3
            with self.s.group(ox, oy):
                getattr(self.k, name)(**dict(kw, **{SIZE_KW[name]: 10.0 * k}))
            bx = (x, oy + fy0 * k, x + wd, oy + fy1 * k); boxes.append(bx)
            if tags and day is not None:
                self.tag((bx[0], 0, bx[2], base + 2.6), day, size=self.tag_size)
            x += wd * (1 - overlap) + gap; i += 1
        return boxes, items[i:]


def _selftest():
    from objects import Kit
    s = Sheet(200, 160, paper="#FEF7E6", ink="#2D1D1B", hand=0, seed=3); p = Pop(s, line=0.6, seed=3); pg = Page(p, Kit(p), 200, 160)
    pg.border(t=10); pg.wall()
    cubs = pg.unit(30, 30, 140, rows=[[1, 1.2, 0.9], [1.3, 1]], row_h=[45, 45], legs=False)
    assert len(cubs) == 5 and all(c[2] > c[0] and c[3] > c[1] for c in cubs), "one cubby per cell"
    for i, (cub, name) in enumerate(zip(cubs, ("vessel", "shoe", "plant", "books", "phone")), 1):
        a, b, c, d = cub; x0, y0, x1, y1 = pg.fit(cub, name, day=i)
        assert x0 > a - 1 and x1 < c + 1, (name, "stays between the side walls")
        assert y1 < d + 1.5 and y0 > b - 0.2 * (d - b), (name, "stands on the floor, pokes out a little at most")
        assert (x1 - x0) * (y1 - y0) > 0.25 * (c - a) * (d - b), (name, "is not lost in its cubby")
    boxes, left = pg.pack([("vessel", {}, 1), ("books", {}, 2), ("shoe", {}, 3)] * 6, 10, 190, 150, 24, dry=True)
    assert boxes and left and all(b[2] <= 190.6 for b in boxes), "pack stops at the edge and hands back the rest"
    assert "<text" not in s.svg(), "day numbers are drawn, not typeset"
    print("shelf.py selftest: 5 cubbies + packing PASS")


if __name__ == "__main__" and "--selftest" in sys.argv:
    _selftest()
