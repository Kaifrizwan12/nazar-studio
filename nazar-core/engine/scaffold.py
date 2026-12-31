"""Project scaffold for a brand that walks in with only the skills at the root. The task decides the folders.

  python scaffold.py tasks
      lists the task recipes (steps, kits, folders)
  python scaffold.py init "<Brand or working name>" --task packaging[,social,...] [--root .] [--new-brand] [--layout MAP]
      creates only the folders the task(s) need, a hub README.md, SPEC.md, STATUS.md, CLAUDE.md, .gitignore,
      _archive/MANIFEST.md, installs the nazar-researcher subagent and lays out 01_research/ for the tasks' research
      profiles. Re-run with a new task when the project grows: it adds what's missing and never overwrites.
      --layout follows a folder map the client or brief sets, e.g. "02=02_brand/strategy,03=02_brand,08=04_photo,archive=99_archive"
      (keys: 00-10 and archive; unmapped keys keep the default names). It is saved in <root>/.claude/nazar.json, so later
      archive / release / status calls use the same map.
  python scaffold.py archive <path> "<why>" [--root .]
      moves a file or folder into _archive/ (never deletes) and appends a line to _archive/MANIFEST.md
  python scaffold.py release <src_dir> <BRAND> vNN [--root .] [--kind CLIENT|BEHANCE]
      copies a finished output folder to the root as <KIND>_<BRAND>_vNN_<date>/ (real copies, so later rebuilds
      can never rewrite a sent release) and archives the previous release of that kind
  python scaffold.py status [--root .]
      what exists, the current release, SPEC locks still empty
  python scaffold.py --selftest

Never deletes, never overwrites. Client names stay in the client repo, never in the skills repo.
"""
import os, re, shutil, sys, json, time, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
SKILLS = os.path.normpath(os.path.join(HERE, "..", ".."))

FOLDERS = {
    "00": ("00_brief", "what the client gave, untouched, plus brief-summary.md"),
    "01": ("01_research", "nazar-research output: angles, sources, gaps, codes, summary, dataset/ (reference only)"),
    "02": ("02_strategy", "positioning, naming, tagline, messaging (locked lines go to SPEC.md)"),
    "03": ("03_identity", "logo, colour, type, illustration, photo style, brand book"),
    "04": ("04_packaging", "_architecture (formats, SKU list), core-reference/01_versions, 02_dielines, 03_mockups, print-production"),
    "05": ("05_social-media", "profile kit, backdrops, templates, pillars, posts"),
    "06": ("06_web", "structure, design, build, audit"),
    "07": ("07_campaign-ooh", "idea, key visual, adaptations per site, collateral"),
    "08": ("08_photo-video", "shot plans, plates, composites, films"),
    "09": ("09_meetings", "agendas and notes (YYYY-MM_topic.md)"),
    "10": ("10_deliverables", "client PDFs per version"),
    "11": ("11_qa", "QA_CHECKLIST.md (the full checklist as pass/fail per piece) and KIT_LESSONS_PENDING.md (lessons for the kits, logged before any patch)"),
}
SUB = {"04": ["_architecture", "core-reference/01_versions", "core-reference/02_dielines", "core-reference/03_mockups", "print-production"],
       "03": ["logo", "colour", "type"], "05": ["backdrops", "templates", "posts"], "08": ["plates", "films"]}
ARCHIVE = "_archive"


def _cfg_path(root):
    return os.path.join(root, ".claude", "nazar.json")


def _parse_layout(spec):
    """'02=02_brand/strategy,archive=99_archive' -> {'02': '02_brand/strategy', 'archive': '99_archive'}"""
    out = {}
    for part in [p.strip() for p in (spec or "").split(",") if p.strip()]:
        k, _, v = part.partition("=")
        k, v = k.strip(), v.strip().strip("/")
        if k not in FOLDERS and k != "archive" or not v or os.path.isabs(v) or ".." in v.split("/"):
            raise SystemExit(f"bad --layout entry {part!r}: use KEY=relative/folder with KEY in {', '.join(FOLDERS)} or archive")
        out[k] = v
    return out


