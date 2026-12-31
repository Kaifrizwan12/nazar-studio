---
name: nazar-motion
description: Nazar Studio's motion kit. Use for logo animation, motion identity systems (easing, durations, transitions, choreography), idents, title sequences, social video templates, UI and web motion specs, sonic cues, storyboards and export specs (MP4, GIF, Lottie, CSS tokens).
---

# Kaif motion

Read `../nazar-core/SKILL.md` first. Motion is how the brand behaves. It should feel like the brand's idea in action: the mark builds the way the idea works. Kaif loves cinematic nuance (title cards, credits, grain, the light of a scene), so offer it where the brand fits.

## Rules
1. **The behaviour comes from the idea.** Ask what the brand *does* (opens, syncs, grows, travels, stamps) and animate that. Not random spins and bounces, and not the AI-video look (glowing particles, light sweeps, floaty camera drift with no reason) (`../nazar-core/references/ai_tells.md`).
2. **Three constants:** one signature easing, a small duration palette, one entrance pattern [SRC].
3. **Real physics, branded:** ease in and out (nothing moves linearly in life); overshoot and squash only if the personality allows it [SRC].
4. **Short:** logo animations of about 1–2 s for most uses, longer only for film idents [SRC, a rule of thumb].
5. **Works muted, works small, works looped.**
6. **Accessible:** respect reduced-motion settings, avoid flashing, and never hide meaning in motion alone.
7. **Storyboard before animating.** Frames are approved first.

## Workflow
| Phase | Do | Output |
|---|---|---|
| 1 | Intake (`references/intake.md`) | `SPEC.md` |
| 2 | Behaviour concepts: 3 ways the brand could move, from the idea (core `ideation.md` K: behaviour first) | behaviour sheet |
| 3 | Storyboards: logo animation and one application per concept (`references/craft.md` §3) | storyboards (stills from the engine) |
| 4 | The motion system: easing, durations, transitions, choreography (`references/system.md`) | motion spec |
| 5 | Production: animate, sound, export (`references/craft.md`, `references/delivery.md`) | files |
| 6 | QA (`references/delivery.md` §3), handover | `assets/motion/` |

## Files
- `references/intake.md`: questions
- `references/system.md`: easing, durations, transitions, choreography, typography in motion, tokens
- `references/craft.md`: animation principles, logo animation patterns, storyboards, sound, cinematic devices
- `references/delivery.md`: export matrix, developer handoff, QA

## Engine
`python engine/motion_check.py clip.mp4` measures how a clip actually moves (needs `pip install imageio-ffmpeg`): peak speed against end speed (slow in and slow out, Thomas & Johnston 1981), the length of the move, and the holds before and after. Linear reads about 1x; eased reads well above. It measures, it doesn't prescribe durations: no authoritative duration norms were verified, so judge those against the brief.

## Blender
Modelling, materials, light, camera and render craft for any Blender work: `../nazar-blender/SKILL.md`.

Open `references/from_open_skills.md` when setting UI timing, choreographing, cutting a film, exporting or running motion QA.
