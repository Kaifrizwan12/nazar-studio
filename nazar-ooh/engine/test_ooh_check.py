#!/usr/bin/env python3
"""Known-answer test for ooh_check.py.

Proves: MUTCD 30 ft per inch (300 ft needs 10 in), the USSC busy-layout multipliers, the 20/20 eye chart (5 arcmin is 5.24 in
at 300 ft), time in view at a given speed, the word-count and WCAG contrast boundaries, and the command line.
Does not prove: that the legibility figures suit a given road, or that the read-time estimate is true.
Run: python test_ooh_check.py
"""
import json, os, subprocess, sys
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ooh_check as oc


def run_one(words=5, cap=14, speed=45, busy="clean", **kw):
    r = oc.check(" ".join(["go"] * words), 300, speed, cap, busy=busy, **kw)
    return r, {n: v for n, v, _ in r["checks"]}


def run():
    assert abs(oc.contrast("#000000", "#ffffff") - 21) < 1e-6
    r, v = run_one(cap=10)
    assert r["min_cap_in"] == 10.0 and r["eye_chart_floor_in"] == 5.24 and v["letter height"] == "ok", r
    assert run_one(cap=9.9)[1]["letter height"] == "fail"
    assert run_one(busy="moderate")[0]["min_cap_in"] == 12.0 and run_one(busy="busy")[0]["min_cap_in"] == 14.9
    assert run_one(cap=10, li=40)[0]["min_cap_in"] == 7.5
    assert [run_one(words=n)[1]["words"] for n in (7, 8, 10, 11)] == ["ok", "warn", "warn", "fail"]
    # 45 mph is 66 ft/s: 300 ft is in view 4.5 s, so 9 words (4.5 s) fit and 10 words do not
    r, v = run_one(words=9)
    assert r["in_view_s"] == 4.5 and r["read_s_est"] == 4.5 and v["read time"] == "ok", r
    assert run_one(words=10)[1]["read time"] == "fail"
    got = [run_one(fg=c, bg="#ffffff")[1]["contrast"] for c in ("#000000", "#767676", "#777777")]
    assert got == ["ok", "warn", "fail"], got
    assert "contrast" not in run_one()[1]
    p = subprocess.run([sys.executable, "-B", os.path.join(HERE, "ooh_check.py"), "Buy it", "--distance-ft", "300",
                        "--cap-height-in", "6", "--json"], capture_output=True, text=True)
    assert p.returncode == 0, p.stderr
    assert ["letter height", "fail"] in [c[:2] for c in json.loads(p.stdout)["checks"]], p.stdout


if __name__ == "__main__":
    run()
    print("OOH_CHECK SELFTEST PASS")
