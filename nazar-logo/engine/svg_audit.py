"""svg_audit.py: is a logo SVG fit to hand over? Reads the file only. Plain Python, no packages.

  python svg_audit.py mark.svg [more.svg ...] [--one-colour]     exit 1 on a fault; a note never fails
  python svg_audit.py --selftest

fault: live text, raster (embedded or linked), filter, missing or bad viewBox, hidden or empty layer; in a one-colour file, a gradient or a second colour.
note (you may have meant it): gradient, unexpanded stroke, white painted after a colour (a fake knockout?), a <style> rule this cannot read.
A file is one-colour with --one-colour, or when its name has _black, _white, _one-colour, _mono or _reversed after the brand.

It cannot judge whether the mark is good, or anything optical (curves, overshoot, kerning, balance, small sizes). It does no geometry: not a tight
viewBox, not whether a white shape really covers another. Paint behind <use> and complex CSS is not followed. No findings is not a QA pass (references/qa.md).
Idea from svg_audit.py in kaankiziltug/logo-design-skill (MIT); the code here is our own."""
import re, sys
import xml.etree.ElementTree as ET
from pathlib import Path

SHAPES = {"path", "rect", "circle", "ellipse", "polygon", "polyline", "line", "text", "use"}
UNDRAWN = {"defs", "clipPath", "mask", "pattern", "marker", "symbol", "linearGradient", "radialGradient", "filter"}
ONE = {"black", "white", "one-colour", "one-color", "mono", "reversed"}


def colour(v):
    v = v.strip().lower().replace(" ", "")
    v = {"black": "#000000", "white": "#ffffff", "rgb(0,0,0)": "#000000", "rgb(255,255,255)": "#ffffff"}.get(v, v)
    return "#" + "".join(c * 2 for c in v[1:]) if re.fullmatch(r"#[0-9a-f]{3}", v) else v


def pairs(css):
    return {k.strip().lower(): v.replace("!important", "").strip() for k, _, v in (d.partition(":") for d in css.split(";")) if v}


def audit(data, name="", one_colour=False):
    """[(level, what, where)] for one file's text or bytes."""
    try: root = ET.fromstring(data)
    except ET.ParseError as e: return [("fault", "not readable XML", str(e))]
    out, rules, seen, coloured = [], [], {}, []
    tag = lambda el: el.tag.rsplit("}", 1)[-1] if isinstance(el.tag, str) else ""
    if tag(root) != "svg": return [("fault", "not an SVG", "root is <%s>" % tag(root))]
    words = Path(name).stem.lower().split("_")[1:]
    one = one_colour or bool(ONE & set(words))
    box = re.split(r"[\s,]+", root.get("viewBox", "").strip())
    try: ok = len(box) == 4 and float(box[2]) > 0 and float(box[3]) > 0
    except ValueError: ok = False
    if not ok: out.append(("fault", "missing or bad viewBox", "root <svg>"))
    for el in root.iter():
        if tag(el) != "style": continue
        for sel, body in re.findall(r"([^{}]+)\{([^{}]*)\}", re.sub(r"/\*.*?\*/", "", el.text or "", flags=re.S)):
            for s in (x.strip() for x in sel.split(",")):
                if re.fullmatch(r"[.#]?[\w-]+", s): rules.append(({"#": 2, ".": 1}.get(s[0], 0), s, pairs(body)))
                else: out.append(("note", "style rule not read", s))
    rules.sort(key=lambda r: r[0])

    def walk(el, inherited, drawn, where):
        t = tag(el); ident = el.get("id")
        here = where + "/" + t + ("#" + ident if ident else "")
        own = {k: v for k, v in el.attrib.items() if "}" not in k}
        for _, s, p in rules:
            if s == t or (s[0] == "." and s[1:] in el.get("class", "").split()) or (ident and s == "#" + ident): own.update(p)
        own.update(pairs(el.get("style", "")))
        now = dict(inherited, **{k: own[k] for k in ("fill", "stroke", "visibility") if k in own and own[k] != "inherit"})
        if t == "text": out.append(("fault", "live text (outline it)", here))
        if t in ("image", "feImage"): out.append(("fault", "raster or linked image", here))
        if t == "filter" or own.get("filter", "none") != "none": out.append(("fault", "filter", here))
        if t in ("linearGradient", "radialGradient"): out.append(("fault" if one else "note", "gradient in a one-colour file" if one else "gradient (keep a flat master too)", here))
        if drawn and (own.get("display") == "none" or own.get("visibility") in ("hidden", "collapse") or re.fullmatch(r"0*\.?0+%?", own.get("opacity", "1"))):
            out.append(("fault", "hidden layer", here)); drawn = False
        if drawn and t == "g" and not len(el): out.append(("fault", "empty layer", here))
        drawn = drawn and t not in UNDRAWN
        if drawn and t in SHAPES and now.get("visibility") != "hidden":
            fill, stroke = colour("none" if t == "line" else now.get("fill", "#000000")), colour(now.get("stroke", "none"))
            if stroke not in ("none", "transparent"): out.append(("note", "unexpanded stroke", here))
            for c in (fill, stroke):
                if c not in ("none", "transparent") and not c.startswith("url("): seen.setdefault(c, here)
            if fill == "#ffffff" and coloured: out.append(("note", "white shape after a coloured one: a hole must be cut, not painted", here))
            if fill not in ("none", "transparent", "#ffffff"): coloured.append(here)
        for kid in el: walk(kid, now, drawn, here)

    walk(root, {}, True, "")
    if one and len(seen) > 1: out.append(("fault", "more than one colour in a one-colour file", "; ".join("%s at %s" % p for p in seen.items())))
    return out


