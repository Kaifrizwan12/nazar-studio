---
name: nazar-blender
description: Nazar Studio's Blender kit. Use for any work in Blender (bpy scripts, modelling for close-ups, text and logos in 3D, geometry nodes, UVs and materials, metal, glass, gems, leather, paper, light, camera, matching a photo, Cycles noise and speed, compositing and light layers, final render queues, animation, versions) for any product. Carries measured rules with their proof, small engines that check a picture or a mesh before a person has to, and one chapter per topic that loads only when needed. Use it before writing Blender code or judging a render. Pair with nazar-shoot (plan the shot), nazar-packaging (packs) and nazar-study (the target look).
---

# Nazar Blender: a render that holds up at 100 %

Read `../nazar-core/SKILL.md` first. This page routes; **open one chapter, not all of them.** Tested on Blender 4.5 LTS, Cycles on a processor; each chapter says what changes in 5.x.

## Order of work
1. **Numbers first:** true sizes, the camera and lens, the picture's final size in pixels (`engine/render_numbers.py`).
2. **Shape, proven before light:** closed where it must be, no two faces on one plane, nothing inside something else (`engine/mesh_check.py`).
3. **Materials**, then **light** per picture, then **camera**.
4. **Small test**, look at it beside the reference at 100 %, then the full size.
5. **Check before showing** (`engine/picture_check.py`), finals through one queue (`engine/render_queue.py`).

Never skip ahead: a light fix on a wrong shape is wasted.

## Always
| Rule | Why |
|---|---|
| Run background jobs with `--python-exit-code 1` before `-P`, and count only files this run wrote | a script error can exit 0; yesterday's picture passes every check |
| One Blender job at a time | memory, and a half-written file read as done |
| In a millimetre scene the f-stop is `f x 0.001`; for close-ups use `render_numbers.py macro` | Cycles ignores Unit Scale, and Blender blurs about a quarter less than a real lens up close |
| No two parts end on the same plane: step them by 1/100,000 of the size or more | it speckles |
| A lamp linked to an empty collection lights **everything** | the empty link does not mean nothing |
| A part under a clear cover is lit only by lamps that also list the cover | otherwise it goes black |
| Put every lamp, glowing part and the world into a light group | only then do the groups add up to the picture |
| Noise or real detail? Render two seeds and compare | two sample counts do not tell |
| Change one thing, render, compare | two changes prove nothing |

## Find the chapter
| The job | Chapter in `references/` | Engine |
|---|---|---|
| Files, naming, order | `01-…` · scripts `02-…` · versions `30-…` | `render_queue.py` |
| Sizes, precision | `03-…` | `render_numbers.py` |
| Modelling, modifiers · mechanisms, cut views | `04-…` · `09-…` | `mesh_check.py` |
| Text, logos, curves · geometry nodes | `05-…` · `06-…` | |
| Sculpting · CAD, scans, export | `07-…` · `08-…` | `mesh_check.py` |
| UVs, baking · shaders | `10-…` · `11-…` | |
| Metal · glass, stones, liquid · leather, paper, wood | `12-…` · `13-…` · `14-…` | `mirror_card.py` (metal) |
| Light | `16-light.md` | `mirror_card.py`, `light_layers.py` |
| Camera · matching a photo | `17-…` · `18-…` | `render_numbers.py` |
| Does it fit the picture · does anything float | `17-…` · `27-…` | `blender/camera_fit.py`, `blender/grounding.py` |
| Noise, speed, memory | `19-cycles-in-full.md` | `render_numbers.py time` |
| Colour, passes, repair | `21-…` | `light_layers.py`, `picture_check.py` |
| Finals, queues, farms | `22-…` | `render_queue.py` |
| Animation, product film | `23-…` | |
| Soft and living things: food, skin, hair, plants | `15-…` | |
| EEVEE, line and drawing styles · video and delivery | `20-…` · `26-…` | |
| Rigging · physics | `24-…` · `25-…` | |
| What to do in what order · a recipe for this product | `27-…` · `28-…` | |
| Something looks wrong or crashed | `29-…` | `picture_check.py`, `mesh_check.py` |

## Engines
| File | Does | Cannot |
|---|---|---|
| `engine/render_numbers.py` | circle segments, sharp zone, close-up lens, shift under a clear cover, edge radius, render time from two tests | diffraction, domes |
| `engine/picture_check.py` | exposure, local faults a mean hides, noise or detail, bright-to-dark run in metal | taste |
| `engine/mesh_check.py` | open edges, inside-out, folds, shared planes, crossing outlines, cuts | |
| `engine/mirror_card.py` | where a card must stand so polished metal shows it | curved faces beyond the normal you give |
| `engine/light_layers.py` | rebalance lamps after the render | change shadows' shape |
| `engine/render_queue.py` | one job at a time, fresh outputs only, old ones kept | judge the picture |
| `engine/blender/scene_kit.py` | scene helper for scripts and tests | |
| `engine/blender/camera_fit.py` | places the camera so the subject fills a safe box, no trial renders; says which side any camera breaks, per frame | choose the angle or lens, see what stands in front, orthographic cameras |
| `engine/blender/grounding.py` | loose parts that touch nothing held, with the gap in mm; the whole thing above or below the ground | tipping, parts run through each other, contact shadows |
| `engine/blender/proofs.py` | the measured tests behind these rules; rerun them on a new Blender version | |
| `engine/blender/proofs_*.py` | the same, one file per topic (mesh, curves, metal, glass, light, camera and more) | |

Each engine has `--selftest` and says what it cannot do in its header.

## Honest limits
A chapter rule carries its proof; `(not tested)` means it is a lead, not a rule. Code samples marked "not run" were not run. Nothing here judges whether a picture is beautiful: that is `nazar-study` and the person.
