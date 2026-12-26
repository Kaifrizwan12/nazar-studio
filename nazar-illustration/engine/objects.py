"""objects.py: generic object FAMILIES for the pop-line look (pop.py), so a series of hundreds of everyday
objects is built from rules, not hand-coded one by one.

Every builder draws at a LOCAL origin: (0, 0) = centre of the object's base (it stands there), y up is negative.
Size is the object's height `h` (mm). Each returns its footprint (x0, y0, x1, y1) in local units for packing.
Place it with sheet.group(x, y, rot=..., scale=...).

Rules baked in (from the pop-line study):
  lumpy outlines (no ruler edges) · one solid-ink side plane · cream band/arc on round things · white pill shine
  · max ~4 colours per object · ONE gag (a face, a pose, a scale joke) + ONE 'after-state' trace (steam, stain,
  crumbs, drips, motion, zzz, confetti) per object · heavier line on stand-alone spots.

Families: vessel (mug, cup, glass, bottle, pot, can) · books · phone · laptop · cards · plant · shoe · party ·
figure (lying, camera). Traces: steam, stain, crumbs, drips, motion, sweat, zzz, confetti, sparkles.
"""
import math, sys
from ink import ellipse_pts as E

PAL = dict(cream="#FEF7E6", sky="#9CD1FC", pink="#FEC5D4", coral="#FE8A76", sage="#84B291", butter="#FDE8BA",
           slate="#899DB6", cocoa="#B57B71", ink="#2D1D1B", white="#FFFFFF", mustard="#F6C85F", cobalt="#5C94B5",
           lilac="#B9A3E3", wine="#C2455A", bottle="#5E9E7E", mud="#8A6A55", skin="#F2C9A0", hair="#4A2E26",
           mint="#DAFFDE", skin2="#B57B71")


