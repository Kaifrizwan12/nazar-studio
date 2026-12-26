#!/usr/bin/env python3
"""parts: a starter library of everyday objects for collections and series, in one consistent hand.

Every part stands on a baseline: part(s, x, base, k=1, pal=None) draws upward from (x, base), scales with k and returns
its width, so a row can be packed left to right. Built on type solids (objects.md §1): cylinder (cup, can, candle,
bottle), box (book, phone, ticket), sphere (ball, fruit, teapot, pot). Colours come from `pal` (role → hex) so a
style_lock palette drives them; line widths come from pal["w"] (contour) and stay fixed when k scales the part.
Use them for layout mockups and as bases to dress with a twist; a real piece still gets its own drawing.

    from parts import PARTS, pack
    x = pack(s, PARTS, x0=4, base=40, names=["cup", "bottle", "ball"], k=1.2)
    python parts.py sheet out/parts                   # contact sheet of every part
    python parts.py --selftest
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ink import Sheet, ellipse_pts

PAL = {"ink": "#1E1B18", "light": "#FBF6EC", "a": "#E0442B", "a_d": "#B5321F", "b": "#F2B632", "c": "#3B6FB6",
       "c_d": "#2C548C", "leaf": "#4F9A5B", "clay": "#C8673C", "dark": "#5B3A22", "glass": "#8FB0DE", "teal": "#2E8C83",
       "pink": "#EE9AA8", "orange": "#F59E2B", "w": 0.7, "pressure": "swell", "taper": 0.25}
# A style_lock palette can drive the parts: pal = {**PAL, "a": st.c("coral"), ..., "w": st.w(), "pressure": "even", "taper": 0}


def _lk(pal): return {"pressure": pal.get("pressure", "swell"), "taper": pal.get("taper", 0.25)}

def _p(s, pts, col, pal, smooth=False, lw=None):
    s.filled(pts, col, width=lw or pal["w"], smooth=smooth, line=pal["ink"], **_lk(pal))

def _e(s, cx, cy, rx, ry, col, pal, lw=None):
    s.filled(ellipse_pts(cx, cy, rx, ry, n=12), col, width=lw or pal["w"], smooth=True, line=pal["ink"], **_lk(pal))

def highlight(s, x, y0, y1, pal, w=None):
    """One flat highlight stroke on the lit side (light upper-left by default)."""
    s.stroke([(x, y0), (x + 0.2, y1)], width=w or pal["w"] * 1.4, colour=pal["light"], pressure="even", taper=0.2)


def cup(s, x, b, k=1, pal=PAL):
    w = 9 * k; _p(s, [(x, b - 14 * k), (x + w, b - 14 * k), (x + w - 1.5 * k, b), (x + 1.5 * k, b)], pal["light"], pal)
    _p(s, [(x + .4 * k, b - 9.5 * k), (x + w - .4 * k, b - 9.5 * k), (x + w - 1 * k, b - 4 * k), (x + 1 * k, b - 4 * k)], pal["a"], pal)
    _p(s, [(x - .6 * k, b - 14 * k), (x + w + .6 * k, b - 14 * k), (x + w, b - 16 * k), (x, b - 16 * k)], pal["dark"], pal); return w

def mug(s, x, b, k=1, pal=PAL):
    w = 12 * k; _p(s, [(x, b), (x, b - 11 * k), (x + 9 * k, b - 11 * k), (x + 9 * k, b)], pal["c"], pal)
    s.stroke([(x + 9 * k, b - 9 * k), (x + 12 * k, b - 8 * k), (x + 12 * k, b - 4 * k), (x + 9 * k, b - 3 * k)], width=pal["w"] * 1.6, colour=pal["ink"])
    highlight(s, x + 1.6 * k, b - 9.5 * k, b - 2 * k, pal); return w

def bottle(s, x, b, k=1, pal=PAL):
    w = 7 * k; _p(s, [(x, b), (x, b - 13 * k), (x + 2.2 * k, b - 16 * k), (x + 2.2 * k, b - 21 * k), (x + 4.8 * k, b - 21 * k),
                     (x + 4.8 * k, b - 16 * k), (x + w, b - 13 * k), (x + w, b)], pal["leaf"], pal)
    _p(s, [(x, b - 10 * k), (x + w, b - 10 * k), (x + w, b - 5 * k), (x, b - 5 * k)], pal["light"], pal)
    highlight(s, x + 1.2 * k, b - 12.5 * k, b - 11 * k, pal); return w

def can(s, x, b, k=1, pal=PAL):
    w = 6.5 * k; _p(s, [(x, b), (x, b - 11 * k), (x + w, b - 11 * k), (x + w, b)], pal["c"], pal)
    _p(s, [(x, b - 7.5 * k), (x + w, b - 7.5 * k), (x + w, b - 5 * k), (x, b - 5 * k)], pal["b"], pal); return w

def jar(s, x, b, k=1, pal=PAL):
    w = 10 * k; _p(s, [(x, b), (x, b - 10 * k), (x + 1 * k, b - 11.5 * k), (x + w - 1 * k, b - 11.5 * k), (x + w, b - 10 * k), (x + w, b)], "#F6C9A0", pal)
    _p(s, [(x + .5 * k, b - 11.5 * k), (x + w - .5 * k, b - 11.5 * k), (x + w - .5 * k, b - 14 * k), (x + .5 * k, b - 14 * k)], pal["a"], pal)
    for i in range(3): _e(s, x + 2.5 * k + i * 2.5 * k, b - 5 * k, .8 * k, .8 * k, pal["a_d"], pal, .3)
    return w

def book(s, x, b, k=1, pal=PAL):
    w = 4 * k; _p(s, [(x, b), (x, b - 17 * k), (x + w, b - 17 * k), (x + w, b)], pal["c"], pal)
    s.stroke([(x + .8 * k, b - 13 * k), (x + w - .8 * k, b - 13 * k)], width=.4, colour=pal["light"]); return w

def plant(s, x, b, k=1, pal=PAL):
    w = 10 * k
    for dx, h, lean in ((5, 16, 0), (3, 12, -3), (7, 13, 3)):
        e = ellipse_pts(x + dx * k + lean * k * .5, b - h * k + 3 * k, 1.8 * k, 4.5 * k, rot=lean * 6, n=10)
        s.flat(e, pal["leaf"]); s.stroke(e, width=pal["w"] * .7, closed=True, colour=pal["ink"])
    _p(s, [(x + 1 * k, b - 7 * k), (x + w - 1 * k, b - 7 * k), (x + w - 2 * k, b), (x + 2 * k, b)], pal["clay"], pal); return w

def shoe(s, x, b, k=1, pal=PAL):
    w = 15 * k; _p(s, [(x, b - 1.8 * k), (x, b - 8 * k), (x + 4 * k, b - 9 * k), (x + 7 * k, b - 6 * k), (x + 13 * k, b - 4.5 * k), (x + w, b - 1.8 * k)], pal["c"], pal, smooth=True)
    _p(s, [(x - .3 * k, b), (x + w + .3 * k, b), (x + w + .3 * k, b - 1.8 * k), (x - .3 * k, b - 1.8 * k)], pal["light"], pal); return w

def ball(s, x, b, k=1, pal=PAL):
    r = 4.5 * k; _e(s, x + r, b - r, r, r, pal["b"], pal)
    s.stroke([(x + r * .3, b - r * 1.6), (x + r * 1.7, b - r * .4)], width=pal["w"] * .7, colour=pal["ink"]); return 2 * r

def teapot(s, x, b, k=1, pal=PAL):
    w = 14 * k; _e(s, x + 7 * k, b - 5.5 * k, 5.5 * k, 5.5 * k, pal["teal"], pal)
    s.stroke([(x + 12 * k, b - 6 * k), (x + 14 * k, b - 9 * k), (x + 14.5 * k, b - 10 * k)], width=pal["w"] * 1.7, colour=pal["ink"])
    s.stroke([(x + 2 * k, b - 8 * k), (x - .5 * k, b - 6 * k), (x + 2 * k, b - 3.5 * k)], width=pal["w"] * 1.3, colour=pal["ink"])
    _e(s, x + 7 * k, b - 11.5 * k, 1.2 * k, 1 * k, pal["teal"], pal, .5); return w

def phone(s, x, b, k=1, pal=PAL):
    w = 6 * k; _p(s, [(x, b), (x + 1 * k, b - 12 * k), (x + w + 1 * k, b - 12 * k), (x + w, b)], pal["ink"], pal)
    _p(s, [(x + .7 * k, b - 1 * k), (x + 1.5 * k, b - 11 * k), (x + w + .3 * k, b - 11 * k), (x + w - .5 * k, b - 1 * k)], pal["glass"], pal); return w + k

def fruit(s, x, b, k=1, pal=PAL):
    w = 9 * k; e = ellipse_pts(x + 4.5 * k, b - 4 * k, 4.5 * k, 4 * k, rot=-15, n=12)
    s.flat(e, pal["orange"]); s.stroke(e, width=pal["w"], closed=True, colour=pal["ink"])
    s.flat(ellipse_pts(x + 7 * k, b - 8.5 * k, 1.8 * k, .8 * k, rot=-30, n=8), pal["leaf"]); return w

def ticket(s, x, b, k=1, pal=PAL):
    w = 8 * k; _p(s, [(x, b), (x + 3 * k, b - 13 * k), (x + 3 * k + w * .6, b - 12.4 * k), (x + w * .7, b)], pal["pink"], pal)
    s.stroke([(x + 1.5 * k, b - 4 * k), (x + 5.5 * k, b - 4 * k)], width=.35, colour=pal["a_d"]); return w

def pot(s, x, b, k=1, pal=PAL):
    w = 13 * k; _p(s, [(x + 3 * k, b - 9 * k), (x + .5 * k, b - 6 * k), (x + 1.5 * k, b - 1 * k), (x + 4 * k, b), (x + w - 4 * k, b),
                      (x + w - 1.5 * k, b - 1 * k), (x + w - .5 * k, b - 6 * k), (x + w - 3 * k, b - 9 * k)], pal["clay"], pal, smooth=True)
    _p(s, [(x + 2 * k, b - 9 * k), (x + w - 2 * k, b - 9 * k), (x + w / 2 + 1 * k, b - 12 * k), (x + w / 2 - 1 * k, b - 12 * k)], pal["a"], pal, smooth=True)
    return w

def candle(s, x, b, k=1, pal=PAL):
    w = 4 * k; _p(s, [(x, b), (x, b - 11 * k), (x + w, b - 11 * k), (x + w, b)], pal["light"], pal)
    s.flat(ellipse_pts(x + 2 * k, b - 13.5 * k, 1 * k, 2 * k, n=8), pal["b"]); return w


PARTS = {f.__name__: f for f in (cup, mug, bottle, can, jar, book, plant, shoe, ball, teapot, phone, fruit, ticket, pot, candle)}


def pack(s, parts, x0, base, names, k=1.0, gap=1.6, pal=PAL, xmax=None):
    """Stand parts side by side on one baseline; returns the list of (name, x, width). Stops before xmax."""
    x, out = x0, []
    for n in names:
        w = parts[n](s, x, base, k, pal); out.append((n, x, w)); x += w + gap
        if xmax is not None and x > xmax: break
    return out


def _selftest():
    s = Sheet(400, 40, paper=None, seed=2)
    placed = pack(s, PARTS, 2, 30, list(PARTS), k=1.0)
    assert len(placed) == len(PARTS) and all(w > 0 for _, _, w in placed), "every part draws and returns a width"
    xs = [x for _, x, _ in placed]; assert xs == sorted(xs), "packed left to right"
    for _, x, w in placed[:-1]: assert w < 20, "parts stay in a cup-sized unit (scale rule)"
    s2 = Sheet(30, 30, paper=None); n0 = len(s2.order); w2 = cup(s2, 2, 28, k=0.5)
    assert abs(w2 - 4.5) < 1e-9 and len(s2.order) > n0, "k scales width"
    print(f"parts.py selftest: {len(PARTS)} parts, 4 checks PASS")


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a or a[0] in ("-h", "--help"): print(__doc__)
    elif a[0] == "--selftest": _selftest()
    elif a[0] == "sheet":
        s = Sheet(len(PARTS) * 18 + 6, 34, seed=3)
        for i, (n, f) in enumerate(PARTS.items()):
            f(s, 4 + i * 18, 26); s.text_note(4 + i * 18, 31, n, size=2.4)
        s.save(a[1]); print("wrote", a[1] + ".png")
