"""layout_check.py: does any text on an SVG page collide, crowd its next line or leave the page? Reads geometry, not pixels. Plain Python.

  python layout_check.py page.svg [...] [--margin N] [--gap 0.1]     exit 1 on a fault, 2 if a page cannot be checked, else 0
  python layout_check.py --selftest

Faults: two lines of text overlapping; stacked lines of one block (sizes within 1.5x) closer than --gap x line height; text off the page, or
nearer its edge than --margin (page units). It reads <text> (widths from Helvetica/Arial metrics, so estimates for other faces), outlined lines as
lib.text writes them (one path per line) and one-path-per-glyph outlines (translate, scale(s,-s)), joined into lines by baseline and order.
Anything else (other paths, pictures of text, <use>, textPath, slanted text) is not read: a page it cannot read is "cannot check", never a pass."""
import math, re, sys
import xml.etree.ElementTree as ET
from pathlib import Path

WIDE = dict(zip(" !\"#$%&'()*+,-./0123456789:;<=>?@ABCDEFGHIJKLMNOPQRSTUVWXYZ[\\]^_`abcdefghijklmnopqrstuvwxyz{|}~", map(int, (
    "278 278 355 556 556 889 667 191 333 333 389 584 278 333 278 278" + " 556" * 10 + " 278 278 584 584 584 556 1015 667 667 722 722 667 611 778 722 278 500 667 556 833 722 778 667 778 722 667 611 722 667 944 667 667 611"
    " 278 278 278 469 556 333 556 556 500 556 556 278 556 556 222 222 500 222 833 556 556 556 556 333 500 278 556 500 722 500 500 500 334 260 334 584").split())))
NUM = r"[-+]?(?:\d*\.\d+|\d+\.?)(?:e[-+]?\d+)?"
ONE = (1, 0, 0, 1, 0, 0)


def mul(a, b):
    return (a[0] * b[0] + a[2] * b[1], a[1] * b[0] + a[3] * b[1], a[0] * b[2] + a[2] * b[3], a[1] * b[2] + a[3] * b[3],
            a[0] * b[4] + a[2] * b[5] + a[4], a[1] * b[4] + a[3] * b[5] + a[5])


def matrix(s):
    m = ONE
    for f, args in re.findall(r"(\w+)\s*\(([^)]*)\)", s or ""):
        v = [float(x) for x in re.findall(NUM, args)]; c, n = math.cos(math.radians(v[0])), math.sin(math.radians(v[0]))
        if f == "translate": t = (1, 0, 0, 1, v[0], v[1] if len(v) > 1 else 0)
        elif f == "scale": t = (v[0], 0, 0, v[-1], 0, 0)
        elif f == "rotate": p, q = v[1:] if len(v) == 3 else (0, 0); t = (c, n, -n, c, p - c * p + n * q, q - n * p - c * q)
        elif f == "matrix": t = tuple(v)
        else: t = (1, 0, math.tan(math.radians(v[0])), 1, 0, 0) if f == "skewX" else (1, math.tan(math.radians(v[0])), 0, 1, 0, 0)
        m = mul(m, t)
    return m


def box(m, x0, y0, x1, y1):
    xs, ys = zip(*[(m[0] * x + m[2] * y + m[4], m[1] * x + m[3] * y + m[5]) for x in (x0, x1) for y in (y0, y1)])
    return [min(xs), min(ys), max(xs), max(ys)]


def outline(d):
    """Bounds of a path written with the commands font pens use (M L H V Q C Z, absolute); None for any other path."""
    if re.search(r"[^MLHVQCZ\d\s,.eE+-]", d): return None
    xs, ys = [], []
    for c, args in re.findall(r"([MLHVQC])([^MLHVQCZ]*)", d):
        v = [float(x) for x in re.findall(NUM, args)]
        xs += v if c == "H" else [] if c == "V" else v[::2]
        ys += v if c == "V" else [] if c == "H" else v[1::2]
    return (min(xs), min(ys), max(xs), max(ys)) if xs and ys else None


