"""render_queue.py: one line of render jobs, one at a time, where only a fresh result counts. Plain Python.

  python render_queue.py dry jobs.json                 check every job's inputs, programs and free disk; run nothing
  python render_queue.py run jobs.json [--log DIR] [--min-free-gb 5]
  python render_queue.py --selftest

jobs.json = [{"name": "shot1", "cmd": ["blender", "-b", "a.blend", "-P", "shot.py"], "needs": ["a.blend"], "expect": ["out/shot1.png"],
              "min_bytes": 1000, "cwd": "."}]     paths in needs and expect are read from cwd

Rules it keeps: an old output is moved aside to <name>.old-<time> before the job, never deleted, so a crash cannot pass as a new picture; a job is
good only with exit code 0 AND every expected file written by this run; the line stops at the first failure (--keep-going to go on); a second
line cannot start while the first is alive; a lock left by a dead process is taken over. Add --python-exit-code 1 to Blender's command:
without it Blender can end with 0 after a Python error.
What it cannot do: it does not look at the pictures and does not measure memory."""
import json, os, shutil, subprocess, sys, time

def alive(pid):
    if os.name == "nt":
        import ctypes
        k = ctypes.windll.kernel32; h = k.OpenProcess(0x1000, False, int(pid))
        if not h: return False
        c = ctypes.c_ulong(); k.GetExitCodeProcess(h, ctypes.byref(c)); k.CloseHandle(h); return c.value == 259
    try: os.kill(int(pid), 0); return True
    except ProcessLookupError: return False
    except PermissionError: return True

def at(job, p): return os.path.join(job.get("cwd") or ".", p)

def dry(jobs, min_free_gb=5.0):
    bad = []; names = [j.get("name") for j in jobs]; outs = [os.path.abspath(at(j, e)) for j in jobs for e in j.get("expect", [])]
    if len(set(names)) < len(names) or None in names: bad.append("every job needs its own name")
    if len(set(outs)) < len(outs): bad.append("two jobs write the same file")
    for j in jobs:
        n = j.get("name")
        if not j.get("expect"): bad.append("%s: no expected file, a result could not be proven" % n)
        if not (shutil.which(j["cmd"][0]) or os.path.exists(at(j, j["cmd"][0]))): bad.append("%s: program not found: %s" % (n, j["cmd"][0]))
        bad += ["%s: input missing: %s" % (n, p) for p in j.get("needs", []) if not os.path.exists(at(j, p))]
    free = shutil.disk_usage(jobs[0].get("cwd") or "." if jobs else ".").free / 1e9
    if free < min_free_gb: bad.append("only %.1f GB free, %.1f wanted" % (free, min_free_gb))
    return bad

def run(jobs, log=".", min_free_gb=5.0, keep_going=False):
    os.makedirs(log, exist_ok=True); lock = os.path.join(log, "queue.lock")
    if os.path.exists(lock):
        pid = open(lock).read().strip()
        if pid.isdigit() and alive(pid): raise RuntimeError("a line is already running (process %s)" % pid)
        os.remove(lock)
    fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY); os.write(fd, str(os.getpid()).encode()); os.close(fd); state = []
    try:
        for j in jobs:
            t = time.time(); why = dry([j], min_free_gb); rc = None
            if not why:
                for e in (at(j, e) for e in j["expect"]):
                    if os.path.exists(e): os.replace(e, "%s.old-%d" % (e, time.time_ns()))
                    os.makedirs(os.path.dirname(os.path.abspath(e)), exist_ok=True)
                with open(os.path.join(log, j["name"] + ".log"), "w") as f:
                    rc = subprocess.run(j["cmd"], stdout=f, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, cwd=j.get("cwd")).returncode
                if rc: why.append("exit code %d" % rc)
                why += ["not written: " + e for e in j["expect"] if not (os.path.exists(at(j, e)) and os.path.getsize(at(j, e)) >= j.get("min_bytes", 1))]
            state.append(dict(name=j["name"], ok=not why, why=why, exit=rc, seconds=round(time.time() - t, 1)))
            tmp = os.path.join(log, "status.tmp"); open(tmp, "w").write(json.dumps(state, indent=1)); os.replace(tmp, os.path.join(log, "status.json"))
            print("%s %s %s" % ("done  " if not why else "FAILED", j["name"], "; ".join(why)), flush=True)
            if why and not keep_going: break
    finally: os.remove(lock)
    return state

def selftest():
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        py = sys.executable; w = lambda f: [py, "-c", "open(r'%s','w').write('new')" % os.path.join(d, f)]; o = os.path.join(d, "a.txt"); open(o, "w").write("old")
        J = lambda n, c, f: dict(name=n, cmd=c, expect=[os.path.join(d, f)])
        s = run([J("good", w("a.txt"), "a.txt")], d, 0); assert s[0]["ok"] and open(o).read() == "new"
        assert [open(os.path.join(d, f)).read() for f in os.listdir(d) if f.startswith("a.txt.old-")] == ["old"], "the old file is kept aside"
        s = run([J("silent", [py, "-c", "pass"], "a.txt"), J("next", w("b.txt"), "b.txt")], d, 0)
        assert len(s) == 1 and not s[0]["ok"] and "not written" in s[0]["why"][0], "exit 0 without a new file fails, and the line stops"
        s = run([J("crash", [py, "-c", "raise SystemExit(3)"], "c.txt"), J("next", w("b.txt"), "b.txt")], d, 0, True); assert [x["ok"] for x in s] == [False, True]
        lock = os.path.join(d, "queue.lock"); open(lock, "w").write(str(os.getpid()))
        try: run([], d, 0); raise SystemExit("a second line must be refused")
        except RuntimeError: os.remove(lock)
        p = subprocess.Popen([py, "-c", "pass"]); p.wait(); open(lock, "w").write(str(p.pid)); run([], d, 0); assert not os.path.exists(lock), "a dead lock is taken over"
        b = dry([dict(name="x", cmd=["no_such_program_q"], needs=["nope"], expect=["o"]), dict(name="x", cmd=[py], expect=["o"])], 0); assert len(b) == 4, b
    print("render_queue selftest PASS")

if __name__ == "__main__":
    a = sys.argv[1:]
    if "--selftest" in a: selftest()
    elif len(a) > 1 and a[0] in ("dry", "run"):
        jobs = json.load(open(a[1], encoding="utf-8")); g = float(a[a.index("--min-free-gb") + 1]) if "--min-free-gb" in a else 5.0; bad = dry(jobs, g)
        print("\n".join(bad) or "dry run clean, %d jobs" % len(jobs))
        if bad or a[0] == "dry": sys.exit(bool(bad))
        s = run(jobs, a[a.index("--log") + 1] if "--log" in a else ".", g, "--keep-going" in a); sys.exit(0 if len(s) == len(jobs) and all(x["ok"] for x in s) else 1)
    else: print(__doc__)
