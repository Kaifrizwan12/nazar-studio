---
name: nazar-ooh
description: Nazar Studio's out-of-home kit. Use for billboards, hoardings, transit and vehicle wraps, rickshaw or taxi backs, walls and murals, street posters, shop signage, digital screens (DOOH), in-venue and event branding, guerrilla and stunt ideas, and street-to-screen campaigns that link outdoor media with social.
---

# Kaif OOH

Read `../nazar-core/SKILL.md` first. Outdoor is read in seconds, at a distance, at speed, by people who aren't looking for it. One idea, few words, huge contrast. The best outdoor work also earns a second life on phones (photos, shares, press).

## Rules
1. **One idea per board.** About 6–7 words is the common rule of thumb (not a law): say it in one breath [SRC].
2. **Legibility is physics:** letter height vs viewing distance, contrast, time to read (`references/legibility.md`). The media owner's spec governs.
3. **Context is the medium.** Design for *this* site: the road, speed, angle, light, neighbourhood, time of day. The location can be part of the joke. Street audiences now spot generated posters instantly; run the 30-second test in `../nazar-core/references/ai_tells.md`.
4. **Street to screen.** Every outdoor idea should have a screen twin (the photo people take, a reel, a geo-targeted ad, a QR worth scanning).
5. **Permits and safety are real.** Guerrilla ideas must be legal, safe and respectful, and the client approves the risk.
6. **The dial-up route:** outdoor loves pop culture, local wit and cinematic scale. Offer one bold route (see core `kaif.md`).

## Workflow
| Phase | Do | Output |
|---|---|---|
| 1 | Intake (`references/intake.md`) | `SPEC.md` |
| 2 | Site and audience research: map the sites, routes, speeds, sightlines (core research path: the place) | `research/ooh/` |
| 3 | Concepts: 3 routes, each with its screen twin (`references/concepts.md`, core `ideation.md`) | concept boards |
| 4 | Format adaptation across the media plan (`references/formats.md`) | layouts per format |
| 5 | Legibility tests at real distance (`references/legibility.md`) | test notes |
| 6 | Production, installation and permits (`references/production.md`) | print-ready files, install spec |
| 7 | QA and the post-campaign record (`references/production.md` §4) | photos, case study |

## Files
- `references/intake.md`: questions
- `references/concepts.md`: what great outdoor does, idea patterns, street-to-screen, guerrilla rules
- `references/formats.md`: formats and how to adapt one idea across them
- `references/legibility.md`: distance, letter height, speed, contrast, testing
- `references/production.md`: files, materials, installation, permits, documentation, QA

## Engine
`python engine/ooh_check.py "COPY" --distance-ft 300 --speed-mph 45 --cap-height-in 14 [--fg #hex --bg #hex]` checks whether copy can be read from the road: letter height (MUTCD 30 ft of distance per inch, or 40 for Clearview; x0.83 / x0.67 for busier layouts), the 20/20 eye-chart floor, contrast, and an estimated read time against the time in view. **The "7 words" rule and "6 seconds" are unsourced industry folklore: the engine says so, and so should you.** Viewing distance and speed are inputs: no authoritative outdoor figure exists. It cannot judge the design.

When sizing type, testing a route or making digital files, open `references/from_open_skills.md`.
