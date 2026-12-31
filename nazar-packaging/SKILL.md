---
name: nazar-packaging
description: Nazar Studio's packaging kit. Use for product packaging, labels, pouches, cartons, bottles, tins, gift boxes, range and SKU systems, shelf strategy, structural choices, mandatory panels, and print production (colour management, CMYK and Pantone, substrates, finishes, preflight, proofing, press checks). For structure, dielines and MVP drafts on the dieline, pair it with nazar-dieline.
---

# Kaif packaging

Read `../nazar-core/SKILL.md` first. Structure, dielines and drafting art onto the dieline live in `../nazar-dieline/` (this kit decides what the pack says and how it looks; that kit decides its shape and where everything sits). Packaging is the brand in the customer's hand: it has to win at shelf distance in 2 seconds, then reward up close. Production is half the job. A beautiful pack that prints muddy, or a barcode that won't scan, is a failed job.

## Rules
1. **Shelf first, then hand.** Design for findability (it's found when sought) and visibility (it catches the eye) among real competitors, then for the detail up close [SRC].
2. **A brand block plus variant clarity.** A consistent brand block across the range, and one variant cue that never breaks it.
3. **The product is the hero.** Windows, real colour, real form. Graphics serve the product, not the other way round. No generated product shots or "lifestyle" renders: real photography or honest illustration (`../nazar-core/references/ai_tells.md` §4). A generated scene around the real product is possible only where the project allows it (`../nazar-core/SKILL.md` rule 6).
4. **Front of pack: less.** Brand → product name → variant → one key benefit. Everything else goes on the back or side.
5. **Keep known assets on a refresh.** Don't throw away what shoppers recognise (Tropicana's 2009 redesign was reportedly reversed after a sales drop) [SRC].
6. **The printer and converter are the final authority.** Get their spec before final artwork.
7. **Legal text comes from the client.** Never invent claims, certifications or nutrition data.
8. **No AI renders, no fake photography.** Concepts are flat dielines and spec sheets; realistic visuals use licensed mockups or real prototype photos. Unless the project allows that purpose (`../nazar-core/SKILL.md` rule 6).

## Workflow
| Phase | Do | Output |
|---|---|---|
| 1 | Intake (`references/intake.md`) | `SPEC.md` |
| 2 | Shelf research: store visits or photos, the competitor shelf, category codes (`references/shelf.md`) | `research/pack/` |
| 3 | Range architecture and the information hierarchy (`references/system.md`) | architecture sheet |
| 4 | Concepts: 3 routes drafted on a real dieline with the `nazar-dieline` engine (art mode), shown flat, folded and in a shelf line-up (core `ideation.md`) | route boards |
| 5 | Structure and substrate choice with the converter (`references/structure.md`, `../nazar-dieline/`) | structure spec |
| 6 | Artwork: front, back, sides, mandatory panels (`references/system.md` §4). Hand-drawn art and lettering: draw, then trace with `../nazar-core/engine/trace.py` (`../nazar-logo/references/trace.md`), multi-tone with `--levels` | artwork files |
| 7 | Production: colour, finishes, preflight, proofs (`references/production.md`) | print-ready PDFs |
| 8 | Prototype and test: a physical mock-up, the shelf test, a scan test (`references/qa.md`) | test notes |
| 9 | Press check, handover, the range template for future SKUs | `assets/packaging/` |

## Files
- `references/intake.md`: questions in 3 rounds
- `references/shelf.md`: shelf research, category codes, findability vs visibility
- `references/system.md`: range architecture, front-of-pack hierarchy, variant systems, back of pack and mandatory panels
- `references/views.md`: every-side view sheets per structure (doypack, pillow, side gusset, box pouch); `engine/views.py`
- `references/render_3d.md`: 3D pack renders in Blender that read as real board, not plastic (pipeline, materials, lens, board-realism checklist, light).
- `references/back_panels.md`: compact back for narrow pillow bags (grid, type floor, photo bite)
- `references/structure.md`: formats, substrates, sustainability, structural ideas
- `references/press_files.md`: one master, two branches (press PDF + mockups), press PDF structure, bleed/scale rules, colour spec, version freeze
- `references/render_blender.md`: what came after render_3d.md: surface grain, the product inside the pack (masks, cut ends, textures), pose, script hygiene, re-render scope, colour match
- `engine/render_math.py`: `rest` (one object resting across another: tilt solved so they touch, tip check) and `rerender` (which shots see a changed face). `--selftest`
- `engine/blender/surftex.py` (real surface texture into chosen materials) and `engine/blender/helpers.py` (object-space end mask, masked region tweaks, link asserts, debug dump, face re-marking): run inside Blender
- `engine/press_pdf.py`: layered SVG masters -> concept press PDFs (composite, plates, technical layers, trim/bleed boxes) + COLOUR_SPEC.md + press_readiness.md. `python engine/press_pdf.py --in "<glob>" --out <dir> --prefix BRAND`. Worked example: `examples/bagh_mango_pouch-art.svg`, a real client master (BAGH, used with the owner's rights), 6 pages, no fixes.
- `references/production.md`: colour management, CMYK and Pantone, finishes, dielines, preflight, proofing, press check
- `references/qa.md`: packaging QA and tests

## Blender
Modelling, materials, light, camera and render craft for any Blender work: `../nazar-blender/SKILL.md`.
