---
name: nazar-lexicon
description: Nazar Studio's professional vocabulary kit. Use at the start of any creative or design project (AI images, photography, UI/UX, web, film, animation, illustration, 3D, packaging, type, fashion, sound, any field) to research, in depth and for this exact project, the named looks, movements, techniques, concepts and faults that could lift it, down to the ones only specialists know, and to turn them into named directions. Use it again whenever a person describes something in rough words ("softer from the side", "blur it but aesthetic", "that raw web style") or wishes vaguely ("make it pop", "looks boring", "any ideas?"), to catch the exact term and to offer better concepts before writing a prompt, a layout, a shot plan or code. Looks up only the lines a message touches, so it costs almost no tokens. Pair with nazar-research (method) and every kit that makes something.
---

# Nazar lexicon: understood exactly, offered better

Read `../nazar-core/SKILL.md` first. A person types "blur it, but nice". A photographer hears five different things: bokeh, panning blur, intentional camera movement, halation, a tilt-shift plane. This kit researches those words for one project, catches the right one when the person speaks roughly, and offers ones they never heard of.

**The person's words and idea lead.** The list says what they may mean and what else is possible. It never corrects how they talk.

## Build it (at intake, in the background)
1. Name the fields the brief brings (two to four), one line why. If the brief does not say what is being made, for whom or where it will be seen, ask that with the core intake questions; start on what is known without waiting.
2. A list in `words/` fits what this project makes? `python engine/lexicon.py start <dir> <name>` takes it over, so the research begins one level deeper. `images` = photography and generated pictures, `interface` = screens and web, `identity` = brand and print. None fits: take none. `<dir>` = `<project>/01_research/lexicon`.
3. `python engine/lexicon.py spawn <dir> "<brief>" --fields "field; field"` prints the full research prompt. Give it to the `nazar-researcher` subagent as it is (no subagent: follow the printed steps yourself). How it maps an unknown field, digs in five layers, keeps every term about this project and knows when to stop: `references/research.md`.
4. `python engine/lexicon.py report <dir>` must be clean: no open branch, no missing card, no direction built on an unknown term. Research costs real tokens (a three-branch pass in our test: about 100,000); only lookups are nearly free. For a quick pass, research the two or three branches the brief leans on most and tell the person which branches are still open.
5. `python engine/lexicon.py book <dir>` and **give them `dictionary.html`:** their project's words on one offline page. They search roughly ("soft light"), filter by area, topic, kind or level, tap words and copy them, or read them before they dictate. It is made by script (no tokens) and renews itself on `add` and `learn`.
6. **Show the person the directions,** not the list: five to eight named ideas, one sentence each, with your pick and why.

A one-off resize or file job has no craft words to get wrong: skip the kit.

## Use it (without ever reading the list)
| They write | Do | Answer |
|---|---|---|
| something rough: "light from the side so the texture shows" | `lexicon.py find <dir> "<message>"` | "Raking light, so the throwing rings cast lines." Then work |
| a vague wish: "feels flat", "make it pop", "any ideas?" | `lexicon.py propose <dir> "<message>"` | one or two offers with a reason and your pick |
| at a real choice: a new scene, screen, page or chapter | `propose` with the effect it needs | offers inside your plan, not as an extra question |
| an exact term | nothing | just work |

- **With the hook** (recommended) both arrive by themselves; most messages match nothing and cost nothing. Offer it once, add it to the project's `.claude/settings.json` only after a yes, with the Python and the path that work there (run it once by hand first):
  ```json
  {"hooks": {"UserPromptSubmit": [{"hooks": [{"type": "command", "timeout": 5, "command": "python .claude/skills/nazar-lexicon/engine/lexicon.py hook"}]}]}}
  ```
- **Matching by meaning, when the words miss.** The script compares words. If someone is describing something and nothing arrived for that part of the message, run `lexicon.py index <dir>` (term names only, about 5 tokens a term), pick by meaning and `show` it. Once they say yes or carry on with it, `learn` their phrase: next time it arrives by itself, for free. Never `learn` a guess. At most once per message, never for orders like "move the logo".
- `[card]` = the detail exists: `lexicon.py show <dir> "<term>"`, only when you are about to make that thing.
- Two meanings for one phrase: ask in one line if they lead to different work, otherwise take the one that fits the brief.
- **Offer, don't lecture:** at most two terms a time, each with what they would *see*. Refused once: don't offer it again, note it in `gaps.md`.
- **Never load `lexicon.jsonl` whole, never stack terms into a prompt.** One or two exact terms inside a described scene, as in `../nazar-prompts/SKILL.md`.

## Keep it alive
- A phrase of their own: `lexicon.py learn <dir> "<phrase>" "<term>"`.
- They correct a meaning: fix the line, `"by": "person"`. Their meaning wins in their project.
- A new field enters the job, or a wish gets nothing from `propose`: add the branch to `map.md` (`- field > branch: what the project needs from it`, and one line `Things: ...` with the project's concrete nouns) and run only that. `add` refuses a branch that is not there.

## What it cannot do
It matches words, not intent: a phrase nobody listed finds nothing, so phrases grow with use. It can't tell whether a meaning is right or an idea is good; sources, the person and your eye do.

## Files
| Path | What |
|---|---|
| `engine/lexicon.py` | spawn, start, add, next, find, propose, show, learn, report, index, book, hook; `--selftest` |
| `engine/book.html` | the dictionary page's layout |
| `references/research.md` | any project: branches, five layers, sources, the bar for a term, stop rule, directions, trial |
| `words/` | researched general lists to start from |
| `LESSONS.md` | what failed on real work |
