# Chapter 27: order of work and gates, stopping, review, reports

Use for any job with more than one picture. Engines and settings live in the chapters named.

## 1. The order, and the gate after each step
Never work on a later step while an earlier gate is open: a light fix on a wrong shape is wasted.

| Step | Gate: go on only when | Open |
|---|---|---|
| 0 Target | one reference per picture; what must be seen is listed; "can we match it?" answered before anyone is promised | 18 |
| 1 Numbers | sizes, counts, lens, final pixels in one file; parts loaded from the locked export and compared in size | 03, 01 |
| 2 Shape | closed, no shared planes, no inward or folded faces (`engine/mesh_check.py`) | 04 |
| 3 Logic | parts counted against the data; everything touches or is carried; every slot has a floor, every screw and axle a seat; every state and pose run | 09 |
| 4 Material | maps seen flat beside a photo; true values; one neutral bright light | 10 to 15 |
| 5 Light | one recipe per material, mood last; every lamp in a light group | 16 |
| 6 Camera | outline, focus, hidden parts, crop known before the render | 17 |
| 7 Small test | looked at beside the reference at 100 %; one finished piece of each kind before the set is multiplied (factories prove a first article before volume [S15]) | 21 |
| 8 Full size | memory and time tested; the settings file alone remakes the picture | 19, 22 |
| 9 Repair | at the cause, in every picture that shows it | 21 |
| 10 Check | `engine/picture_check.py`, then section 3 | 22 |

- Work part by part, then the whole product.
- One plan file. The list of fixes is frozen for a round; new asks wait for the next.
- For one fault, render a small region around it; the full frame once, at the end.

## 2. What stops the line
| Event | Do |
|---|---|
| Script error, or an output not written by this run (exit code, file time) | stop; an old picture passes every look check |
| First job of a queue not confirmed running, or its output missing | stop the queue |
| Locked source changed, disk low, several failures in a row | stop all; one failed quality gate alone is set aside |
| A part missing, floating, or impossible | back to step 2 or 3; no look review |
| A value outside its sane range | the tool refuses it |
| Two fixes of one fault failed | find the cause they share, or change the design so the problem is not needed |
| Deleting anything | name item and size, wait for a yes |

The "two" is a working rule from real jobs, not a studied number.

## 3. Checking a picture, in this order
| # | Question | How |
|---|---|---|
| 1 | Is it a real object? | beside a real photo at 100 %, never only beside your own last or small version. Set into a scene: render it grey in that scene; its light and shade must match |
| 2 | Is it logical? | count parts against the data; compare numbers across pictures and pages |
| 3 | Is each part right? | list the largest local change per part, never only the average |
| 4 | Is the whole right? | light, hierarchy, then sharpness |

- A measure for a fault is tried on one clean and one faulty picture before it decides anything.
- A repair becomes a default only after it passes at 100 % on the spot and in three camera families (front, three-quarter, close).
- Prove "nothing changed" in two steps: source files byte by byte, then old and new picture aligned and measured part by part.

## 4. Changing things
| Rule | Why (seen in real work) |
|---|---|
| Change one thing, render, compare | two changes prove nothing |
| What is right stays; a change goes in only if it wins beside the current one | a liked material redrawn twice lost its detail |
| Put the last liked version under the new light before redrawing it | the fault was often the light |
| "Too thin", "too big": try the middle step; show old, middle, strong together | the first answer overshot, then came the opposite note |
| Before replacing a shared picture or part, list everyone who reads it | a fix for one page broke another |
| Patch a copy; compare with the live file before swapping | silent overwrites |

## 5. Reviewer
- The maker first checks every sheet at full size, with measured gaps. Then an independent reviewer: someone, or a fresh agent, who did not make it.
- Give the reviewer: the reference, the data (counts, sizes), the questions of section 3 in order, and the output form: fault, place, evidence.
- Run a separate logic pass before any look review. Reviews that judge looks pass pictures with missing parts.
- A reviewer's claim is measured, or seen at full size, before anyone acts on it. Small sheets produce confident false alarms.

**Language model as judge** (measured on text answers, not on pictures [S13]; treat as a warning):

| Bias | Measured | Guard |
|---|---|---|
| Position | GPT-4 gave the same verdict in only 65 % of swapped pairs | ask in both orders; count a win only if it wins both |
| Verbosity | two of three judges were fooled 91 % of the time by a longer repetitive answer | ask for findings, not essays; do not reward length |
| Own style | inconclusive in the study | do not let the maker's own session judge |

## 6. Checklists
A list is not proof that it works: a province-wide mandated surgical checklist showed no significant gain in deaths or complications [S14]. So (not tested): keep it short; one observable pass or fail per line; the person who checks ticks, not the person who planned; retire lines that never catch anything, add one for each fault that escaped.

## 7. Reports and approval
| Say | Only when |
|---|---|
| "Passed my checks" | your gates passed; this is not approval |
| "Approved" | the person who decides said yes to that exact version |
| "Done" | the output was opened after this run wrote it |

A report holds: what changed, where it is, what failed or was not tried, what needs a decision.

- Keep the list of picked and approved items. Dropping one needs a reason and a yes.
- A lock stores file, date, version and who said yes.
- Closing: finals and every input inside the project (nothing in temporary or "draft" folders); test that a fresh copy remakes them; three pages: start here, latest finals with recipe, how to re-render.
- After each job write each lesson as: what went wrong, evidence, what fixed it. A lesson that changes no step, tool or list dies.

## 8. Process faults
| You see | Cause | Fix |
|---|---|---|
| Passed every check, still looks drawn | compared only with its own earlier version | section 3, question 1 |
| Rounds of retouching, same complaint | cause is upstream (scene, light, shape) | two-fix rule; go back up the table in section 1 |
| Part missing, three reviews passed | looks reviewed, never counted | logic pass |
| "Nothing changed" proved wrong | only an average, or only framing, compared | local and two-step proof |
| Yesterday's picture shipped as new | only "file exists" was checked | chapter 22 |
| Finals disagree with the plan | several plan files | one plan; archive the old |

Sources at the end.

## Sources
- [S13] Zheng et al., Judging LLM-as-a-Judge (NeurIPS 2023), https://arxiv.org/html/2306.05685v4
- [S14] AHRQ PSNet, conversation with D. Urbach, https://psnet.ahrq.gov/perspective/conversation-david-urbach-md-msc
- [S15] Wikipedia, First article inspection, https://en.wikipedia.org/wiki/First_article_inspection

