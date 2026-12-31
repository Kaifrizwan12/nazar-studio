#!/usr/bin/env python3
"""Known-answer tests for the brief step (tags.py, studio.py brief). Run: python test_tags.py

Cases come from real runs where the brief step under-read a long, multi-job brief:
- the prompt was cut at 300 characters with no marker, so the reader could not tell it was cut;
- auto-tagging kept only the first two jobs, so a full identity brief lost packaging, campaign, web and motion;
- there was no campaign tag, so posters and campaign work fell through.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("NAZAR_HOME", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_test_home_does_not_exist"))
import tags, studio

FULL = ("Full studio job for a new spice brand: design a new logo and a brand book, packaging for five jars with dielines, "
        "a launch campaign with three posters, social posts for Instagram, a landing page website, an animated logo sting, "
        "a product shoot and a Behance case study.")


def test_prompt_shown_whole_or_visibly_cut():
    assert tags.prompt_line("short prompt") == "Prompt: short prompt"
    long = "word " * 200                                             # 1000 characters
    line = tags.prompt_line(long)
    assert "characters not shown; the whole prompt was read" in line, line[-120:]
    assert len(line) < 720


def test_full_brief_keeps_every_job():
    tg, _, _ = tags.auto_tags(FULL)
    for need in ("logo", "packaging", "campaign", "post", "web", "motion", "shoot", "casestudy"):
        assert need in tg, (need, tg)


def test_specific_format_still_wins_over_post():
    tg, _, _ = tags.auto_tags("6 slides for a carousel about our new menu")
    assert "carousel" in tg and "post" not in tg, tg


def test_campaign_tag_resolves():
    out = tags.expand("three posters and a key visual #campaign")
    assert "Job: a campaign" in out and "nazar-ooh" in out, out[:400]


def test_studio_brief_uses_full_prompt():
    out = studio.brief(FULL)
    assert "Job: a campaign" in out and "Job: packaging" in out and "Job: a website" in out, out[:600]


def test_daily_illustration_series_is_tagged():
    tg, _, _ = tags.auto_tags("a year-long illustrated journal: one drawn object every day on a shelf")
    assert "illustration" in tg and "series" in tg and "motion" not in tg, tg
    assert "series" not in tags.auto_tags("a landing page website for a bakery that bakes a fresh loaf every day, with Office 365")[0]
    assert "Job: a long series" in tags.expand("one drawing a day #series")


def test_one_poster_is_not_a_campaign():
    assert tags.auto_tags("need a poster for our night market")[0] == ["poster"]
    assert "campaign" in tags.auto_tags("posters for the launch")[0]
    assert tags.auto_tags("a campaign with a poster")[0] == ["campaign"]


def test_bottle_and_shot_bring_in_the_shoot():
    tg = tags.auto_tags("my own perfume: need the bottle, label, box and one beautiful shot for launch")[0]
    assert "packaging" in tg and "shoot" in tg, tg
    out = tags.expand("need the bottle, label, box and one beautiful shot for launch")
    assert "nazar-blender" in out and "nazar-research" in out, out


def test_hex_colours_are_not_tags():
    p = "palette #b08d4a, #f4f1ea and #b3202a on the dial, 3 posters #campaign"
    assert tags.prompt_tags(p) == ["campaign"], tags.prompt_tags(p)
    out = tags.expand(p)
    assert "Tags not recognised" not in out, out
    out2 = studio.brief("design a new logo for a spice brand in #b08d4a and #f4f1ea")             # hex only: still auto-tagged, never 'unrecognised'
    assert "Tags not recognised" not in out2 and "AUTO-TAGGED" in out2 and "Job: a new logo or identity" in out2, out2[:300]


def test_render_hardware_question_when_blender_missing():
    none = lambda name: None
    q = tags.render_hardware("macro renders of the product", ["shoot"], which=none, cpus=16, gpu=True)
    assert q and "Blender is not on the PATH" in q[0] and len(q[1]) == 3, q
    assert tags.render_hardware("film in Blender Cycles", [], which=none, cpus=16, gpu=True)          # a named 3D tool counts without a tag
    have = lambda name: "/bin/blender" if name == "blender" else None
    assert tags.render_hardware("renders", ["motion"], which=have, cpus=16, gpu=False) is None         # tool and CPU fine
    slow = tags.render_hardware("renders", ["motion"], which=have, cpus=4, gpu=False)
    assert slow and "4 CPU threads" in slow[0]
    assert tags.render_hardware("a poster", ["campaign"], which=none, cpus=1, gpu=False) is None         # nothing renders


if __name__ == "__main__":
    n = 0
    for name, fn in list(globals().items()):
        if name.startswith("test_") and callable(fn):
            fn(); n += 1; print("ok", name)
    print(f"PASS {n} tests")
