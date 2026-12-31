---
name: nazar-logo
description: Nazar Studio's logo design kit. Use for a new logo, symbol, wordmark, monogram, emblem or bilingual lockup, or a careful refresh of an existing mark. Covers the brief, research, concept generation, sketch rounds, construction and optical correction, stress tests, first-pass trademark checks, presenting routes, lockups and the full export matrix.
---

# Kaif logo

Read `../nazar-core/SKILL.md` first, plus the locked strategy if `nazar-strategy` was run. A Kaif mark is **simple, distinctive, built from meaning, and drawn with obsessive optical care**. It's never decorated to look "designed".

## Rules
1. **Reframe before drawing** (Bob Gill: "the problem is the problem"). Rewrite the brief until it's interesting.
2. **A logo designates; it needn't depict** (Rand). Don't cram the product in.
3. **Distinctive beats different** (Sharp & Romaniuk). It must point to this brand alone, fast. Generators average toward the same marks (gradient orbs, abstract swooshes, neat geometric monograms), so a mark that looks "AI-clean" is a red flag (`../nazar-core/references/ai_tells.md`).
4. **Concepts with method:** at least 3 generators from `../nazar-core/references/ideation.md`. Go wide (50–100 thumbnails), then 3 routes.
5. **Construct, then correct by eye.** Grids for logic, optics for truth.
6. **Test like it's already in the world:** blur, 16 px, one colour, reversed, embroidered, stamped, at 20 m.
7. **Check before falling in love:** a first-pass trademark search on the finalists, and a lawyer before launch.
8. **Present 2–3 routes,** each with its one-sentence story, shown in use, with a recommendation.
9. **Refresh ≠ redesign.** Keep the recognised equities unless evidence says otherwise.
10. **No AI image generation for marks.** Vector, hand-built, owned.

**Route sheets come after research and study, as real objects in use.** Learned when a whole round was rejected as symmetric template slop: variants in an even row, the same skeleton on every route, the mark floating on a same-colour ground.
- No route sheet until the research summary and a nazar-study target exist.
- Show each route as the real object in use, at true scale (a band on the product, a stamp on the pack), composed for itself.
- The in-use view goes through nazar-shoot (plate or proxy plus a composite of the flat art, or a 3D render). Never draw it as a vector "scene" in code: code draws only the flat artwork and spec strips.
- A variant row is a spec strip, never the hero.
- QA blocks a figure whose contrast to its ground is under 1.5:1.

## Workflow
| Phase | Do | Output |
|---|---|---|
| 1 | Intake (`references/intake.md`) | `SPEC.md` |
| 2 | Research: competitor marks wall, category archive, the name, place (`references/process.md` §2) | `research/logo/` |
| 3 | Concept session: reframe, generators, territories (`references/process.md` §3, core `ideation.md`) | idea sheets |
| 4 | Sketching by hand → 6–9 candidates → 3 routes (`references/process.md` §4–5); trace the chosen sketches into vectors (`references/trace.md`) | route sheets + traced SVGs |
| 5 | Construction and optical refinement (`references/craft.md`) | construction drawings |
| 6 | Stress tests (`references/testing.md`) | test sheets |
| 7 | First-pass trademark check (`references/testing.md` §5) | `research/logo/clearance.md` |
| 8 | Present (`references/presenting.md`), choose, refine | the chosen mark |
| 9 | Lockups and the export matrix (`references/files.md`), QA (`references/qa.md`), handover | `assets/logo/` |

## Files
- `references/intake.md`: questions in 2 rounds
- `references/process.md`: brief, research, concept session, sketching, development
- `references/types.md`: kinds of marks and when each fits
- `references/craft.md`: construction, optical corrections, wordmark craft, bilingual lockups
- `references/trace.md`: sketch → vector with `../nazar-core/engine/trace.py` (draw, capture, trace, refine)
- `references/testing.md`: stress tests, small sizes, motion and material tests, trademark first pass
- `references/presenting.md`: showing routes, rationale, feedback
- `references/files.md`: lockups, clear space, colour versions, the export matrix, naming
- `references/qa.md`: logo QA
- `engine/svg_audit.py`: file check for handover SVGs (live text, raster, filters, viewBox, one-colour files, strokes, painted knockouts); `--selftest`
