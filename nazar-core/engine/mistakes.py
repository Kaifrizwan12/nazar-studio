"""mistakes.py: a mistake is closed only when its cause is named, a check for it exists and every other case of it is found. Plain Python.

  python mistakes.py add <project> '<json>'         write one mistake down; its check runs over the project at once
  python mistakes.py sweep <project> [id]           run the checks again; lists every case that is still there; exit 1 if any
  python mistakes.py before <project> "<the task>"  the past mistakes that fit this task (at most 5 lines), or nothing
  python mistakes.py again <project> <id> ['<json check>']   it happened again: a question is no longer enough, it needs an automatic check
  python mistakes.py report <project>               open ones, repeated ones, and lines ready for the kit's LESSONS.md
  python mistakes.py --selftest

One mistake: {"what": "what went wrong, as seen", "cause": "why, one cause", "rule": "what is done from now on", "when": ["tasks or words it belongs to"],
              "check": {"find": "regular expression", "files": "**/*.py"}   a text that must not be there, or
                       {"run": ["python", "check.py"]}                      a test that must end with 0, or
                       {"ask": "a question answered with yes or no by looking"}}     only the first time
Kept in <project>/11_qa/mistakes.jsonl. The words for `before` are matched by nazar-lexicon's lookup.
What it cannot do: it does not find the cause for you, and a check of the kind "ask" is only as good as the one who looks. `run` starts a program of
the project, so read the list before sweeping a project from someone else."""
import datetime, json, os, re, subprocess, sys
from pathlib import Path
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "nazar-lexicon", "engine"))
SKIP = {".git", ".venv", "venv", "node_modules", "__pycache__", "_archive"}
LINES = 5


def path(p): return Path(p) / "11_qa" / "mistakes.jsonl"


def load(p):
    f = path(p); return [json.loads(x) for x in f.read_text(encoding="utf-8").splitlines() if x.strip()] if f.exists() else []


def save(p, M):
    f = path(p); f.parent.mkdir(parents=True, exist_ok=True); t = f.with_suffix(".tmp")
    t.write_text("".join(json.dumps(m, ensure_ascii=False) + "\n" for m in M), encoding="utf-8"); os.replace(t, f)


def faults(m, automatic=False):
    bad = ["no " + k for k in ("what", "cause", "rule", "when") if not m.get(k)]; c = m.get("check") or {}
    if re.search(r"careful|pay attention|try harder|more attention|double.?check", str(m.get("rule", "")), re.I): bad.append("the rule is a good intention: say what is done or measured")
    if m.get("cause") and str(m["cause"]).strip().lower() == str(m.get("what", "")).strip().lower(): bad.append("the cause only repeats what went wrong")
    if not ({"find", "run", "ask"} & set(c)): bad.append("no check that would have caught it")
    if "find" in c:
        try: re.compile(c["find"])
        except re.error as e: bad.append("the pattern is broken: %s" % e)
        if not c.get("files"): bad.append("say which files to search, e.g. \"**/*.py\"")
    if automatic and not ({"find", "run"} & set(c)): bad.append("it happened before: a question was not enough, give a find or run check")
    return bad


