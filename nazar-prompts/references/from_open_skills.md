# Prompting: craft from outside the kit
Read 31 Dec 2026. Only what SKILL.md and models.md do not say. Model behaviour changes fast: test on the model in use. Own words.

| Source | Who | Licence: what was taken |
|---|---|---|
| [BFL, prompt doctor](https://github.com/black-forest-labs/skills/blob/8907d515b0ac/skills/flux-3-prompt-doctor/SKILL.md), [keyframes](https://github.com/black-forest-labs/skills/blob/8907d515b0ac/skills/flux-3-keyframes-continuation/SKILL.md), [scorecard](https://github.com/black-forest-labs/skills/blob/8907d515b0ac/skills/flux-3-cinematic-inserts/references/review-scorecard.md) | Black Forest Labs, maker of FLUX | MIT |
| [OpenAI imagegen prompting](https://github.com/openai/skills/blob/49f948faa925/skills/.system/imagegen/references/prompting.md) | OpenAI's own skill | Apache-2.0 (skill folder licence) |
| [visual-skills, de-slop](https://github.com/smixs/visual-skills/blob/df65a20f68f4/image/references/de-slop.md) | Open film and image skill | CC-BY-4.0, credit smixs/visual-skills; ideas only |

Short names: PD, KF, SC, OA, VS (links above).

## Writing a still prompt
- [ ] When the user's prompt is already detailed, only tidy its structure. Add no props, people, brands or palette they did not imply. [OA](https://github.com/openai/skills/blob/49f948faa925/skills/.system/imagegen/references/prompting.md) [one source, not tested]
- [ ] Where the subject differs from the model's ideal (narrow eyes, plain build, worn or creased things, dull background), state it as something measurable in the description and again as one "keep" line. [VS](https://github.com/smixs/visual-skills/blob/df65a20f68f4/image/references/de-slop.md) [one source, not tested]
- [ ] For a real-photo look, name the capture as a fact (phone photo, 35 mm scan) and the traces it leaves (grain, soft blacks, shadow noise). [VS](https://github.com/smixs/visual-skills/blob/df65a20f68f4/image/references/de-slop.md) [one source, not tested]

## Before a video brief becomes a prompt
- [ ] One subject action and one camera move per short clip. [PD](https://github.com/black-forest-labs/skills/blob/8907d515b0ac/skills/flux-3-prompt-doctor/SKILL.md) [one source, not tested]
- [ ] Remove clashes: locked camera with tracking; extreme close-up with establishing view; keep a frame exact while changing its geometry; one continuous take with hard cuts. [PD](https://github.com/black-forest-labs/skills/blob/8907d515b0ac/skills/flux-3-prompt-doctor/SKILL.md) [one source, not tested]
- [ ] With a start frame, write what moves; describing what the frame already shows invites the model to redraw it. [KF](https://github.com/black-forest-labs/skills/blob/8907d515b0ac/skills/flux-3-keyframes-continuation/SKILL.md), and Runway's rule in models.md [backed]
- [ ] With start and end frames, keep them close, hold the camera still and give the stages of change in order. [KF](https://github.com/black-forest-labs/skills/blob/8907d515b0ac/skills/flux-3-keyframes-continuation/SKILL.md) [one source, not tested]
- [ ] When continuing a clip, start from its real last frames, say what happens next and what carries over (speed, direction, framing, sound), and change one thing at a time to fix drift. [KF](https://github.com/black-forest-labs/skills/blob/8907d515b0ac/skills/flux-3-keyframes-continuation/SKILL.md) [one source, not tested]

## Reviewing video output
- [ ] On a low-quality draft judge only use in the edit, physics, framing and continuity. Judge material, light and sound on the full render. [SC](https://github.com/black-forest-labs/skills/blob/8907d515b0ac/skills/flux-3-cinematic-inserts/references/review-scorecard.md) [one source, not tested]
- [ ] Play at speed, then step frame by frame at the event: is the cause visible, is contact in the right place, do liquids, reflections and gravity behave, did geometry hold? One broken beat rejects the clip. [SC](https://github.com/black-forest-labs/skills/blob/8907d515b0ac/skills/flux-3-cinematic-inserts/references/review-scorecard.md) [one source, not tested]
