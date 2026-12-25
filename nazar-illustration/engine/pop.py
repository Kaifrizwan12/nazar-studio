"""pop.py: the 'pop line' look on top of ink.Sheet. One even warm-black line, flat pastel-pop fills, no
shading but solid ink side planes, white pill highlights, patterned fills (stripes, checker, camo, speckle),
big sausage-finger hands, minimal faces, and an analogue finish (grain, dust dots, white scratches, faded hues).

Measured from contemporary pop-line editorial illustration (how to arrange many of them: references/clutter_composition.md):
  line   = 0.10-0.16 % of the page width on dense posters, 0.33-0.36 % on single scenes; never tapered, round caps
  ink    = warm near-black (#2D1D1B), not neutral
  planes = the side/underside of a 3D object is solid ink: contrast from planes, never from tone
  ball   = cream band at the bottom + one thin white arc highlight near the top rim (or a 4-pane window)

Use:
    s = ink.Sheet(200, 200, paper=pal["cream"], ink=pal["ink"], hand=0.35)
    p = Pop(s, line=0.65)
    p.part(pts, pal["pink"])            # filled + outlined from one set of keys
    p.plane(pts)                        # solid ink side plane
    with p.clip(pts): p.stripes(...)    # anything drawn inside is clipped to the shape
    s.save(base); texture(base + ".png", base + "_final.png")
"""
import contextlib, math, random
import numpy as np
from ink import Sheet, catmull_rom, ellipse_pts

INK = "#2D1D1B"