def layout(root=".", spec=None):
    """The folder names this project uses: defaults, overridden by a saved or given map (a given map is saved)."""
    cfg = json.load(open(_cfg_path(root), encoding="utf-8")) if os.path.exists(_cfg_path(root)) else {}
    lay = dict(cfg.get("layout", {}))
    if spec:
        lay.update(_parse_layout(spec))
        cfg["layout"] = lay
        os.makedirs(os.path.dirname(_cfg_path(root)), exist_ok=True)
        json.dump(cfg, open(_cfg_path(root), "w", encoding="utf-8"), indent=1)
    names = {k: lay.get(k, v[0]) for k, v in FOLDERS.items()}
    names["archive"] = lay.get("archive", ARCHIVE)
    return names


# task -> (steps, research kits, folders, folders added for a new brand)
TASKS = {
    "identity":  ("brief > research > strategy (lock name, tagline) > logo > colour + type > brand book > applications > story > release",
                  ["strategy", "logo", "brand-book", "type", "colour"], ["00", "01", "02", "03", "09", "10"], []),
    "packaging": ("brief > research (category, competitors, shelf, dataset of real packs) > core pack on a real dieline (one approved) > range + family rules > support pieces > shoot > story > release",
                  ["packaging", "dieline", "shoot"], ["00", "01", "04", "08", "09", "10"], ["02", "03"]),
    "rebrand":   ("brief > research (current assets: fame x uniqueness) > keep/change/drop > strategy if positioning moves > mark refresh > system > rollout > release",
                  ["strategy", "logo", "brand-book"], ["00", "01", "02", "03", "09", "10"], []),
    "series":    ("brief > research > style sheet > one finished entry > container > dry run of a month > daily loop (draw, QA, publish on a yes) > weekly consistency QA",
                  ["illustration", "story", "social"], ["00", "01", "03", "05", "11"], []),
    "social":    ("brief > research (feeds, competitors, culture) > pillars > backdrops > templates > first posts > playbook",
                  ["social", "backdrops"], ["00", "01", "05", "09"], ["03"]),
    "campaign":  ("brief > research (place, street media, culture) > idea + routes > key visual > adaptations > mockups in place > release",
                  ["ooh", "strategy"], ["00", "01", "07", "08", "09", "10"], []),
    "web":       ("brief > research (competitor and leader sites, customers) > structure > design > build > audit",
                  ["web"], ["00", "01", "06", "09"], ["03"]),
    "motion":    ("brief > research (idents in the category, specs) > storyboard > review stills > render > exports",
                  ["motion"], ["00", "01", "08", "09"], []),
    "shoot":     ("brief > research (best photography of the category) > shot plan > plates > composites > realism gates",
                  ["shoot", "art-direction", "study"], ["00", "01", "08", "09"], []),
    "piece":     ("brief > short research pass > make > QA", [], ["00", "01"], []),
}


def _w(path, text):
    if os.path.exists(path):
        return False
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    open(path, "w", encoding="utf-8").write(text); return True


def _tasks(arg):
    ts = [t.strip() for t in arg.split(",") if t.strip()]
    bad = [t for t in ts if t not in TASKS]
    if bad:
        raise SystemExit(f"unknown task(s) {bad}; known: {', '.join(TASKS)}")
    return ts


