#!/usr/bin/env python3
"""style_lock: a series' one-page style sheet as JSON, enforced while drawing and checked afterwards.

    python style_lock.py new style.json                 # writes a starter sheet to edit
    python style_lock.py check style.json a.svg b.svg   # off-palette colours, too many colours per piece, drift across the set
    python style_lock.py --selftest

In a scene script (the lock is the point: an off-palette colour or an unknown line role raises an error):
    from style_lock import load
    st = load("style.json")
    s = st.sheet(120, 120, seed=3)                      # an ink.Sheet with the sheet's paper and ink
    s.fill(pts, "tomato"); s.line(pts, "contour", closed=True)
    st.w("detail"); st.c("tomato")                      # widths and hex by name

The sheet (see objects.md §4): palette (named hex), roles (ground, ink, highlight, shade_of), line base + multipliers,
light direction, unit (the scale rule), max colours per piece. Never deletes or rewrites pieces.
"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ink import Sheet

STARTER = {
    "name": "series", "version": 1,
    "palette": {"paper": "#F4EDE0", "ink": "#1E1B18", "cream": "#FBF6EC", "tomato": "#E0442B", "tomato_d": "#B5321F",
                "mustard": "#F2B632", "cobalt": "#3B6FB6", "cobalt_d": "#2C548C", "leaf": "#4F9A5B", "clay": "#C8673C",
                "shadow": "#E2D8C6"},
    "roles": {"ground": "paper", "ink": "ink", "highlight": "cream", "cast_shadow": "shadow"},
    "line": {"base": 0.7, "contour": 1.0, "detail": 0.6, "accent": 1.6},
    "light": "upper-left",
    "unit": {"name": "cup", "height": 14.0},
    "max_colours_per_piece": 6,
    "reserved": [],
    "notes": "Change only at a review; date the change in the changelog below.",
    "changelog": [],
}
HEX = re.compile(r'(?:fill|stroke)="(#[0-9A-Fa-f]{6})"')


class Style:
    def __init__(self, d):
        self.d = d
        self.palette = {k: v.upper() for k, v in d["palette"].items()}
        self.hexes = set(self.palette.values())

    def c(self, name):
        if name in self.d.get("roles", {}): name = self.d["roles"][name]
        if name not in self.palette:
            raise KeyError(f"'{name}' is not in the locked palette ({', '.join(self.palette)})")
        return self.palette[name]

    def w(self, role="contour"):
        line = self.d["line"]
        if role not in line or role == "base":
            raise KeyError(f"line role '{role}' not in the sheet ({', '.join(k for k in line if k != 'base')})")
        return line["base"] * line[role]

    def sheet(self, w, h, seed=1, hand=0.6, transparent=False):
        st = self
        s = Sheet(w, h, paper=None if transparent else self.c("ground"), ink=self.c("ink"), seed=seed, hand=hand)
        s.fill = lambda pts, colour, **kw: s.flat(pts, st.c(colour), **kw)
        def line(pts, role="contour", colour="ink", **kw):
            return s.stroke(pts, width=st.w(role), colour=st.c(colour), **kw)
        s.line = line
        return s

    def check(self, paths):
        """Per piece: colours outside the palette and colour count. Across the set: colours used by only one piece."""
        rep, use = [], {}
        for p in paths:
            cols = {h.upper() for h in HEX.findall(open(p).read())}
            off = sorted(cols - self.hexes)
            n = len(cols & self.hexes)
            for h in cols: use.setdefault(h, []).append(os.path.basename(p))
            ok = not off and n <= self.d.get("max_colours_per_piece", 99)
            rep.append({"piece": os.path.basename(p), "ok": ok, "off_palette": off, "colours": n})
        reserved = {self.c(r) for r in self.d.get("reserved", [])}
        lone = sorted(h for h, ps in use.items() if len(ps) == 1 and h in self.hexes and h not in reserved and len(paths) > 2)
        return rep, lone


def load(path):
    return Style(json.load(open(path)))


def _selftest():
    import tempfile
    st = Style(STARTER)
    assert st.c("tomato") == "#E0442B" and st.c("ground") == "#F4EDE0", "names and roles resolve"
    assert abs(st.w("accent") - 1.12) < 1e-9, "width = base x multiplier"
    for bad, fn in (("pink", st.c), ("thick", st.w)):
        try: fn(bad); raise AssertionError(f"{bad} should be refused")
        except KeyError: pass
    d = tempfile.mkdtemp()
    s = st.sheet(50, 50, transparent=True)
    s.fill([(5, 5), (20, 5), (20, 20)], "tomato", smooth=False); s.line([(5, 5), (20, 20)], "detail")
    good = os.path.join(d, "good.svg"); open(good, "w").write(s.svg())
    assert 'fill="#F4EDE0"' not in s.svg(), "transparent piece has no paper rect"
    bad = os.path.join(d, "bad.svg"); open(bad, "w").write('<svg><path fill="#123456"/><path fill="#E0442B"/></svg>')
    rep, _ = st.check([good, bad])
    assert rep[0]["ok"] and not rep[1]["ok"] and rep[1]["off_palette"] == ["#123456"], rep
    print("style_lock.py selftest: 7 checks PASS")


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a or a[0] in ("-h", "--help"): print(__doc__)
    elif a[0] == "--selftest": _selftest()
    elif a[0] == "new":
        if os.path.exists(a[1]): sys.exit(f"{a[1]} exists; never overwritten")
        json.dump(STARTER, open(a[1], "w"), indent=2); print("wrote", a[1])
    elif a[0] == "check":
        rep, lone = load(a[1]).check(a[2:])
        for r in rep: print(("PASS " if r["ok"] else "FAIL ") + f'{r["piece"]}: {r["colours"]} colours' + (f', off-palette {r["off_palette"]}' if r["off_palette"] else ""))
        if lone: print("drift watch: colours used by one piece only:", ", ".join(lone))
        sys.exit(0 if all(r["ok"] for r in rep) else 1)