def cases(p, m, limit=200):
    """every place where the mistake is still there; None = only a person or agent can tell"""
    c = m["check"]; root = Path(p)
    if "find" in c:
        out = []; own = path(p).resolve()
        for f in sorted(root.glob(c["files"])):
            if not f.is_file() or SKIP & set(f.relative_to(root).parts) or f.resolve() == own or f.stat().st_size > 5e6: continue
            for i, t in enumerate(f.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
                if re.search(c["find"], t): out.append("%s:%d  %s" % (f.relative_to(root).as_posix(), i, t.strip()[:100]))
                if len(out) >= limit: return out
        return out
    if "run" in c:
        try: r = subprocess.run(c["run"], cwd=root, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=300, stdin=subprocess.DEVNULL)
        except (OSError, subprocess.TimeoutExpired) as e: return ["the check could not run: %s" % e]
        return [] if r.returncode == 0 else ["the check ends with %d: %s" % (r.returncode, ((r.stdout + r.stderr).strip().splitlines() or ["no message"])[-1][:160])]
    return None


def add(p, m):
    bad = faults(m)
    if bad: return None, bad
    M = load(p); m = dict(m, id=1 + max([x["id"] for x in M], default=0), date=str(datetime.date.today()), times=1); M.append(m); save(p, M); return m, cases(p, m)


def again(p, i, check=None):
    M = load(p); m = next((x for x in M if x["id"] == i), None)
    if m is None: return None, ["no mistake number %s" % i]
    new = dict(m, check=check or m["check"]); bad = faults(new, True)
    m["times"] += 1
    if not bad: m["check"] = new["check"]
    save(p, M); return m, bad


def before(p, task):
    from lexicon import find
    M = load(p); T = [dict(term=w, field="", say=m["when"][1:], m=m) for m in M for w in m["when"][:1]]
    H = sorted((h[0]["m"] for h in find(T, task, 50)), key=lambda m: -m["times"])[:LINES]
    return "\n".join(["Mistakes already made on work like this (do not repeat them):"] + ["- %s Seen: %s%s" % (m["rule"].rstrip(".") + ".", m["what"], " (%d times)" % m["times"] if m["times"] > 1 else "") for m in H]) if H else ""


def sweep(p, only=None):
    R = [(m, cases(p, m)) for m in load(p) if only in (None, m["id"])]; out = []
    for m, c in R:
        out.append("%-5s %d  %s" % ("LOOK" if c is None else "OPEN" if c else "clean", m["id"], m["rule"] if c is not None else m["check"]["ask"])); out += ["        " + x for x in c or []]
    return "\n".join(out) or "no mistakes written down yet", not any(c for _, c in R)


def report(p):
    M = load(p); twice = [m for m in M if m["times"] > 1]
    out = ["%d mistakes, %d of them more than once" % (len(M), len(twice))] + ["  still only a question after a repeat: %d %s" % (m["id"], m["what"]) for m in twice if "ask" in m["check"]]
    out += ["", "For a LESSONS.md (make it generic: no client, names, files; the owner says yes first):"] + ["- %s · %s · seen %d x · cause: %s · change: %s" % (m["date"], m["what"], m["times"], m["cause"], m["rule"]) for m in sorted(M, key=lambda m: -m["times"])]
    return "\n".join(out)


def selftest():
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        (Path(d) / "a").mkdir(); (Path(d) / "_archive").mkdir()
        for f in ("a/one.txt", "a/two.txt", "_archive/old.txt"): (Path(d) / f).write_text("fine\nsize = preview.png\n", encoding="utf-8")
        m = dict(what="a page used the small picture", cause="the file name was typed by hand", rule="Pages ask one lookup for the picture", when=["build a page", "case study panel"], check=dict(find=r"preview\.png", files="**/*.txt"))
        got, c = add(d, m); assert got["id"] == 1 and [x.split("  ")[0] for x in c] == ["a/one.txt:2", "a/two.txt:2"], c          # the second file is the sibling nobody mentioned; the archive is left alone
        assert not sweep(d)[1]
        for f in ("a/one.txt", "a/two.txt"): (Path(d) / f).write_text("fine\n", encoding="utf-8")
        assert sweep(d) == ("clean 1  Pages ask one lookup for the picture", True), sweep(d)
        assert "one lookup" in before(d, "please build the next page of the story") and before(d, "choose a font") == ""
        for wrong, why in ((dict(m, rule="Be more careful"), "good intention"), (dict(m, cause=m["what"]), "only repeats"), (dict(m, check={}), "no check"), (dict(m, check=dict(find="(", files="*")), "broken")):
            r, b = add(d, wrong); assert r is None and any(why in x for x in b), b
        q, c = add(d, dict(m, what="shade missing", cause="no contact shadow", rule="Every foot gets a contact seam", when=["shadow"], check=dict(ask="Does every foot have a dark seam?"))); assert c is None and "LOOK  2" in sweep(d)[0]
        r, b = again(d, 2); assert r["times"] == 2 and "a question was not enough" in b[0] and "still only a question" in report(d)
        r, b = again(d, 2, dict(run=[sys.executable, "-c", "raise SystemExit(1)"])); assert not b and not sweep(d, 2)[1] and sweep(d, 1)[1] and r["times"] == 3
    print("mistakes selftest PASS")


def main(a):
    if len(a) < 2: print(__doc__); return 2
    if a[0] == "add":
        m, c = add(a[1], json.loads(a[2]))
        if m is None: print("not taken:\n  " + "\n  ".join(c)); return 1
        print("number %d. " % m["id"] + ("Look through the whole project now: " + m["check"]["ask"] if c is None else "No other case found." if not c else "%d cases are still there, fix them all, then sweep:\n  " % len(c) + "\n  ".join(c))); return 1 if c else 0
    if a[0] == "sweep": t, ok = sweep(a[1], int(a[2]) if len(a) > 2 else None); print(t); return 0 if ok else 1
    if a[0] == "before": print(before(a[1], " ".join(a[2:])) or "no past mistake fits this task"); return 0
    if a[0] == "again":
        m, b = again(a[1], int(a[2]), json.loads(a[3]) if len(a) > 3 else None); print("\n".join(b) or "times: %d, check is automatic; run sweep" % m["times"]); return 1 if b else 0
    if a[0] == "report": print(report(a[1])); return 0
    print(__doc__); return 2


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(encoding="utf-8")
    selftest() if "--selftest" in sys.argv else sys.exit(main(sys.argv[1:])) if len(sys.argv) > 1 else print(__doc__)
