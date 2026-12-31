# Improving the kit from your own work

## First: close the mistake inside the project
A fix is not a lesson. Whoever finds a fault (you, a reviewer, the person) closes it in this order, before going on:
1. **Cause, in one line.** Not what went wrong but why it could happen. "Be more careful" is no answer.
2. **A check that would have caught it:** a text search or a test. A question for the eye is allowed only the first time.
3. **Sweep.** Fix every similar case, also those nobody mentioned, in the same go.
4. **Keep it:** `engine/mistakes.py add <project> '<json>'` does 2 to 4 and prints every other case. Not closed until `sweep` is clean.
5. **Before similar work,** `mistakes.py before <project> "<task>"` shows past ones, at most five lines. `studio.py brief` does it for the first message. Give the same lines to every subagent.
6. **Happened again?** `mistakes.py again <project> <id>`: from now on only an automatic check counts.

At the end of the job `mistakes.py report` prints the lines for the kit's `LESSONS.md`. They follow the steps below, with the user's okay.

The kits are a starting point. They get better when the person using them says what broke, and when the work shows where a rule was wrong, missing or too loose. Any Claude running a `nazar-*` kit does this as part of the job.

## When to look for an improvement
- A rule was followed and the result was still wrong (the check passed, a human saw the fault).
- An engine gave a number or verdict the user overruled.
- The user corrected the same thing twice.
- A step was skipped because it didn't fit this kind of job.
- A real asset exposed a limit the docs don't mention (a resolution, a script, a file type).

## What to do, in order
1. **Say it in one line** at the end of the job: "This rule failed here because X."
2. **Log it** in `LESSONS.md` in the kit's folder (create it if missing), one entry each:
   `date · kit · what happened · what the evidence was · proposed change`.
   Keep the evidence in the entry: the measurement, the check, the user's words. A hunch without evidence goes in as a hunch.
3. **Propose the patch.** Name the exact file and the exact line or rule to change. Don't edit a shipped `SKILL.md`, reference or engine silently.
4. **Patch only with the user's okay**, then test on the asset that exposed the problem and on one other, so the fix doesn't just fit one case.
5. **If an engine was wrong, fix the engine and add the failing case as a test** rather than adding a note that says "be careful".

## Rules for good lessons
- One lesson, one cause. Don't bundle.
- Prefer a measurable rule to adjectives ("accent below 3:1 on the background" beats "low contrast").
- A lesson from one client's taste goes in that user's own PATTERN or brand file, not in the kit. The kit holds what is true for most jobs.
- Don't loosen a safety rule (client logos, AI imagery approval, licences, nudity, privacy) because a job was inconvenient.
- Remove or correct a lesson that later turns out wrong. Don't leave stale ones.
- Cite the source when a lesson rests on research, the same way the references do.
- **See it fail without the rule first.** Run the task as it is today; if nothing goes wrong, the rule is not needed. After the patch, run the same task again.

## What never goes in a lesson or a patch
Client names, brand names under NDA, contact details, unreleased copy, private archives or anyone's voiceprint content. Describe the case generically ("a bilingual snack pack with a 90 mm tall label").

## If the user shares the kit (open-source users)
Ask **once per project** whether they want to share generic lessons and the project's pathway with the open-source kits: `engine/contribute.py ask`, record the answer with `contribute.py set yes|no|later` (default no). If yes, at each release: `contribute.py preview` (scrubbed), the user reads every line, then `contribute.py send` only after a yes to that text. Full flow: `project_playbook.md` section 5.

## Run it as a loop on a real archive
This is the loop the case study in the README ran, and the one to repeat on any job:
1. **Directions.** The person says what to reference, what to follow and what to avoid, in the words they would really use (exact files to place, what never to redraw, faces, tone, what must not look AI-made).
2. **Measure.** Build the pattern from part of their work (`nazar-voiceprint/engine/portfolio.py`, then `score_pattern.py --build`). Hold the rest back. Never let held-back pieces into the pattern.
3. **Make.** Run the brief with the kit, and (for a fair test) give a fresh agent the same directions with no kit.
4. **Chain the engines** on what came out: `nazar-core/engine/chain_check.py` runs colour contrast, language, layout, copy lint and the pattern score in order.
5. **Score and compare** with the held-out real pieces and the no-kit run. Say what the gap is made of.
6. **Log what failed** in `LESSONS.md`, patch the kit with the user's okay, run again.
Treat the engine-on-files tests as the first layer only. The case study, with its prompt and test case, is the one that touches the real scenario.