def init(brand, tasks, root=".", new_brand=False, layout_spec=None):
    if not brand.strip() or brand.startswith("-"):
        raise SystemExit(f"'{brand}' is not a project name. Usage: scaffold.py init \"<name>\" --task <tasks>")
    if os.path.isdir(os.path.join(root, "nazar-core", "engine")):
        raise SystemExit("this is the skills folder itself: run init from the project's own folder (or give --root)")
    made = []
    N = layout(root, layout_spec)
    keys = sorted({k for t in tasks for k in TASKS[t][2] + (TASKS[t][3] if new_brand else [])} | {"11"})   # every project gets a QA folder
    for k in keys:
        name, what = N[k], FOLDERS[k][1]
        os.makedirs(os.path.join(root, name), exist_ok=True)
        for sub in SUB.get(k, []):
            os.makedirs(os.path.join(root, name, sub), exist_ok=True)
        if _w(os.path.join(root, name, "README.md"), f"# {name}\n\n{what}\n"):
            made.append(name + "/")
    today = time.strftime("%Y-%m-%d")
    plan = "\n".join(f"- **{t}**: {TASKS[t][0]}" for t in tasks)
    fmap = "\n".join(f"{N[k] + '/':22s}{FOLDERS[k][1]}" for k in keys)
    A, R = N["archive"], N["01"]
    files = {
        "README.md": f"# {brand}: project hub\n\n> Confidential client work. Keep this repo private.\n\n## Task\n{plan}\n\n## Start here\n1. `SPEC.md` (locked decisions)\n2. `STATUS.md` (where we are)\n3. `{R}/summary.md`\n\n## Folder map\n```\n{fmap}\nCLIENT_<BRAND>_vNN_<date>/  release the client receives (latest only at the root)\nBEHANCE_<BRAND>_vNN_<date>/ portfolio release\n{A + '/':22s}superseded, moved never deleted (MANIFEST.md)\n```\n\n## Conventions\n- Images `brand_what-it-shows.jpg` · artwork `sku_size_side_vNN` · notes `YYYY-MM_topic.md`\n- Sent versions are frozen; archive, never delete; show before commit.\n",
        "SPEC.md": f"# {brand}: locked decisions\n\nLock each line in writing before production. A change after the lock costs a rebuild.\n\n| Decision | Value | Locked on |\n|---|---|---|\n| Name |  |  |\n| Tagline |  |  |\n| Core idea (one sentence) |  |  |\n| Palette |  |  |\n| Type |  |  |\n| Scope |  |  |\n\n## Open questions\n- \n",
        "STATUS.md": f"# Status\n\n- {today}: project scaffolded for {', '.join(tasks)}.\n",
        "CLAUDE.md": f"# {brand} (client project)\n\nUse the nazar skills: read `.claude/skills/nazar-core/SKILL.md` and `references/project_playbook.md` first.\nTask(s): {', '.join(tasks)}. Follow the recipe in the playbook, adjusted to the brief.\nResearch goes through `nazar-research` (subagent `nazar-researcher`) into `{R}/`.\nShow previews before big renders and before every commit; commit only on a clear yes.\nPlain messages: look up the exact term first with `nazar-lexicon/engine/lexicon.py find {R}/lexicon \"<message>\"`, never read the whole list.\nA mistake is closed only with its cause, a check and a sweep for similar ones: `nazar-core/engine/mistakes.py add . '<json>'`. Before similar work: `mistakes.py before . \"<task>\"`.\nNever delete: `scaffold.py archive`. Sent versions are frozen.\n",
        ".gitignore": "*.zip\n__pycache__/\n_cache/\n.DS_Store\nThumbs.db\n",
        f"{N['11']}/QA_CHECKLIST.md": "# QA checklist\n\nRun `.claude/skills/nazar-core/references/qa_design.md` on every piece before the owner sees it: one line per check, pass or fail, with the evidence.\n\n| Piece | Check | Pass/fail | Evidence |\n|---|---|---|---|\n",
        f"{N['11']}/KIT_LESSONS_PENDING.md": "# Kit lessons pending (owner OK needed before any patch to the skills)\n\nFormat: date · what happened · evidence · change. Generic only: never a client's name, files or copy. One cause per lesson. See `.claude/skills/nazar-core/references/improve.md`.\n\n",
        f"{A}/MANIFEST.md": "# Archive manifest\n\nMoved here, never deleted. One line per move: date, what, from, why.\n\n",
    }
    for f, t in files.items():
        if _w(os.path.join(root, f), t):
            made.append(f)
    ag = os.path.join(SKILLS, "nazar-research", "agents", "nazar-researcher.md")
    dst = os.path.join(root, ".claude", "agents", "nazar-researcher.md")
    if os.path.exists(ag) and not os.path.exists(dst):
        os.makedirs(os.path.dirname(dst), exist_ok=True); shutil.copy2(ag, dst); made.append(".claude/agents/nazar-researcher.md")
    kits = sorted({k for t in tasks for k in TASKS[t][1]})
    ds = os.path.join(SKILLS, "nazar-research", "engine", "dataset.py")
    if kits and os.path.exists(ds):
        subprocess.run([sys.executable, ds, "plan", os.path.join(root, R), f"{brand}: {', '.join(tasks)}", "--kit", ",".join(kits)],
                       check=False, stdout=subprocess.DEVNULL)
    if made:
        open(os.path.join(root, "STATUS.md"), "a", encoding="utf-8").write(f"- {today}: added {', '.join(made)}\n")
    print(f"{brand}: tasks {tasks}; created {len(made)}: {', '.join(made) or 'nothing new'}")
    return made