class Pop:
    def __init__(self, sheet: Sheet, line=0.65, seed=7):
        self.s, self.w = sheet, line
        self.rng = random.Random(seed)
        self._clip_n = 0

    # ---------- line + fill
    def part(self, pts, fill, smooth=True, line=True, w=None, n=10):
        """A filled shape with the even line. smooth=False keeps corners (boxes, books)."""
        if not line:
            return self.s.flat(pts, fill, smooth=smooth, n=n)
        return self.s.filled(pts, fill, width=w or self.w, smooth=smooth, pressure="even", taper=0, n=n,
                             wobble=0.0015)

    def line(self, pts, w=None, colour=None, closed=False, smooth=True, n=14):
        """Open or closed even line, round caps, no taper. For folds, seams, details (stop short of contours)."""
        return self.s.stroke(pts, width=w or self.w, taper=0, pressure="even", colour=colour, closed=closed,
                             corners=not smooth, n=n, wobble=0.0015)

    def plane(self, pts, smooth=False, n=10):
        """A solid-ink side or underside (the look's only 'shadow')."""
        return self.s.flat(pts, self.s.ink, smooth=smooth, n=n)

    def dot(self, x, y, r, colour=None):
        return self.s.flat(ellipse_pts(x, y, r, r, n=10), colour or self.s.ink)

    # ---------- clipping (everything drawn inside the block is clipped to the shape)
    @contextlib.contextmanager
    def clip(self, pts, smooth=True, n=10):
        poly = self.s.place(pts)
        P = catmull_rom(poly, n=n, closed=True) if smooth else np.array(poly)
        start = len(self.s.order)
        try:
            yield self
        finally:
            new = self.s.order[start:]
            del self.s.order[start:]
            for c, el in new:                          # keep riso layers consistent: drop the raw elements
                if el in self.s.layers.get(c, []): self.s.layers[c].remove(el)
            self._clip_n += 1
            cid = f"pc{self.s.seed}_{self._clip_n}"
            d = "M" + " L".join(f"{x:.3f},{y:.3f}" for x, y in P) + " Z"
            g = (f'<clipPath id="{cid}"><path d="{d}"/></clipPath><g clip-path="url(#{cid})">'
                 + "".join(el for _, el in new) + "</g>")
            self.s._add(new[0][0] if new else self.s.ink, g)

    def _bbox(self, pts):
        P = np.array(self.s.place(pts)); return P[:, 0].min(), P[:, 1].min(), P[:, 0].max(), P[:, 1].max()

    def _rect(self, x0, y0, x1, y1, colour):
        self.s._add(colour, f'<path d="M{x0:.3f},{y0:.3f} L{x1:.3f},{y0:.3f} L{x1:.3f},{y1:.3f} L{x0:.3f},{y1:.3f} Z" fill="{colour}"/>')

    # ---------- patterned fills: draw the base with part(), then pattern with clip(), then re-stroke the outline
    def stripes(self, pts, colours, n=6, vertical=False, lines=True, smooth=True):
        """Bands across a shape (stacked cups, pyjamas, a scarf). colours cycle."""
        x0, y0, x1, y1 = self._bbox(pts)
        with self.clip(pts, smooth=smooth):
            for i in range(n):
                c = colours[i % len(colours)]
                if vertical:
                    a, b = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n; self._rect(a, y0 - 1, b, y1 + 1, c)
                else:
                    a, b = y0 + (y1 - y0) * i / n, y0 + (y1 - y0) * (i + 1) / n; self._rect(x0 - 1, a, x1 + 1, b, c)
            if lines:
                for i in range(1, n):
                    if vertical:
                        x = x0 + (x1 - x0) * i / n; self._seg((x, y0 - 1), (x, y1 + 1))
                    else:
                        y = y0 + (y1 - y0) * i / n; self._seg((x0 - 1, y), (x1 + 1, y))
        self._outline(pts, smooth)

    def checker(self, pts, c1, c2=None, cell=4.0, angle=0.0, smooth=False):
        """Checkerboard inside a shape (rugs, borders, a rocket). c2=None leaves the base colour showing."""
        x0, y0, x1, y1 = self._bbox(pts); cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        R = math.hypot(x1 - x0, y1 - y0) / 2 + cell
        a = math.radians(angle); ca, sa = math.cos(a), math.sin(a)
        with self.clip(pts, smooth=smooth):
            k = int(R / cell) + 1
            for i in range(-k, k):
                for j in range(-k, k):
                    col = c1 if (i + j) % 2 == 0 else c2
                    if not col: continue
                    q = [(i * cell, j * cell), ((i + 1) * cell, j * cell), ((i + 1) * cell, (j + 1) * cell), (i * cell, (j + 1) * cell)]
                    q = [(cx + u * ca - v * sa, cy + u * sa + v * ca) for u, v in q]
                    self.s._add(col, '<path d="M' + " L".join(f"{x:.3f},{y:.3f}" for x, y in q) + f' Z" fill="{col}"/>')
        self._outline(pts, smooth)

    def camo(self, pts, colours, n=14, size=0.28, smooth=True):
        """Soft blob patches (painted vases, pyjamas, a cow): random rounded blobs clipped to the shape."""
        x0, y0, x1, y1 = self._bbox(pts); S = max(x1 - x0, y1 - y0) * size
        with self.clip(pts, smooth=smooth):
            for _ in range(n):
                cx, cy = self.rng.uniform(x0, x1), self.rng.uniform(y0, y1)
                r = S * self.rng.uniform(0.35, 0.7); k = self.rng.randint(5, 7)
                blob = [(cx + r * self.rng.uniform(0.6, 1.1) * math.cos(2 * math.pi * t / k),
                         cy + r * self.rng.uniform(0.6, 1.1) * math.sin(2 * math.pi * t / k)) for t in range(k)]
                hand = self.s.hand; self.s.hand = 0
                self.s.flat(blob, self.rng.choice(colours))
                self.s.hand = hand
        self._outline(pts, smooth)

    def speckle(self, pts, n=30, r=0.25, colour=None, smooth=True):
        """Ink specks inside a shape (socks, eggs, stone, a cookie)."""
        x0, y0, x1, y1 = self._bbox(pts)
        with self.clip(pts, smooth=smooth):
            for _ in range(n):
                x, y = self.rng.uniform(x0, x1), self.rng.uniform(y0, y1)
                rr = r * self.rng.uniform(0.6, 1.3)
                self.s._add(colour or self.s.ink, f'<ellipse cx="{x:.3f}" cy="{y:.3f}" rx="{rr * 1.4:.3f}" ry="{rr * 0.8:.3f}" '
                            f'transform="rotate({self.rng.uniform(0, 180):.0f} {x:.3f} {y:.3f})" fill="{colour or self.s.ink}"/>')

    def _seg(self, a, b):
        hand, M = self.s.hand, self.s._M
        self.s.hand, self.s._M = 0, np.eye(3)
        try: self.s.stroke([a, b], width=self.w, taper=0, pressure="even", corners=True, n=4, wobble=0)
        finally: self.s.hand, self.s._M = hand, M

    def _outline(self, pts, smooth):
        self.line(pts, closed=True, smooth=smooth)

    # ---------- highlights + glossy things
    def pill(self, x, y, length=2.5, angle=-30.0, w=None, colour="#FFFFFF"):
        """White rounded highlight dash on glossy things."""
        a = math.radians(angle); dx, dy = math.cos(a) * length / 2, math.sin(a) * length / 2
        hand = self.s.hand; self.s.hand = 0
        self.s.stroke([(x - dx, y - dy), (x + dx, y + dy)], width=w or self.w * 1.6, taper=0, pressure="even", colour=colour, n=6, wobble=0)
        self.s.hand = hand

    def arc_light(self, cx, cy, r, a0=200, a1=250, colour="#FFFFFF", w=None):
        """Thin white arc just inside a round rim (lamps, balls, bottles)."""
        pts = [(cx + r * math.cos(math.radians(t)), cy + r * math.sin(math.radians(t))) for t in np.linspace(a0, a1, 6)]
        hand = self.s.hand; self.s.hand = 0
        self.s.stroke(pts, width=w or self.w * 0.8, taper=0, pressure="even", colour=colour, n=8, wobble=0)
        self.s.hand = hand

    def ball(self, cx, cy, r, fill, band=None, light="arc", window_colour="#FFFFFF"):
        """A glossy ball / globe: fill, optional cream band at the bottom, then an arc, pill or 4-pane window highlight."""
        pts = ellipse_pts(cx, cy, r, r, n=12)
        self.part(pts, fill)
        if band:
            x0, y0, x1, y1 = self._bbox(pts); yb = y0 + (y1 - y0) * 0.775      # sheet coords: works inside groups
            with self.clip(pts):
                self._rect(x0 - 1, yb, x1 + 1, y1 + 1, band)
                self._seg((x0 - 1, yb), (x1 + 1, yb))
            self._outline(pts, True)
        if light == "arc": self.arc_light(cx, cy, r * 0.78)
        elif light == "pill": self.pill(cx - r * 0.35, cy - r * 0.4, r * 0.55, -40)
        elif light == "window":
            q = r * 0.2
            for i in (0, 1):
                for j in (0, 1):
                    x, y = cx - r * 0.42 + i * q * 1.25, cy - r * 0.5 + j * q * 1.25
                    hand = self.s.hand; self.s.hand = 0
                    self.s.flat([(x, y), (x + q, y), (x + q, y + q), (x, y + q)], window_colour, smooth=False)
                    self.s.hand = hand

    def sparkle(self, x, y, r=2.0, colour="#FFFFFF"):
        """4-point star (night skies, magic, shine)."""
        k = r * 0.22
        pts = [(x, y - r), (x + k, y - k), (x + r, y), (x + k, y + k), (x, y + r), (x - k, y + k), (x - r, y), (x - k, y - k)]
        hand = self.s.hand; self.s.hand = 0
        self.s.flat(pts, colour, smooth=False)
        self.s.hand = hand

    # ---------- crisp shapes (the look is crisp with softened corners, never blobby splines)
    @staticmethod
    def rounded(pts, r=1.0, n=4):
        """Polygon with each corner replaced by a small arc of radius r (clamped to half the shorter side).
        Use with smooth=False: crisp boxes, books, phones, curtains."""
        P = [np.array(p, float) for p in pts]; out = []
        k = len(P)
        for i in range(k):
            a, b, c = P[i - 1], P[i], P[(i + 1) % k]
            u, v = a - b, c - b
            lu, lv = np.linalg.norm(u), np.linalg.norm(v)
            if lu < 1e-9 or lv < 1e-9: out.append(tuple(b)); continue
            rr = min(r, lu / 2, lv / 2)
            p0, p1 = b + u / lu * rr, b + v / lv * rr
            for t in np.linspace(0, 1, n + 1):                     # quadratic Bezier through the corner
                q = (1 - t) ** 2 * p0 + 2 * (1 - t) * t * b + t ** 2 * p1
                out.append(tuple(q))
        return out

    def lumpy(self, pts, r=1.5, bulge=0.03, vary=0.5, n=4):
        """Hand-drawn polygon: every edge bows outward by ~bulge x its length (a quadratic arc), and each corner
        gets its own radius (r x 1 +/- vary). The pop-line look is never ruler-straight. Use with smooth=False."""
        P = [np.array(p, float) for p in pts]; k = len(P)
        cx, cy = np.mean([q[0] for q in P]), np.mean([q[1] for q in P])
        ring = []
        for i in range(k):
            a, b = P[i], P[(i + 1) % k]; d = b - a; L = np.linalg.norm(d) or 1e-9
            nrm = np.array([d[1], -d[0]]) / L
            if np.dot(nrm, (a + b) / 2 - np.array([cx, cy])) < 0: nrm = -nrm          # outward
            m = (a + b) / 2 + nrm * L * bulge * self.rng.uniform(0.5, 1.3)
            ring += [a] + [((1 - t) ** 2) * a + 2 * (1 - t) * t * m + t ** 2 * b for t in (0.25, 0.5, 0.75)]
        # round only the original corners (every 4th point), each with its own radius
        out = []
        for i, q in enumerate(ring):
            if i % 4: out.append(tuple(q)); continue
            prv, nxt = ring[i - 1], ring[(i + 1) % len(ring)]
            u, v = prv - q, nxt - q; lu, lv = np.linalg.norm(u), np.linalg.norm(v)
            rr = min(r * self.rng.uniform(1 - vary, 1 + vary), lu * 0.9, lv * 0.9)
            p0, p1 = q + u / (lu or 1) * rr, q + v / (lv or 1) * rr
            out += [tuple((1 - t) ** 2 * p0 + 2 * (1 - t) * t * q + t ** 2 * p1) for t in np.linspace(0, 1, n + 1)]
        return out

    def puff(self, cx, cy, r, fill="#FFFFFF", lobes=5):
        """Cloud puff (steam, smoke, dust, a thought): lobes around a centre, outlined as one shape."""
        pts = []
        for i in range(lobes * 6):
            t = 2 * math.pi * i / (lobes * 6)
            bump = 0.78 + 0.22 * abs(math.sin(lobes * t / 2))
            pts.append((cx + r * bump * math.cos(t), cy + r * 0.82 * bump * math.sin(t)))
        return self.part(pts, fill, n=3)

    def head(self, cx, cy, h=10.0, facing=1, skin="#F2C9A0", hair=None, nose="point", eye="dot", mouth="dash",
             ear=True, hair_style="cap"):
        """Profile head (the look's default): a tall egg whose NOSE BREAKS THE OUTLINE. (cx, cy) = head centre,
        h = head height, facing = +1 right / -1 left. nose: point | bulb | button. eye: dot | closed.
        mouth: dash | open | smile. hair_style: cap (solid mass over the top/back) | bob | bald."""
        f = facing
        P = lambda x, y: (cx + f * x * h, cy + y * h)
        tip = {"point": [(0.42, -0.04), (0.6, 0.1), (0.4, 0.15)],
               "bulb": [(0.42, -0.04), (0.55, 0.03), (0.6, 0.12), (0.5, 0.18), (0.4, 0.16)],
               "button": [(0.38, -0.02), (0.47, 0.06), (0.39, 0.13)]}[nose]
        outline = [(-0.32, -0.38), (-0.05, -0.52), (0.24, -0.46), (0.36, -0.24), (0.37, -0.08)] + tip + \
                  [(0.36, 0.24), (0.3, 0.4), (0.12, 0.5), (-0.12, 0.47), (-0.3, 0.3), (-0.38, 0.0)]
        self.part([P(*q) for q in outline], skin, n=6)
        if hair and hair_style != "bald":
            cap = [(-0.42, 0.18), (-0.4, -0.3), (-0.1, -0.58), (0.22, -0.52), (0.36, -0.3), (0.12, -0.3), (-0.06, -0.18),
                   (-0.18, 0.02)] if hair_style == "cap" else \
                  [(-0.46, 0.42), (-0.44, -0.3), (-0.1, -0.6), (0.26, -0.5), (0.4, -0.22), (0.1, -0.26), (-0.12, -0.1), (-0.2, 0.42)]
            self.part([P(*q) for q in cap], hair, n=6)
        ex, ey = P(0.2, -0.06)
        if eye == "dot": self.dot(ex, ey, h * 0.035)
        else: self.line([P(0.13, -0.07), P(0.2, -0.03), P(0.27, -0.07)], w=self.w * 0.8)
        if ear: self.line([P(-0.06, -0.04), P(-0.14, 0.0), P(-0.12, 0.1), P(-0.04, 0.12)], w=self.w * 0.8)
        if mouth == "dash": self.line([P(0.24, 0.28), P(0.34, 0.27)], w=self.w * 0.8)
        elif mouth == "smile": self.line([P(0.2, 0.25), P(0.27, 0.3), P(0.34, 0.26)], w=self.w * 0.8)
        elif mouth == "open":
            self.part([P(0.22, 0.24), P(0.36, 0.22), P(0.33, 0.33), P(0.24, 0.32)], self.s.ink, smooth=False)
            self.part([P(0.25, 0.235), P(0.34, 0.225), P(0.335, 0.26), P(0.255, 0.265)], "#FFFFFF", smooth=False, line=False)

    def box(self, x0, y0, x1, y1, fill, r=1.0, **kw):
        """Rounded-corner rectangle, filled and outlined."""
        return self.part(self.rounded([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], r), fill, smooth=False, **kw)

    @staticmethod
    def capsule(a, b, w, n=6):
        """Outline of a sausage from a to b, width w, round ends (fingers, arms, straws, cables)."""
        a, b = np.array(a, float), np.array(b, float); d = b - a; L = np.linalg.norm(d) or 1e-9
        u = d / L; v = np.array([-u[1], u[0]]); r = w / 2
        th0 = math.atan2(v[1], v[0])
        cap_b = [tuple(b + r * np.array([math.cos(th0 - math.pi * t / n), math.sin(th0 - math.pi * t / n)])) for t in range(n + 1)]
        cap_a = [tuple(a + r * np.array([math.cos(th0 + math.pi - math.pi * t / n), math.sin(th0 + math.pi - math.pi * t / n)])) for t in range(n + 1)]
        return cap_b + cap_a

    # ---------- figures
    def hand(self, x, y, angle=0.0, size=6.0, skin="#9CD1FC", fingers=4, spread=0.0, nails=None, lengths=None,
             thumb=True, thumb_side=1, curl=None):
        """A big cartoon hand: the palm first, then separate sausage fingers drawn OVER it (each outlined, so
        they read as fingers, not a mitt), then the thumb. (x, y) = wrist, angle = finger direction (deg,
        0 = right, 90 = down), size = palm length. nails = colour of ball tips. curl = per-finger 0..1 (0 straight,
        1 folded to a knuckle). thumb_side = +1/-1 picks which side the thumb sits on."""
        a = math.radians(angle); ux, uy = math.cos(a), math.sin(a); vx, vy = -uy, ux
        P = lambda u, v: (x + ux * u * size + vx * v * size, y + uy * u * size + vy * v * size)
        fw = 0.27 if fingers <= 4 else 0.22
        lengths = lengths or [0.62, 0.7, 0.66, 0.52, 0.45][:fingers]
        curl = curl or [0] * fingers
        palm = self.rounded([P(0, -0.42), P(0.62, -0.5), P(0.62, 0.5), P(0, 0.42)], 0.18 * size)
        self.part(palm, skin, smooth=False)
        span = 0.5 - fw / 2
        for i, L in enumerate(lengths):
            v = -span + i * (2 * span / max(1, fingers - 1)) if fingers > 1 else 0
            sp = spread * (i - (fingers - 1) / 2) * 0.18
            L = L * (1 - 0.6 * curl[i])
            base, tip = P(0.5, v), P(0.5 + L, v + sp * L)
            self.part(self.capsule(base, tip, fw * size), skin, smooth=False)
            if nails:
                tx, ty = P(0.5 + L - fw * 0.35, v + sp * L)
                self.part(ellipse_pts(tx, ty, fw * size * 0.42, fw * size * 0.42, n=8), nails)
        if thumb:
            s_ = thumb_side
            self.part(self.capsule(P(0.25, s_ * 0.36), P(0.6, s_ * 0.72), fw * 1.05 * size), skin, smooth=False)

    def mitt(self, x, y, angle=0.0, size=6.0, skin="#B57B71", fingers=4, lengths=None, spread=0.0, thumb=True,
             thumb_side=-1, thumb_len=0.42, lines=True, w=None):
        """THE hand of the look: palm + fingers + thumb as ONE outlined silhouette, the fingers split only by short
        interior lines (never outlined one by one: that reads as a fake rubber glove).
        (x, y) = wrist, angle = finger direction (deg, 0 = right, 90 = down), size = palm width across the fingers.
        spread 0 = fingers touching, laid in parallel (a GRIP: draw it AFTER the held object so the fingers lie over
        it); 10..25 = an open, relaxed hand. lengths = per finger, x size (default a natural 0.62/0.7/0.66/0.55).
        thumb_side = -1/+1 which edge the thumb grows from. For a back hand behind an object, draw it BEFORE the
        object and let only the fingertips show past its edge. Returns the outline (sheet coords) for clipping."""
        a = math.radians(angle); ux, uy = math.cos(a), math.sin(a); vx, vy = -uy, ux
        H = size; fw = H / fingers; Pl = H * 0.55
        lengths = lengths or [0.62, 0.7, 0.66, 0.55, 0.5][:fingers]
        if thumb_side > 0: lengths = lengths[::-1]
        Q = lambda u, v: (x + u * ux + v * vx, y + u * uy + v * vy)
        pts, clefts = [Q(0, H * 0.42)], []
        k = min(1.0, spread / 15.0)
        for i in range(fingers):                                   # i = 0 at v = +H/2, walking to v = -H/2
            vc = H / 2 - fw * (i + 0.5); L = lengths[i] * H
            da = math.radians(spread * ((fingers - 1) / 2 - i) * 0.9)
            du, dv = math.cos(da), math.sin(da)
            bu, bv = Pl, vc
            nu, nv = -dv, du                                       # finger normal (toward +v)
            r = fw * 0.5 * (0.98 - 0.25 * k)
            tu, tv = bu + du * (L - r), bv + dv * (L - r)
            if i == 0: pts += [(Q(bu * 0.75, vc + fw / 2))]
            for t in np.linspace(0, math.pi, 6):                    # round tip from the +v side to the -v side
                pts.append(Q(tu + nu * r * math.cos(t) + du * r * math.sin(t), tv + nv * r * math.cos(t) + dv * r * math.sin(t)))
            if i < fingers - 1:
                L2 = lengths[i + 1] * H
                depth = (1 - k) * (min(L, L2) - fw * 0.55) + k * H * 0.12
                cl = (Pl + depth, vc - fw / 2)
                pts.append(Q(*cl)); clefts.append(cl)
        vt = -H / 2
        if thumb:
            s_ = thumb_side
            tl = thumb_len * H; tw = fw * 1.45
            ta = math.radians(-48 if s_ < 0 else 48)
            b0 = (Pl * 0.75, vt if s_ < 0 else H / 2)
            tip = (b0[0] + math.cos(ta) * tl, b0[1] + math.sin(ta) * tl)
            if s_ < 0:
                pts.append(Q(Pl * 0.85, vt))
                for t in np.linspace(0, math.pi, 5):
                    nx_, ny_ = -math.sin(ta), math.cos(ta)
                    pts.append(Q(tip[0] - nx_ * tw * 0.5 * math.cos(t) + math.cos(ta) * tw * 0.5 * math.sin(t),
                                 tip[1] - ny_ * tw * 0.5 * math.cos(t) + math.sin(ta) * tw * 0.5 * math.sin(t)))
                pts.append(Q(Pl * 0.2, vt - tw * 0.3))
        pts.append(Q(0, -H * 0.42))
        if thumb and thumb_side > 0:                               # thumb on the +v edge: insert before the start
            ta = math.radians(48); tl = thumb_len * H; tw = fw * 1.45
            b0 = (Pl * 0.75, H / 2); tip = (b0[0] + math.cos(ta) * tl, b0[1] + math.sin(ta) * tl)
            th = [Q(Pl * 0.2, H / 2 + tw * 0.3)]
            for t in np.linspace(math.pi, 0, 5):
                nx_, ny_ = -math.sin(ta), math.cos(ta)
                th.append(Q(tip[0] - nx_ * tw * 0.5 * math.cos(t) + math.cos(ta) * tw * 0.5 * math.sin(t),
                            tip[1] - ny_ * tw * 0.5 * math.cos(t) + math.sin(ta) * tw * 0.5 * math.sin(t)))
            th.append(Q(Pl * 0.85, H / 2))
            pts = [pts[0]] + th + pts[1:]
        self.part(pts, skin, smooth=True, n=4, w=w)
        if lines:
            for cu, cv in clefts:                                  # interior finger splits, stopping short of the palm
                self.line([Q(cu, cv), Q(Pl - H * 0.08 * (1 - k), cv)], w=(w or self.w) * 0.85)
        return self.s.place(pts)

    def face(self, cx, cy, s=6.0, eyes="closed", mouth="smile", nose=True, skin=None, cheeks=None):
        """Minimal face features at (cx, cy), s = head width. eyes: closed | dots | wide; mouth: smile | dash | o | grin."""
        e = s * 0.2; ey = cy - s * 0.05
        for sx in (-1, 1):
            x = cx + sx * e
            if eyes == "closed": self.line([(x - s * 0.08, ey), (x, ey + s * 0.05), (x + s * 0.08, ey)], w=self.w * 0.8)
            elif eyes == "dots": self.dot(x, ey, s * 0.035)
            else: self.part(ellipse_pts(x, ey, s * 0.07, s * 0.09, n=8), "#FFFFFF"); self.dot(x, ey, s * 0.03)
        if nose: self.line([(cx + s * 0.02, cy - s * 0.02), (cx + s * 0.07, cy + s * 0.12), (cx, cy + s * 0.14)], w=self.w * 0.8)
        my = cy + s * 0.26
        if mouth == "smile": self.line([(cx - s * 0.1, my), (cx, my + s * 0.05), (cx + s * 0.1, my)], w=self.w * 0.8)
        elif mouth == "dash": self.line([(cx - s * 0.06, my), (cx + s * 0.06, my)], w=self.w * 0.8)
        elif mouth == "o": self.part(ellipse_pts(cx, my, s * 0.05, s * 0.07, n=8), self.s.ink)
        elif mouth == "grin":
            self.part([(cx - s * 0.12, my - s * 0.02), (cx + s * 0.12, my - s * 0.02), (cx, my + s * 0.1)], "#FFFFFF")
        if cheeks:
            for sx in (-1, 1): self.s.flat(ellipse_pts(cx + sx * s * 0.3, cy + s * 0.15, s * 0.07, s * 0.045, n=8), cheeks)


