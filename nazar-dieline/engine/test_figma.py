#!/usr/bin/env python3
"""Known-answer test for figma.py.

Proves: the frame is the flat size plus bleed and 2 mm each side at 72/25.4 px per mm (true size), a text block on an upright
panel becomes editable text at the right pixel size, a panel with no artwork gets no steps, and the dieline is the top step.
Does not prove: that Figma or the MCP plugin accepts the plan.
Run: python test_figma.py
"""
import json, os, sys, tempfile
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dieline as dl
import figma as fg


def run():
    assert fg.K == 72 / 25.4
    assert fg.rgb("#FF8000") == {"r": 1.0, "g": 0.502, "b": 0.0}
    job = {"style": "rte", "L": 60, "W": 30, "D": 120, "caliper": 0.5, "bleed": 3,
           "art": {"bg": "#FFFFFF", "panels": {"Front": {"blocks": [{"type": "text", "text": "HELLO", "x": 0, "y": 0.5, "size": 10}]}}}}
    d = dl.Drawing("t", "rte", job)
    dl.STYLES["rte"](d, job)
    with tempfile.TemporaryDirectory() as tmp:
        path, n = fg.plan(d, tmp)
        doc = json.load(open(path, encoding="utf-8"))
    steps = doc["steps"]
    assert n == len(steps) and doc["frame_mm"] == [210.0, 219.45], doc["frame_mm"]     # 200 x 209.45 flat + 2 x 5
    assert steps[0]["tool"] == "create_frame" and abs(steps[0]["args"]["width"] - 210 * 72 / 25.4) < 0.01
    texts = [s["args"] for s in steps if s["tool"] == "create_text"]
    assert [t["text"] for t in texts] == ["HELLO"] and abs(texts[0]["fontSize"] - 28.35) < 0.01, texts
    assert not [s for s in steps if str(s["args"].get("name", "")).startswith(("Back ·", "Panel · Back"))]
    assert steps[-1]["args"]["name"].startswith("DIELINE")


if __name__ == "__main__":
    run()
    print("FIGMA SELFTEST PASS")