def archive(path, why, root="."):
    src = os.path.join(root, path) if not os.path.isabs(path) else path
    if not os.path.exists(src):
        raise SystemExit(f"not found: {path}")
    A = os.path.join(root, layout(root)["archive"])
    dst = os.path.join(A, os.path.basename(os.path.normpath(src)))
    if os.path.exists(dst):
        dst += time.strftime("_%Y%m%d-%H%M%S")
    os.makedirs(A, exist_ok=True)
    shutil.move(src, dst)
    _w(os.path.join(A, "MANIFEST.md"), "# Archive manifest\n\n")
    open(os.path.join(A, "MANIFEST.md"), "a", encoding="utf-8").write(
        f"- {time.strftime('%Y-%m-%d')}: `{os.path.basename(dst)}` from `{os.path.relpath(src, root)}`: {why}\n")
    print("archived", os.path.relpath(src, root), "->", os.path.relpath(dst, root)); return dst


def release(src, brand, ver, root=".", kind="CLIENT"):
    if not re.fullmatch(r"v\d{2}", ver):
        raise SystemExit("version must look like v03")
    name = f"{kind}_{brand.upper()}_{ver}_{time.strftime('%Y-%m-%d')}"
    dst = os.path.join(root, name)
    if os.path.exists(dst):
        raise SystemExit(f"{name} exists: a sent release is frozen; bump the version")
    for old in sorted(d for d in os.listdir(root) if d.startswith(f"{kind}_{brand.upper()}_v") and d != name):
        archive(old, f"superseded by {name}", root)
    shutil.copytree(src, dst)                       # real copies: a rebuild can never rewrite what was sent
    open(os.path.join(root, "STATUS.md"), "a", encoding="utf-8").write(f"- {time.strftime('%Y-%m-%d')}: released {name}\n")
    print("released", name); return dst


def status(root="."):
    rel = sorted(d for d in os.listdir(root) if re.match(r"(CLIENT|BEHANCE)_.+_v\d{2}_", d))
    N = layout(root)
    have = sorted({N[k] for k in FOLDERS if os.path.isdir(os.path.join(root, N[k]))})
    empty = []
    sp = os.path.join(root, "SPEC.md")
    if os.path.exists(sp):
        empty = [m.group(1).strip() for m in re.finditer(r"^\|\s*([^|]+?)\s*\|\s*\|", open(sp, encoding="utf-8").read(), re.M)]
    r = dict(folders=have, releases=rel, spec_unlocked=empty,
             research_summary=os.path.exists(os.path.join(root, N["01"], "summary.md")))
    print(json.dumps(r, indent=1)); return r