def selftest():
    def got(body, name="", head='viewBox="0 0 10 10"'):
        return [f[:2] for f in audit('<svg xmlns="http://www.w3.org/2000/svg" %s>%s</svg>' % (head, body), name)]
    dot = '<path d="M0 0h4v4z"/>'; white = '<path fill="#FFF" d="M1 1h1v1z"/>'
    assert got("<title>clean</title><g>%s</g>" % dot, "a_logo_symbol_black.svg") == []
    for body, what in (("<text>a</text>", "live text (outline it)"), ('<image href="a.png"/>', "raster or linked image"), ('<g style="filter:url(#f)">%s</g>' % dot, "filter"),
                       ("<g/>", "empty layer"), ('<path display="none" d="M0 0"/>', "hidden layer")):
        assert got(body) == [("fault", what)], (what, got(body))
    assert got(dot, head="") == [("fault", "missing or bad viewBox")]
    grad = '<linearGradient id="g"/><path fill="url(#g)" d="M0 0h4v4z"/>'
    assert got(grad) == [("note", "gradient (keep a flat master too)")] and got(grad, "a_logo_symbol_black.svg") == [("fault", "gradient in a one-colour file")]
    two = '<style>.c{fill:red}</style>%s<path class="c" d="M5 5h1v1z"/>' % dot
    assert got(two) == [] and got(two, "a_logo_symbol_one-colour.svg") == [("fault", "more than one colour in a one-colour file")]
    assert got('<g stroke="#000">%s</g>' % dot) == [("note", "unexpanded stroke")]
    assert got(dot + white) == [("note", "white shape after a coloured one: a hole must be cut, not painted")] and got(white + dot) == []
    assert audit("<svg", "")[0][:2] == ("fault", "not readable XML")
    print("svg_audit SELFTEST PASS")


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(encoding="utf-8")
    a = sys.argv[1:]
    if "--selftest" in a: selftest(); sys.exit(0)
    files = [x for x in a if not x.startswith("-")]
    if not files or "-h" in a or "--help" in a: print(__doc__); sys.exit(0 if "-h" in a or "--help" in a else 2)
    bad = 0
    for f in files:
        try: found = audit(Path(f).read_bytes(), f, "--one-colour" in a)
        except OSError as e: found = [("fault", "cannot open", str(e))]
        for level, what, where in found: print("%s: %s: %s (%s)" % (f, level, what, where))
        if not found: print(f + ": nothing found")
        bad += any(x[0] == "fault" for x in found)
    sys.exit(1 if bad else 0)