class Kit:
    def __init__(self, pop, pal=None):
        self.p, self.s = pop, pop.s
        self.c = dict(PAL, **(pal or {}))

    # ------------------------------------------------------------------ traces (after-state + fillers)
    def steam(self, x, y, k=1.0):
        p = self.p; p.puff(x, y, 3.6 * k); p.puff(x - 4 * k, y - 6 * k, 2.6 * k); p.puff(x + 1 * k, y - 10.5 * k, 1.8 * k)

    def stain(self, x, y, rx, colour=None):
        self.p.part(E(x, y, rx, rx * 0.26, 12), colour or self.c["mud"], line=False)

    def crumbs(self, x, y, n=3, colour=None, spread=4):
        for i in range(n):
            self.p.part(E(x + (i - n / 2) * spread * 0.7, y - (i % 2) * 1.2, 0.9, 0.7, 6), colour or self.c["mustard"], w=0.5)

    def drips(self, pts, colour=None, r=1.2):
        for x, y in pts:
            self.p.part([(x, y - r * 1.6), (x + r, y + r * 0.2), (x, y + r), (x - r, y + r * 0.2)], colour or self.c["sky"], w=0.6)

    def motion(self, x, y, n=3, gap=3.5, L=3.0, side=-1):
        for k in range(n): self.p.line([(x, y + k * gap), (x + side * (L - k * 0.4), y + k * gap)])

    def sweat(self, pts):
        self.drips(pts, self.c["white"], 1.6)

    def zzz(self, x, y, k=1.0):
        from shelf import write
        for i, sz in enumerate((2.2, 2.9, 3.6)):
            write(self.p, x + i * 3.0 * k, y - i * 3.8 * k, "z", size=sz * k, w=self.p.w * 0.8)

    def confetti(self, x0, y0, x1, y1, n=12):
        cols = [self.c[c] for c in ("coral", "sky", "mustard", "sage", "pink", "lilac")]
        r = self.p.rng
        for i in range(n):
            x, y = r.uniform(x0, x1), r.uniform(y0, y1); a = r.uniform(0, 180)
            if i % 3 == 0: self.p.part(E(x, y, 0.9, 0.9, 6), cols[i % 6], w=0.45)
            else:
                dx, dy = math.cos(math.radians(a)) * 1.4, math.sin(math.radians(a)) * 1.4
                self.p.part([(x - dx - dy * 0.4, y - dy + dx * 0.4), (x + dx - dy * 0.4, y + dy + dx * 0.4),
                             (x + dx + dy * 0.4, y + dy - dx * 0.4), (x - dx + dy * 0.4, y - dy - dx * 0.4)], cols[i % 6], smooth=False, w=0.45)

    def sparkles(self, pts, colour=None):
        for x, y, r in pts: self.p.sparkle(x, y, r, colour or self.c["mustard"])

    # ------------------------------------------------------------------ vessels
    def vessel(self, kind="mug", h=30.0, col=None, face=None, fill=None, steam=False, stain=False, spoon=False, lip=False):
        """kind: mug | cup | glass | bottle | pot | can. face: None | 'bliss' | 'tipsy' | 'sad' | 'o'.
        fill: drink colour. lip: lipstick mark on the rim (an after-state trace)."""
        p, c, L = self.p, self.c, self.p.lumpy
        col = col or c["coral"]
        if kind in ("mug", "cup"):
            w = h * (0.95 if kind == "mug" else 1.2); top = -h if kind == "mug" else -h * 0.7
            if stain: self.stain(0, 0.4, w * 0.62)
            if kind == "cup": p.part(E(0, 0, w * 0.75, h * 0.09, 12), col)
            hx = w / 2
            handle = [(hx - 1, top * 0.82), (hx + w * 0.3, top * 0.85), (hx + w * 0.37, top * 0.5), (hx + w * 0.18, top * 0.2),
                      (hx - 1, top * 0.2), (hx - 1, top * 0.36), (hx + w * 0.17, top * 0.4), (hx + w * 0.2, top * 0.62), (hx - 1, top * 0.62)]
            p.part(handle, col)
            body = L([(-w / 2, top), (w / 2, top), (w * 0.46, -0.2), (-w * 0.46, -0.2)], r=h * 0.16, bulge=0.035)
            p.part(body, col, smooth=False)
            p.plane([(w * 0.32, top + 1.5), (w / 2, top + 0.6), (w * 0.46, -0.6), (w * 0.3, -0.4)])
            p.part(E(0, top, w / 2, h * 0.12, 12), c["cream"])
            p.part(E(0, top + h * 0.02, w * 0.41, h * 0.085, 12), fill or c["cocoa"])
            if spoon: p.part(p.capsule((w * 0.12, top), (w * 0.32, top - h * 0.45), h * 0.07), c["slate"], smooth=False)
            if lip: p.part(E(-w * 0.3, top + h * 0.05, h * 0.07, h * 0.04, 8), c["coral"], w=0.5)
            p.pill(-w * 0.34, top + h * 0.22, h * 0.17, -85)
            if face: self._face(-w * 0.04, top * 0.48, w * 0.5, face)
            if steam: self.steam(-w * 0.1, top - h * 0.2, h / 28)
            return (-w / 2, top - (h * 0.6 if steam else h * 0.15), w / 2 + w * 0.37, 1)
        if kind == "glass":
            w = h * 0.5
            if stain: self.stain(0, 0.3, w * 0.75, c["wine"])
            p.part(L([(-w / 2, -h), (w / 2, -h), (w * 0.4, -h * 0.55), (-w * 0.4, -h * 0.55)], r=w * 0.28, bulge=0.04), c["white"], smooth=False)
            if fill: p.part(L([(-w * 0.46, -h * 0.78), (w * 0.46, -h * 0.78), (w * 0.4, -h * 0.56), (-w * 0.4, -h * 0.56)], r=w * 0.2, bulge=0.03), fill, smooth=False)
            p.part([(-w * 0.06, -h * 0.56), (w * 0.06, -h * 0.56), (w * 0.06, -h * 0.06), (-w * 0.06, -h * 0.06)], c["white"], smooth=False)
            p.part(E(0, -h * 0.04, w * 0.42, h * 0.05, 10), c["white"])
            if lip: p.part(E(-w * 0.25, -h * 0.98, h * 0.06, h * 0.035, 8), c["coral"], w=0.5)
            p.pill(-w * 0.3, -h * 0.88, h * 0.1, -80)
            return (-w / 2, -h, w / 2, 1)
        if kind == "bottle":
            w = h * 0.42
            if stain: self.stain(w * 0.9, 0.3, w * 0.5, c["wine"])
            p.part(L([(-w * 0.17, -h), (w * 0.17, -h), (w * 0.18, -h * 0.62), (-w * 0.18, -h * 0.62)], r=1, bulge=0.02), col, smooth=False)
            p.part(L([(-w / 2, -h * 0.64), (w / 2, -h * 0.64), (w * 0.52, -0.2), (-w * 0.52, -0.2)], r=w * 0.24, bulge=0.035), col, smooth=False)
            p.plane([(w * 0.3, -h * 0.6), (w * 0.5, -h * 0.6), (w * 0.52, -0.6), (w * 0.32, -0.6)])
            p.part(L([(-w * 0.42, -h * 0.45), (w * 0.4, -h * 0.45), (w * 0.4, -h * 0.17), (-w * 0.42, -h * 0.17)], r=1.2, bulge=0.02), c["cream"], smooth=False)
            p.part(L([(-w * 0.2, -h * 1.03), (w * 0.2, -h * 1.03), (w * 0.2, -h * 0.92), (-w * 0.2, -h * 0.92)], r=0.8), c["coral"], smooth=False)
            p.pill(-w * 0.36, -h * 0.55, h * 0.1, -85)
            if face: self._face(-w * 0.02, -h * 0.31, w * 0.62, face)
            return (-w / 2, -h * 1.03, w / 2, 1)
        if kind == "pot":
            w = h * 1.5
            p.part(p.capsule((-w / 2 - h * 0.18, -h * 0.62), (-w / 2 + 1, -h * 0.62), h * 0.14), c["ink"], smooth=False)
            p.part(p.capsule((w / 2 - 1, -h * 0.62), (w / 2 + h * 0.18, -h * 0.62), h * 0.14), c["ink"], smooth=False)
            p.part(L([(-w / 2, -h * 0.75), (w / 2, -h * 0.75), (w * 0.47, -0.2), (-w * 0.47, -0.2)], r=h * 0.12, bulge=0.03), col, smooth=False)
            p.plane([(w * 0.33, -h * 0.72), (w / 2, -h * 0.72), (w * 0.47, -0.6), (w * 0.31, -0.6)])
            with self.s.group(0, 0, rot=-12, pivot=(-w * 0.4, -h * 0.8)):                     # lid ajar
                p.part(E(0, -h * 0.82, w * 0.5, h * 0.1, 12), c["slate"]); p.part(E(0, -h * 0.94, h * 0.1, h * 0.06, 8), c["ink"])
            if face: self._face(-w * 0.05, -h * 0.4, w * 0.4, face)
            if steam: self.steam(w * 0.28, -h * 1.0, h / 26); self.steam(-w * 0.15, -h * 1.05, h / 34)
            return (-w / 2 - h * 0.2, -h * 1.5, w / 2 + h * 0.2, 1)
        if kind == "can":
            w = h * 0.55
            p.part(L([(-w / 2, -h), (w / 2, -h), (w / 2, -0.2), (-w / 2, -0.2)], r=w * 0.18, bulge=0.02), col, smooth=False)
            p.plane([(w * 0.3, -h + 1), (w / 2, -h + 1), (w / 2, -0.8), (w * 0.3, -0.8)])
            p.part(E(0, -h, w / 2, h * 0.08, 10), c["slate"])
            p.part(p.capsule((w * 0.05, -h), (w * 0.3, -h * 1.45), h * 0.07), c["pink"], smooth=False)
            if face: self._face(-w * 0.05, -h * 0.5, w * 0.55, face)
            return (-w / 2, -h * 1.45, w / 2, 1)
        raise ValueError(kind)

    def wine(self, h=40.0):
        """Friends-over pair: a tipsy bottle leaning on its glass (lipstick on the rim), a wine ring on the table."""
        self.stain(h * 0.28, 0.4, h * 0.3, self.c["wine"])
        with self.s.group(h * 0.32, 0):
            self.vessel("glass", h * 0.55, fill=self.c["wine"], lip=True)
        with self.s.group(-h * 0.08, 0, rot=-9, pivot=(0, 0)):
            self.vessel("bottle", h, col=self.c["bottle"], face="tipsy")
        return (-h * 0.3, -h * 1.05, h * 0.47, 1)

    def _face(self, x, y, size, mood):
        p, c = self.p, self.c
        eyes, mouth = {"bliss": ("closed", "smile"), "tipsy": ("closed", "smile"), "sad": ("dots", "dash"),
                       "o": ("closed", "o"), "wink": ("dots", "smile")}.get(mood, ("dots", "smile"))
        p.face(x, y, size, eyes=eyes, mouth=mouth, nose=False, cheeks=c["pink"] if mood in ("bliss", "tipsy", "o") else None)
        if mood == "sad": p.line([(x - size * 0.1, y + size * 0.3), (x, y + size * 0.25), (x + size * 0.1, y + size * 0.3)], w=p.w * 0.8)

    # ------------------------------------------------------------------ slabs
    def books(self, n=3, w=30.0, cols=None, ribbon=True, wobble=2.5, face_top=None):
        """A stack of n books lying flat (each offset a little: they never line up)."""
        p, c, L = self.p, self.c, self.p.lumpy
        cols = cols or [c["cobalt"], c["coral"], c["sage"], c["lilac"], c["mustard"]]
        y = 0.0; r = p.rng
        for i in range(n):
            th = w * r.uniform(0.16, 0.22); dx = r.uniform(-wobble, wobble); ww = w * r.uniform(0.85, 1.0)
            x0, x1 = -ww / 2 + dx, ww / 2 + dx
            p.part(L([(x0, y - th), (x1, y - th), (x1, y), (x0, y)], r=th * 0.2, bulge=0.01), cols[i % len(cols)], smooth=False)
            p.part(L([(x1 - th * 0.9, y - th * 0.78), (x1 - 0.5, y - th * 0.78), (x1 - 0.5, y - th * 0.22), (x1 - th * 0.9, y - th * 0.22)], r=0.5), c["cream"], smooth=False, w=0.5)
            p.line([(x1 - th * 0.75, y - th / 2), (x1 - 1.0, y - th / 2)], w=0.45)
            if ribbon and i == n - 1: p.part([(x0 + ww * 0.3, y - 0.3), (x0 + ww * 0.3 + 1.6, y - 0.3), (x0 + ww * 0.3 + 1.6, y + th * 0.6), (x0 + ww * 0.3 + 0.8, y + th * 0.4), (x0 + ww * 0.3, y + th * 0.6)], c["coral"], smooth=False, w=0.45)
            y -= th
        if face_top: self._face(0, y - w * 0.18, w * 0.4, face_top)
        return (-w / 2 - wobble, y, w / 2 + wobble, 1)

    def phone(self, h=36.0, notes=5, badge="99+", sweat=True, crack=True, cable=True):
        p, c, L = self.p, self.c, self.p.lumpy
        w = h * 0.52
        if cable: p.line([(0, -1), (w * 0.5, 1), (w * 1.1, -0.5)], w=p.w); p.part(L([(w * 1.05, -3.5), (w * 1.25, -3.5), (w * 1.25, 1), (w * 1.05, 1)], r=0.6), c["white"], smooth=False, w=0.7)
        p.part(L([(-w / 2, -h), (w / 2, -h), (w / 2, 0), (-w / 2, 0)], r=w * 0.18, bulge=0.012), c["ink"], smooth=False)
        p.part(L([(-w * 0.41, -h * 0.94), (w * 0.41, -h * 0.94), (w * 0.41, -h * 0.06), (-w * 0.41, -h * 0.06)], r=w * 0.1, bulge=0.01), c["sky"], smooth=False)
        for i in range(notes):
            y = -h * 0.86 + i * h * 0.16
            col = (c["white"], c["butter"], c["white"], c["pink"], c["white"])[i % 5]
            p.part(L([(-w * 0.35, y), (w * 0.35, y), (w * 0.35, y + h * 0.12), (-w * 0.35, y + h * 0.12)], r=1.2, bulge=0.01), col, smooth=False, w=0.5)
            p.dot(-w * 0.24, y + h * 0.06, h * 0.022, c["coral"]); p.line([(-w * 0.14, y + h * 0.045), (w * 0.2 - (i % 3) * w * 0.08, y + h * 0.045)], w=0.45)
        if crack: p.line([(w * 0.41, -h * 0.17), (w * 0.24, -h * 0.13), (w * 0.3, -h * 0.09), (w * 0.15, -h * 0.06)], colour=c["white"], w=0.55)
        p.pill(-w * 0.45, -h * 0.6, h * 0.14, -90)
        if badge:
            p.ball(w * 0.5, -h, h * 0.14, c["coral"], light=None)
            from shelf import write, ink_w
            sz = h * 0.08; write(p, w * 0.5 - ink_w(p, badge, sz) / 2, -h - sz / 2, badge, size=sz, colour=c["white"], w=p.w * 0.6)
        if sweat: self.sweat([(-w * 0.85, -h * 0.75), (-w * 0.95, -h * 0.4), (w * 0.95, -h * 0.5)])
        return (-w * 0.95, -h * 1.15, w * 1.25, 1)

    def laptop(self, w=40.0, screen=None, sticker=True):
        """3/4 open laptop: base parallelogram with key grid, lid up, the screen shows `screen` (callable gets
        the screen box) for mirror gags."""
        p, c, L = self.p, self.c, self.p.lumpy
        d = w * 0.32
        base = [(-w / 2, 0), (w / 2, 0), (w / 2 + d * 0.5, -d), (-w / 2 + d * 0.5, -d)]
        p.part(base, c["slate"], smooth=False)
        p.plane([(-w / 2, 0), (w / 2, 0), (w / 2, 1.4), (-w / 2, 1.4)])
        for j in range(3):                                                    # key rows as line grid
            t = 0.25 + j * 0.2
            p.line([(-w / 2 + d * 0.5 * t + w * 0.08, -d * t), (w / 2 + d * 0.5 * t - w * 0.08, -d * t)], w=0.45)
        p.part(L([(-w * 0.1 + d * 0.1, -d * 0.12), (w * 0.12 + d * 0.1, -d * 0.12), (w * 0.12 + d * 0.06, -d * 0.04), (-w * 0.1 + d * 0.06, -d * 0.04)], r=0.4), c["cream"], smooth=False, w=0.45)
        lid = [(-w / 2 + d * 0.5, -d), (w / 2 + d * 0.5, -d), (w / 2 + d * 0.35, -d - w * 0.66), (-w / 2 + d * 0.35, -d - w * 0.66)]
        p.part(lid, c["slate"], smooth=False)
        scr = [(-w / 2 + d * 0.5 + 2, -d - 2), (w / 2 + d * 0.5 - 2, -d - 2), (w / 2 + d * 0.35 - 2, -d - w * 0.66 + 2), (-w / 2 + d * 0.35 + 2, -d - w * 0.66 + 2)]
        p.part(scr, c["sky"], smooth=False)
        if screen: screen(scr)
        else:                                                                  # default gag: the laptop is asleep too
            sx = sum(q[0] for q in scr) / 4; sy = sum(q[1] for q in scr) / 4
            p.face(sx, sy, w * 0.32, eyes="closed", mouth="o", nose=False)
            from shelf import write
            write(p, sx + w * 0.2, sy - w * 0.2, "z", size=w * 0.07, w=p.w * 0.7); write(p, sx + w * 0.28, sy - w * 0.3, "z", size=w * 0.09, w=p.w * 0.7)
            p.part(L([(w / 2 + d * 0.3 - w * 0.18, -d - w * 0.62), (w / 2 + d * 0.3 - w * 0.02, -d - w * 0.64), (w / 2 + d * 0.3 - w * 0.03, -d - w * 0.47), (w / 2 + d * 0.3 - w * 0.19, -d - w * 0.46)], r=0.4), c["mustard"], smooth=False, w=p.w * 0.7)
        return (-w / 2, -d - w * 0.66, w / 2 + d * 0.5, 2)

    def cards(self, h=28.0, wink=True, runaway=True, chips=True):
        p, c, L = self.p, self.c, self.p.lumpy
        w = h * 0.62; pv = (0, h * 0.35)
        for rot in (-30, -15, 0):
            with self.s.group(0, 0, rot=rot, pivot=pv):
                card = L([(-w / 2, -h), (w / 2, -h), (w / 2, 0), (-w / 2, 0)], r=w * 0.12, bulge=0.02)
                p.part(card, c["white"], smooth=False)
                inner = L([(-w * 0.38, -h * 0.92), (w * 0.38, -h * 0.92), (w * 0.38, -h * 0.08), (-w * 0.38, -h * 0.08)], r=w * 0.06, bulge=0.015)
                p.part(inner, c["cobalt"], smooth=False); p.checker(inner, c["sky"], None, cell=h * 0.1, angle=45, smooth=False)
        with self.s.group(0, 0, rot=15, pivot=pv):
            p.part(L([(-w / 2, -h), (w / 2, -h), (w / 2, 0), (-w / 2, 0)], r=w * 0.12, bulge=0.02), c["white"], smooth=False)
            p.part([(-w * 0.3, -h * 0.58), (-w * 0.15, -h * 0.84), (0, -h * 0.68), (w * 0.15, -h * 0.84), (w * 0.3, -h * 0.58)], c["mustard"], smooth=False)
            p.part(E(0, -h * 0.42, h * 0.17, h * 0.18), c["pink"])
            if wink: p.line([(-h * 0.1, -h * 0.44), (-h * 0.04, -h * 0.445)], w=0.6); p.dot(h * 0.07, -h * 0.445, 0.55)
            p.line([(-h * 0.06, -h * 0.34), (0, -h * 0.31), (h * 0.06, -h * 0.34)], w=0.6)
            p.part([(-w * 0.28, -h * 0.2), (w * 0.28, -h * 0.2), (w * 0.36, -h * 0.02), (-w * 0.36, -h * 0.02)], c["coral"], smooth=False)
        if runaway:
            with self.s.group(w * 1.05, -h * 0.25, rot=8):
                p.part(L([(-w * 0.35, -h * 0.55), (w * 0.35, -h * 0.55), (w * 0.35, 0), (-w * 0.35, 0)], r=w * 0.1), c["white"], smooth=False)
                p.part([(0, -h * 0.43), (w * 0.17, -h * 0.27), (0, -h * 0.12), (-w * 0.17, -h * 0.27)], c["coral"], smooth=False)
                for x in (-w * 0.15, w * 0.15):
                    p.line([(x, 0), (x - 1.2, h * 0.2)]); p.part(L([(x - 4, h * 0.18), (x - 0.4, h * 0.18), (x - 0.4, h * 0.27), (x - 4, h * 0.27)], r=0.8), c["ink"], smooth=False)
            self.motion(w * 1.5, -h * 0.65, side=1)
        if chips:
            for i in range(4):
                x = -w * 1.0 + (i % 2) * 1.0
                p.part(L([(x - h * 0.17, -i * h * 0.1 - h * 0.09), (x + h * 0.17, -i * h * 0.1 - h * 0.09), (x + h * 0.17, -i * h * 0.1), (x - h * 0.17, -i * h * 0.1)], r=1),
                       (c["coral"], c["sky"], c["mustard"], c["coral"])[i], smooth=False, w=0.7)
        return (-w * 1.25, -h * 1.15, w * 1.6, h * 0.3)

    # ------------------------------------------------------------------ living things
    def plant(self, h=40.0, pot=None, leaves=5, face="o", watering=True, puddle=True):
        p, c, L = self.p, self.c, self.p.lumpy
        pw = h * 0.6; ph = h * 0.5
        if puddle: p.part(L([(-pw * 0.8, -0.4), (pw * 0.9, -0.4), (pw, 1.4), (-pw * 0.85, 1.4)], r=1, bulge=0.08), c["sky"], w=0.7)
        top = -ph
        spread = [(-0.75, 0.62), (-0.1, 0.95), (0.6, 0.7), (-0.42, 0.45), (0.32, 0.45), (0.85, 0.35), (-0.9, 0.3)][:leaves]
        for i, (dx, up) in enumerate(spread):
            bx = (dx * 0.25) * pw; tx, ty = dx * pw * 0.95, top - up * h * 0.8
            mx, my = (bx + tx) / 2, (top + ty) / 2; Ln = math.hypot(tx - bx, ty - top); wv = h * 0.14
            nx, ny = -(ty - top) / Ln * wv, (tx - bx) / Ln * wv
            p.part([(bx, top), (mx + nx, my + ny), (tx, ty), (mx - nx, my - ny)], c["sage"])
            p.line([(bx, top + 0.5), (mx, my), (tx - (tx - bx) * 0.15, ty - (ty - top) * 0.15)], w=0.55)
        p.part(L([(-pw / 2, top + ph * 0.12), (pw / 2, top + ph * 0.12), (pw * 0.4, -0.2), (-pw * 0.4, -0.2)], r=2.2, bulge=0.03), pot or c["coral"], smooth=False)
        p.part(L([(-pw * 0.56, top), (pw * 0.56, top), (pw * 0.56, top + ph * 0.18), (-pw * 0.56, top + ph * 0.18)], r=1.3, bulge=0.02), pot or c["coral"], smooth=False)
        p.plane([(pw * 0.27, top + ph * 0.2), (pw * 0.49, top + ph * 0.2), (pw * 0.4, -0.6), (pw * 0.2, -0.6)])
        if face: self._face(-pw * 0.05, top + ph * 0.58, pw * 0.5, face)
        if watering:
            with self.s.group(pw * 0.95, top - h * 0.75, rot=-28):
                p.part(L([(0, -h * 0.1), (h * 0.36, -h * 0.1), (h * 0.36, h * 0.18), (0, h * 0.18)], r=2.4, bulge=0.03), c["mustard"], smooth=False)
                p.part([(0, -h * 0.02), (-h * 0.28, -h * 0.16), (-h * 0.3, -h * 0.1), (0, h * 0.08)], c["mustard"])
                p.plane([(h * 0.28, -h * 0.08), (h * 0.36, -h * 0.08), (h * 0.36, h * 0.17), (h * 0.28, h * 0.17)])
            self.drips([(pw * 0.25, top - h * 0.5), (pw * 0.35, top - h * 0.36), (pw * 0.15, top - h * 0.3)])
        return (-pw * 0.95, top - h * 1.0, pw * 1.5, 1.4)

    def shoe(self, w=44.0, col=None, mud=True, snail=True, lace_untied=True):
        p, c, L = self.p, self.c, self.p.lumpy
        k = w / 50.0
        X = lambda x, y: ((x - 33) * k, (y - 48) * k)
        if mud:
            for x, y, r in ((12, 50, 3), (20, 52, 1.9), (50, 51, 2.2)):
                p.part(E(*X(x, y), r * 1.4 * k, r * 0.7 * k, 10), c["mud"], w=0.7)
        up = [X(*q) for q in ((10, 45), (13, 31), (24, 26), (30, 31), (39, 33), (50, 37), (57, 43), (57, 48), (10, 48))]
        p.part(up, c["white"], n=8)
        p.part(L([X(7, 45), X(59, 45), X(59, 51.5), X(7, 51.5)], r=3 * k, bulge=0.02), col or c["coral"], smooth=False)
        p.plane([X(9, 49.6), X(57, 49.6), X(57.5, 51.5), X(8.5, 51.5)])
        for x in (20, 30, 40): p.dot(*X(x, 47.4), 0.9 * k, c["white"])
        p.part([X(25, 36), X(40, 38), X(47, 43), X(29, 43.4)], c["sky"])
        for j in range(4):
            x = 21 + j * 3.4
            p.line([X(x, 30 + j * 0.8), X(x + 4, 34 + j * 0.8)], w=0.65); p.line([X(x + 4, 30 + j * 0.8), X(x, 34 + j * 0.8)], w=0.65)
        if lace_untied: p.line([X(35.5, 34.5), X(33, 40), X(37, 44), X(33.5, 47)], w=0.7)
        p.part(L([X(10, 30), X(15.5, 28), X(16.5, 31.5), X(11.5, 33.5)], r=1), c["mustard"], smooth=False, w=0.7)
        if snail:
            p.part([X(44, 34.5), X(52.5, 34), X(54.6, 36.6), X(44, 37.2)], c["sage"])
            p.part(E(*X(47.2, 30.6), 4.6 * k, 4.4 * k, 12), c["mustard"])
            p.line([X(47.2, 30.6), X(48.8, 29.6), X(49, 31.8), X(46.8, 32.4), X(45.6, 29.8), X(47.8, 27.6)], w=0.55)
            p.line([X(53, 34.5), X(54, 30)], w=0.55); p.line([X(53.8, 34.5), X(55.8, 30.6)], w=0.55)
            p.dot(*X(54, 29.8), 0.7); p.dot(*X(55.9, 30.3), 0.7)
        self.motion(*X(2, 30), side=-1)
        return (X(0, 0)[0], X(0, 25)[1], X(60, 0)[0], X(0, 53)[1])

    def party(self, h=34.0):
        """New-year kit: striped cone hat (tipped over), a popper mid-pop, confetti."""
        p, c, L = self.p, self.c, self.p.lumpy
        with self.s.group(0, 0, rot=-18, pivot=(0, 0)):
            hat = [(-h * 0.32, 0), (h * 0.32, 0), (h * 0.02, -h * 0.95)]
            p.part(hat, c["lilac"], smooth=False)
            p.stripes(hat, [c["lilac"], c["mustard"]], n=5, smooth=False)
            p.part(L([(-h * 0.36, -h * 0.06), (h * 0.36, -h * 0.06), (h * 0.36, h * 0.03), (-h * 0.36, h * 0.03)], r=1), c["white"], smooth=False, w=0.7)
            p.ball(h * 0.02, -h * 0.98, h * 0.08, c["coral"], light=None)
            p.face(0, -h * 0.35, h * 0.32, eyes="closed", mouth="o", nose=False, cheeks=c["pink"])
        with self.s.group(h * 0.62, -h * 0.1, rot=35):
            p.part(L([(-h * 0.07, 0), (h * 0.07, 0), (h * 0.12, -h * 0.4), (-h * 0.12, -h * 0.4)], r=1), c["sky"], smooth=False)
            p.stripes(L([(-h * 0.07, 0), (h * 0.07, 0), (h * 0.12, -h * 0.4), (-h * 0.12, -h * 0.4)], r=1), [c["sky"], c["white"]], n=4, smooth=False)
        self.confetti(-h * 0.2, -h * 1.15, h * 1.1, -h * 0.5, n=16)
        self.sparkles([(h * 0.95, -h * 0.95, 2.6), (-h * 0.35, -h * 0.9, 2.0)])
        return (-h * 0.5, -h * 1.2, h * 1.15, 1)

    # ------------------------------------------------------------------ people (rare days; pose presets)
    def figure_lying(self, w=60.0, blanket=None, cat=True, phone=True):
        """Someone who stayed in bed: pillow, profile head, a blanket lump, socks out the end, cat on the shins."""
        p, c, L = self.p, self.c, self.p.lumpy
        k = w / 60.0; X = lambda x, y: (x * k, y * k)
        p.part(L([X(-30, -2), X(30, -2), X(30, 0.5), X(-30, 0.5)], r=1), c["ink"], smooth=False)
        p.part(L([X(-30, -16), X(-14, -17), X(-12, -4), X(-30, -3)], r=4 * k, bulge=0.04), c["white"], smooth=False)
        p.head(*X(-20, -14), 13 * k, 1, c["skin"], c["hair"], nose="bulb", eye="closed", mouth="smile")
        bl = [X(-15, -9), X(-2, -15), X(14, -15), X(27, -11), X(30, -3), X(-14, -2)]
        p.part(bl, blanket or c["pink"])
        for f in ((X(-2, -10), X(5, -6), X(12, -8)), (X(15, -12), X(20, -6))): p.line(list(f))
        for dy in (0, 4.4):
            sock = L([X(28, -13 + dy), X(35, -14 + dy), X(36.5, -11 + dy), X(28, -9.6 + dy)], r=1.4 * k)
            p.part(sock, c["white"], smooth=False); p.speckle(sock, n=6, r=0.3, smooth=False); p.line(sock, closed=True, smooth=False)
        if phone:
            p.part(L([X(-8, -34), X(-1, -35), X(0, -22), X(-7, -21)], r=1.6 * k), c["ink"], smooth=False)
            p.part(L([X(-7, -33), X(-1.8, -33.6), X(-1, -23), X(-6.2, -22.4)], r=0.8 * k), c["sky"], smooth=False)
            p.part(p.capsule(X(-10, -13), X(-5, -21), 4.4 * k), c["slate"], smooth=False)
            p.mitt(*X(-6.5, -18), angle=-95, size=4.6 * k, skin=c["skin"], thumb_side=1)
        if cat:
            p.part(E(*X(12, -17), 8 * k, 4.2 * k), c["coral"])
            p.part(E(*X(18, -17.5), 3.2 * k, 2.8 * k), c["coral"])
            p.part([X(16, -19), X(16.6, -22.4), X(18.2, -20)], c["coral"], smooth=False, w=0.6)
            p.part([X(18.8, -20), X(20.4, -22.4), X(20.6, -18.6)], c["coral"], smooth=False, w=0.6)
            p.part(p.capsule(X(5, -15), X(3, -4), 2.2 * k), c["coral"], smooth=False)
        self.zzz(*X(-12, -26), k)
        return (X(-31, 0)[0], X(0, -40)[1], X(37, 0)[0], 1)

    def figure_camera(self, h=60.0, shirt=None, pants=None):
        """A photographer mid-shot: profile, big hands around the camera, flash burst, one knee bent."""
        p, c, L = self.p, self.c, self.p.lumpy
        k = h / 60.0; X = lambda x, y: (x * k, y * k)
        hh = h / 6.0
        p.part(p.capsule(X(-4, -26), X(-6, -2), 6.2 * k), pants or c["cobalt"], smooth=False)
        p.part(p.capsule(X(4, -26), X(9, -14), 6.2 * k), pants or c["cobalt"], smooth=False)
        p.part(p.capsule(X(9, -14), X(6, -2), 6.2 * k), pants or c["cobalt"], smooth=False)
        p.part(L([X(-12, -2.5), X(-2, -2.5), X(-1, 0.5), X(-13, 0.5)], r=1.4 * k), c["ink"], smooth=False)
        p.part(L([X(1, -2.5), X(11, -2.5), X(12, 0.5), X(0, 0.5)], r=1.4 * k), c["ink"], smooth=False)
        torso = L([X(-9, -48), X(8, -48), X(10, -24), X(-10, -24)], r=4 * k, bulge=0.04)
        p.part(torso, shirt or c["mustard"], smooth=False)
        p.stripes(torso, [shirt or c["mustard"], c["cream"]], n=6, smooth=False)
        p.part(p.capsule(X(-1, -53), X(-1, -48), 3.6 * k), c["skin"], smooth=False)          # neck
        p.head(*X(0, -56), hh * 1.15, 1, c["skin"], c["ink"], nose="point", eye="dot", mouth="dash")
        # camera UP AT THE EYE (it hides the eye and nose: the pose reads as 'shooting' at once)
        cam = L([X(3, -62), X(15, -62), X(15, -52), X(3, -52)], r=1.6 * k, bulge=0.02)
        p.part(cam, c["ink"], smooth=False)
        p.part(L([X(14.6, -60.5), X(20, -60), X(20, -53.5), X(14.6, -53)], r=1.0 * k, bulge=0.02), c["slate"], smooth=False)
        p.part(E(*X(20, -56.8), 1.3 * k, 3.2 * k), c["cobalt"]); p.pill(*X(19.8, -58.4), 1.0 * k, -80)
        p.part(L([X(5, -64.5), X(9.5, -64.5), X(9.5, -62), X(5, -62)], r=0.6), c["white"], smooth=False, w=0.6)
        p.dot(*X(12, -57), 1.2 * k, c["coral"])                                                # record light
        for a in range(0, 360, 45):                                                            # flash burst
            ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
            p.line([X(7.2 + 3.2 * ca, -67.5 + 3.2 * sa), X(7.2 + 5.2 * ca, -67.5 + 5.2 * sa)], colour=c["mustard"], w=p.w * 1.1)
        # near arm: shoulder -> elbow out -> forearm up; the hand CUPS under the lens, fingers lying over its side
        p.part(p.capsule(X(-2, -46), X(8, -37), 5 * k), shirt or c["mustard"], smooth=False)
        p.part(p.capsule(X(8, -37), X(14, -48), 4.6 * k), shirt or c["mustard"], smooth=False)
        p.mitt(*X(14.5, -47), angle=-78, size=5.6 * k, skin=c["skin"], thumb_side=1, lengths=[0.6, 0.66, 0.62, 0.5])
        # far hand: only the index finger on the shutter shows (the rest is behind the body of the camera)
        p.part(p.capsule(X(3.5, -63.2), X(8.5, -62.6), 2.0 * k), c["skin"], smooth=False)
        return (X(-14, 0)[0], X(0, -73)[1], X(21, 0)[0], 1)


def _selftest():
    """Every family draws, returns a real footprint, and scales with its size."""
    import inspect
    from ink import Sheet
    from pop import Pop
    fams = {"vessel": "h", "wine": "h", "books": "w", "phone": "h", "laptop": "w", "cards": "h", "plant": "h", "shoe": "w",
            "party": "h", "figure_lying": "w", "figure_camera": "h"}
    for name, kw in fams.items():
        w = []
        for size in (20.0, 40.0):
            s = Sheet(100, 100, paper="#FFFFFF", ink="#000000", hand=0, seed=1); n0 = len(s.order)
            x0, y0, x1, y1 = getattr(Kit(Pop(s, line=0.6, seed=1)), name)(**{kw: size})
            assert x1 > x0 and y1 > y0 and len(s.order) > n0, name
            assert kw in inspect.signature(getattr(Kit, name)).parameters, name
            w.append((x1 - x0) if kw == "w" else (y1 - y0))
        assert 1.5 < w[1] / w[0] < 2.5, (name, w)
    print(f"objects.py selftest: {len(fams)} families PASS")


if __name__ == "__main__" and "--selftest" in sys.argv:
    _selftest()