def selftest():
    import tempfile
    root = tempfile.mkdtemp(prefix="nazar_scaffold_")
    init("Testbrand", ["packaging"], root)
    assert os.path.isdir(os.path.join(root, "04_packaging", "core-reference", "01_versions"))
    assert not os.path.exists(os.path.join(root, "05_social-media")) and not os.path.exists(os.path.join(root, "02_strategy"))
    assert os.path.exists(os.path.join(root, "01_research", "summary.md"))
    for t in TASKS:                                                       # a QA folder for every task, never overwritten
        qr = tempfile.mkdtemp(prefix="nazar_qa_"); init("Qa", [t], qr)
        assert os.path.isfile(os.path.join(qr, "11_qa", "QA_CHECKLIST.md")) and os.path.isfile(os.path.join(qr, "11_qa", "KIT_LESSONS_PENDING.md")), t
    open(os.path.join(root, "11_qa", "KIT_LESSONS_PENDING.md"), "a").write("kept"); init("Testbrand", ["packaging"], root)
    assert open(os.path.join(root, "11_qa", "KIT_LESSONS_PENDING.md")).read().endswith("kept")
    open(os.path.join(root, "SPEC.md"), "a").write("kept")
    init("Testbrand", ["social"], root)                                   # project grows; nothing overwritten
    assert os.path.isdir(os.path.join(root, "05_social-media")) and open(os.path.join(root, "SPEC.md")).read().endswith("kept")
    init("Newco", ["packaging"], tempfile.mkdtemp(), new_brand=True)
    out = os.path.join(root, "out"); os.makedirs(out); open(os.path.join(out, "a.pdf"), "w").write("1")
    r1 = release(out, "Testbrand", "v01", root); open(os.path.join(out, "a.pdf"), "w").write("2")
    assert open(os.path.join(r1, "a.pdf")).read() == "1"                   # copies, not links
    os.rename(r1, r1.replace(time.strftime("%Y-%m-%d"), "2000-01-01"))
    release(out, "Testbrand", "v02", root)
    rel = [d for d in os.listdir(root) if d.startswith("CLIENT_")]; assert len(rel) == 1 and "_v02_" in rel[0]
    assert "CLIENT_TESTBRAND_v01" in open(os.path.join(root, "_archive", "MANIFEST.md")).read()
    s = status(root); assert "Name" in s["spec_unlocked"] and s["research_summary"]
    # a client-set folder map: folders, research, archive and status all follow it, and later calls remember it
    lr = tempfile.mkdtemp(prefix="nazar_layout_")
    init("Mapco", ["identity", "shoot"], lr, layout_spec="02=02_brand/strategy,03=02_brand,08=04_photo,archive=99_archive")
    for d in ("02_brand/strategy", "02_brand/logo", "04_photo/plates", "99_archive"):
        assert os.path.isdir(os.path.join(lr, d)), d
    assert not os.path.exists(os.path.join(lr, "02_strategy")) and not os.path.exists(os.path.join(lr, "_archive"))
    assert os.path.exists(os.path.join(lr, "01_research", "summary.md")) and "99_archive/" in open(os.path.join(lr, "README.md")).read()
    open(os.path.join(lr, "old.txt"), "w").write("x"); archive("old.txt", "test", lr)        # no --layout: read from nazar.json
    assert os.path.exists(os.path.join(lr, "99_archive", "old.txt"))
    assert "02_brand" in status(lr)["folders"]
    try:
        _parse_layout("02=../outside"); raise AssertionError("escaped the root")
    except SystemExit:
        pass
    for bad, where in (("--help", tempfile.mkdtemp()), ("Brand", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))):
        try:
            init(bad, ["piece"], where)
        except SystemExit:
            continue
        raise AssertionError(f"init accepted {bad} in {where}")          # a flag is not a name; never scaffold inside the skills folder
    print("SELFTEST PASS")


if __name__ == "__main__":
    a = sys.argv[1:]
    def opt(k, d=None):
        return a[a.index(k) + 1] if k in a else d
    root = opt("--root", ".")
    if not a or a[0] in ("-h", "--help") or "-h" in a or "--help" in a:
        print(__doc__)
    elif a[0] == "--selftest":
        selftest()
    elif a[0] == "tasks":
        for t, (steps, kits, f, nb) in TASKS.items():
            print(f"{t:10s} {steps}\n{'':10s} folders {', '.join(FOLDERS[k][0] for k in f)}" + (f" (+ {', '.join(FOLDERS[k][0] for k in nb)} for a new brand)" if nb else "") + "\n")
    elif a[0] == "init":
        init(a[1], _tasks(opt("--task", "piece")), root, "--new-brand" in a, opt("--layout"))
    elif a[0] == "archive":
        archive(a[1], a[2], root)
    elif a[0] == "release":
        release(a[1], a[2], a[3], root, opt("--kind", "CLIENT"))
    elif a[0] == "status":
        status(root)