def read(path):
    """-> (page box, lines of text as [box, label, glyphs, clipped], paths not read, reasons it cannot be checked)"""
    root = ET.parse(path).getroot(); vb = [float(x) for x in re.findall(NUM, root.get("viewBox", ""))]
    if not vb and re.match(NUM, root.get("width", "")) and re.match(NUM, root.get("height", "")):
        vb = [0, 0] + [float(re.match(NUM, root.get(k))[0]) for k in ("width", "height")]
    lines, why, seen, other, last = [], set() if vb else {"no page size"}, set(), [0, 0], [None]

    def walk(e, m, up):
        tag = e.tag.split("}")[-1]
        st = dict(up, **{k: v for k, v in e.attrib.items() if k in ("font-size", "text-anchor", "fill", "stroke", "display", "visibility", "letter-spacing", "font-weight", "clip-path")})
        st.update((k.strip(), v.strip()) for k, v in (p.split(":", 1) for p in e.get("style", "").split(";") if ":" in p))
        for k in ("opacity", "fill-opacity"): st["a"] = st.get("a", 1) * float(st.get(k, e.get(k, 1)) if k == "opacity" or e.get(k) else 1); st.pop(k, None)
        if tag in ("defs", "clipPath", "mask", "pattern", "marker", "symbol", "style", "title", "desc", "metadata") or st.get("display") == "none" or st.get("visibility") == "hidden" or st["a"] < 0.15: return
        m = mul(m, matrix(e.get("transform")))
        slant = min(abs(m[0]), abs(m[1])) > 0.01 * math.hypot(m[0], m[1])
        if tag == "use": why.add("<use> copies are not followed")
        elif tag == "image": other[1] += 1
        elif tag == "svg" and e is not root: why.add("nested <svg>")
        elif tag == "text":
            if any(c.tag.endswith("textPath") for c in e): why.add("textPath")
            elif slant: why.add("slanted <text>")
            else:
                x = y = 0.0
                for t in [e] + list(e):
                    size = float(re.match(NUM, t.get("font-size", st.get("font-size", "16")))[0])
                    at = [float(re.findall(NUM, t.get(k))[0]) if t.get(k) else None for k in ("x", "y", "dx", "dy")]
                    x = (x if at[0] is None else at[0]) + (at[2] or 0); y = (y if at[1] is None else at[1]) + (at[3] or 0)
                    s = " ".join((t.text or "").split())
                    if not s: continue
                    w = sum(WIDE.get(c, 600) for c in s) * size / 1000 + len(s) * float((re.findall(NUM, st.get("letter-spacing", "")) or [0])[0])
                    x0 = x - w * {"middle": 0.5, "end": 1}.get(t.get("text-anchor", st.get("text-anchor")), 0)
                    w *= 1.05 if st.get("font-weight", "") in ("bold", "600", "700", "800", "900") else 1
                    lines.append([box(m, x0, y - 0.72 * size, x0 + w, y + (0.21 if re.search(r"[gjpqy(),;]", s) else 0) * size), '"%s"' % s[:30], 0, "clip-path" in st]); x = x0 + w
            return
        elif tag == "path" and (st.get("fill") != "none" or st.get("stroke", "none") != "none"):
            d, own = e.get("d", ""), e.get("transform", ""); b = outline(d) if "scale" in own and math.hypot(m[0], m[1]) and "translate" in own else None
            sx = [float(x) for x in re.findall(r"scale\(\s*(%s)" % NUM, own)]
            if not b or not 0 < abs(sx[0]) < 1: other[0] += 1
            elif slant: why.add("slanted outlined text")
            elif (d, m) not in seen:
                seen.add((d, m)); bb = box(m, *b); glyph = m[0] * m[3] - m[1] * m[2] < 0; p = last[0]
                key = tuple(round(v, 5) for v in m[:4]); u = (m[0] / math.hypot(*m[:2]), m[1] / math.hypot(*m[:2]))
                along, base = m[4] * u[0] + m[5] * u[1], m[5] * u[0] - m[4] * u[1]
                lo, hi = sorted((bb[0] * u[0] + bb[1] * u[1], bb[2] * u[0] + bb[3] * u[1]))
                em = 1.4 * max(bb[2] - bb[0] if u[1] else bb[3] - bb[1], p[4] if p else 0)
                if glyph and p and p[0] == key and abs(base - p[1]) < 0.02 * em and along > p[2] and lo - p[3] < em:
                    a = p[5][0]; a[:] = [min(a[0], bb[0]), min(a[1], bb[1]), max(a[2], bb[2]), max(a[3], bb[3])]
                    p[2:5] = [along, max(p[3], hi), em / 1.4]; p[5][2] += 1; p[5][1] = "outlined line of %d glyphs" % p[5][2]
                else:
                    lines.append([bb, "outlined glyph" if glyph else "outlined line", int(glyph), "clip-path" in st])
                    last[0] = [key, base, along, hi, em / 1.4, lines[-1]] if glyph else None
        for c in e: walk(c, m, st)

    walk(root, ONE, {})
    if not lines and (other[0] or other[1]): why.add("%d paths and %d pictures, none readable as text" % tuple(other))
    return (vb[0], vb[1], vb[0] + vb[2], vb[1] + vb[3]) if vb else None, lines, other[0], sorted(why)