# ---------- analogue finish
def texture(src, dst, seed=3, noise=7.0, dust=0, flecks=0, fade=0.04, ink=INK, paper="#FEF7E6"):
    """Grain on every fill and a slight fade toward the paper. Optional: dark dust dots (dust=1/9000) and white scratch flecks
    (flecks=1/30000), off by default: scattered on faces and empty areas they read as dirt.
    Densities are per pixel (resolution independent). Writes dst (PNG or JPEG by extension)."""
    from PIL import Image, ImageDraw
    rng = np.random.default_rng(seed)
    im = Image.open(src).convert("RGB"); W, H = im.size
    a = np.asarray(im, dtype=np.float32)
    pc = np.array([int(paper[i:i + 2], 16) for i in (1, 3, 5)], dtype=np.float32)
    a = a * (1 - fade) + pc * fade                                     # faded hues
    a += rng.normal(0, noise, (H, W, 1)).astype(np.float32)            # mono grain
    out = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(out)
    u = W / 2400.0                                                     # scale marks with resolution
    ic = tuple(int(ink[i:i + 2], 16) for i in (1, 3, 5))
    for _ in range(int(W * H * dust)):
        x, y = rng.uniform(0, W), rng.uniform(0, H); r = rng.uniform(1.0, 2.6) * u
        d.ellipse([x - r, y - r * rng.uniform(0.6, 1), x + r, y + r], fill=ic)
    for _ in range(int(W * H * flecks)):
        x, y = rng.uniform(0, W), rng.uniform(0, H); L = rng.uniform(4, 14) * u; t = rng.uniform(0, math.pi)
        c = rng.uniform(-0.4, 0.4)
        pts = [(x + math.cos(t + c * k) * L * k / 3, y + math.sin(t + c * k) * L * k / 3) for k in range(4)]
        d.line(pts, fill=(255, 255, 250), width=max(1, int(1.3 * u)))
    out.save(dst, quality=95) if dst.lower().endswith((".jpg", ".jpeg")) else out.save(dst)
    return dst


