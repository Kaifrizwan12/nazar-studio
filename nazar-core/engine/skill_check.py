"""skill_check.py: is every kit page one that will load properly? Plain Python, no network.

  python skill_check.py [skills folder]     every */SKILL.md; exit 1 on a fault
  python skill_check.py --selftest

Checks: a front matter block; `name` matches the folder; `description` is there, at most 1024 characters and without < or > (Anthropic's limits for a
skill); every engine/ or references/ file the page names exists. It cannot tell whether the description wakes the skill for the right requests."""
import re, sys
from pathlib import Path

NAMED = re.compile(r"(?<![\w/.-])((?:\.\./)?(?:nazar-[\w-]+/)?)((?:engine|references)/[\w./-]+\.(?:py|md|json|jsonl|html|swift))")


def faults(root):
    out = []
    pages = sorted(Path(root).glob("*/SKILL.md"))
    for f in pages:
        kit = f.parent.name; t = f.read_text(encoding="utf-8-sig").replace("\r\n", "\n"); m = re.match(r"---\n(.*?)\n---\n", t, re.S)
        if not m: out.append(kit + ": no front matter"); continue
        head = dict(re.findall(r"^(name|description): *(.*)$", m[1], re.M)); d = head.get("description", "").strip()
        if head.get("name", "").strip() != kit: out.append("%s: name '%s' does not match the folder" % (kit, head.get("name", "")))
        if not d: out.append(kit + ": no description")
        elif len(d) > 1024: out.append("%s: description %d characters, 1024 is the most" % (kit, len(d)))
        if "<" in d or ">" in d: out.append(kit + ": description holds < or >")
        for k, x in NAMED.findall(t):
            places = [f.parent / (k + x), Path(root) / k.replace("../", "") / x, Path(root) / "nazar-core" / x]
            if not any(p.is_file() for p in places) and not (not k and list(Path(root).glob("*/" + x))): out.append("%s: names %s%s, which does not exist" % (kit, k, x))
    if not pages: out.append("no */SKILL.md under %s" % root)
    return out


def selftest():
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        def kit(folder, name, desc, body=""):
            (Path(d) / folder).mkdir(exist_ok=True); (Path(d) / folder / "SKILL.md").write_text("---\nname: %s\ndescription: %s\n---\n\n%s\n" % (name, desc, body), encoding="utf-8")
        kit("good", "good", "Use for a thing.", "See `engine/a.py`."); (Path(d) / "good" / "engine").mkdir(); (Path(d) / "good" / "engine" / "a.py").write_text("")
        assert faults(d) == []
        kit("bad", "other", "x" * 1025 + " ->", "See `references/gone.md`.")
        got = faults(d); assert len(got) == 4 and all(g.startswith("bad:") for g in got), got
        (Path(d) / "bad" / "SKILL.md").write_text("# no head\n", encoding="utf-8"); assert faults(d) == ["bad: no front matter"]
    print("skill_check SELFTEST PASS")


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(encoding="utf-8")
    a = sys.argv[1:]
    if a[:1] in (["-h"], ["--help"]): print(__doc__); sys.exit(0)
    if a[:1] == ["--selftest"]: selftest(); sys.exit(0)
    bad = faults(a[0] if a else Path(__file__).resolve().parents[2])
    print("\n".join(bad) if bad else "all kit pages load"); sys.exit(1 if bad else 0)