def check(path, margin=0.0, gap=0.1):
    """-> (faults, reasons it cannot be checked, note)"""
    try: page, lines, unread, why = read(path)
    except (ET.ParseError, ValueError, IndexError, OSError) as err: return [], ["unreadable: %s" % err], ""
    out = []
    at = lambda l: "%s at x %.0f-%.0f y %.0f-%.0f" % (l[1], l[0][0], l[0][2], l[0][1], l[0][3])
    for i, l in enumerate(lines):
        a = l[0]
        if page and not l[3]:      # clipped text is cropped on purpose; its hidden part is not a fault
            room = min(a[0] - page[0], a[1] - page[1], page[2] - a[2], page[3] - a[3]); slack = 0.02 * (a[3] - a[1])
            if room < -slack: out.append("off the page by %.1f: %s" % (-room, at(l)))
            elif room < margin - slack: out.append("inside the %g margin (%.1f left): %s" % (margin, room, at(l)))
        for k in lines[i + 1:]:
            b = k[0]; h = sorted((a[3] - a[1], b[3] - b[1]))
            wide, tall = min(a[2], b[2]) - max(a[0], b[0]), min(a[3], b[3]) - max(a[1], b[1])
            if l[2] == k[2] == 1 and any(all(p[j] <= q[j] for j in (0, 1)) and all(p[j] >= q[j] for j in (2, 3)) for p, q in ((a, b), (b, a))): continue      # a monogram
            if wide > 0.1 * h[0] and tall > 0.1 * h[0]: out.append("overlap %.1f x %.1f: %s | %s" % (wide, tall, at(l), at(k)))
            elif wide > h[0] and h[1] < 1.5 * h[0] and -gap * h[0] < tall: out.append("lines %.1f apart, least %.1f: %s | %s" % (max(-tall, 0), gap * h[0], at(l), at(k)))
    return out, why, "%d lines of text, %d other paths not read" % (len(lines), unread)


def selftest():
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        def run(body, **kw):
            f = Path(d) / "p.svg"; f.write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 300">%s</svg>' % body, encoding="utf-8"); return check(f, **kw)
        t = lambda y, x=40, s="Hello page": '<text x="%d" y="%d" font-size="20">%s</text>' % (x, y, s)
        line = lambda y: '<path transform="translate(40,%d) scale(0.02)" d="M0 0V-700H5000V0Z"/>' % y
        word = lambda y: "".join('<path transform="translate(%d,%d) scale(0.02,-0.02)" d="M0 0V700H500V0Z"/>' % (40 + 12 * i, y) for i in range(5))
        for two in (t(100) + t(108), line(100) + line(108), word(100) + word(108), word(100) + word(101)):
            got = run(two)[0]; assert len(got) == 1 and got[0].startswith("overlap"), (two, got)
        assert run(line(100) + line(115))[0][0].startswith("lines 1.0 apart"), "crowded lines"
        assert run(t(100, 360))[0][0].startswith("off the page") and run(line(5))[0][0].startswith("off the page")
        assert run(t(100, 10), margin=30)[0][0].startswith("inside the 30 margin")
        clean = run(t(100) + t(140) + line(200) + word(260) + '<g opacity="0.05">%s</g>' % t(100), margin=20)
        assert clean[:2] == ([], []) and clean[2].startswith("4 lines"), clean
        assert run('<g clip-path="url(#c)">%s</g>' % t(100, 380))[0] == [], "clipped"
        big = '<path transform="translate(40,200) scale(0.1,-0.1)" d="M0 0V1000H1000V0Z"/><path transform="translate(70,170) scale(0.02,-0.02)" d="M0 0V700H500V0Z"/>'
        assert run(big)[0] == [], "one lone glyph inside another is a monogram"
        for hidden in ('<path d="M1 1l5 5z"/>', '<use href="#g"/>', '<image href="a.png"/>', '<text transform="rotate(20)" x="9" y="90">a</text>'):
            assert run(hidden)[1], hidden
    print("layout_check SELFTEST PASS")


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(encoding="utf-8")
    a, opt = sys.argv[1:], {"margin": 0.0, "gap": 0.1}
    if not a or a[0] in ("-h", "--help"): print(__doc__); sys.exit(0)
    if a[0] == "--selftest": selftest(); sys.exit(0)
    for k in opt:
        if "--" + k in a: i = a.index("--" + k); opt[k] = float(a[i + 1]); del a[i:i + 2]
    code = 0
    for f in a:
        bad, why, note = check(f, **opt)
        print("%s: %s (%s)" % (f, "FAULT" if bad else "CANNOT CHECK" if why else "ok", note))
        for x in bad + ["cannot check: " + w for w in why]: print("   " + x)
        code = 1 if bad or code == 1 else 2 if why else code
    sys.exit(code)