def _selftest():
    import os, tempfile
    from PIL import Image
    s = Sheet(60, 40, paper="#FEF7E6", ink=INK, hand=0.3, seed=2)
    p = Pop(s, line=0.6)
    cup = [(10, 10), (24, 10), (23, 30), (11, 30)]
    p.part(cup, "#FE8A76", smooth=False)
    p.stripes(cup, ["#FE8A76", "#9CD1FC", "#FEF7E6"], n=5, smooth=False)
    p.plane([(10, 30), (24, 30), (24, 32), (10, 32)])
    p.ball(40, 18, 8, "#FDE8BA", band="#FEF7E6")
    p.hand(30, 34, angle=-90, size=4, skin="#84B291", nails="#FE8A76")
    p.face(52, 32, 8)
    p.sparkle(55, 6, 2.5, "#2D1D1B")
    svg = s.svg()
    ok = []
    ok.append(("clip groups emitted", svg.count("<clipPath") == 2))              # stripes + ball band
    ok.append(("no taper: even line", "fill=\"#2D1D1B\"" in svg))
    d = tempfile.mkdtemp(); base = os.path.join(d, "t")
    s.save(base, px=600)
    img = np.asarray(Image.open(base + ".png").convert("RGB")).astype(int)
    # stripes clipped: pixel just outside the cup (x=8mm) stays paper
    px = lambda x, y: img[int(y * 10), int(x * 10)]
    ok.append(("stripes clipped to shape", abs(px(8, 20) - np.array([254, 247, 230])).sum() < 12))
    ok.append(("stripe colour inside", any(abs(px(17, y) - np.array([156, 209, 252])).sum() < 30 for y in np.arange(11, 29, 0.5))))
    ok.append(("band clipped inside ball", abs(px(40, 24.5) - np.array([254, 247, 230])).sum() < 20))
    ok.append(("ink plane solid", img[int(31 * 10), int(17 * 10)].sum() < 150))
    texture(base + ".png", base + "_t.png", seed=1)
    t = np.asarray(Image.open(base + "_t.png").convert("RGB")).astype(int)
    hf = lambda a: np.abs(np.diff(a.mean(2), axis=1)).mean()                  # pixel-to-pixel roughness
    ok.append(("texture adds grain", hf(t) > hf(img) + 2))
    for name, v in ok: print(("PASS " if v else "FAIL ") + name)
    assert all(v for _, v in ok)
    print(f"pop selftest: {len(ok)}/{len(ok)}")


if __name__ == "__main__":
    _selftest()
