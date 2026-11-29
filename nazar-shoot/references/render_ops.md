# Render shots: planning, low-key light, focus, and running the queue

From a real job: a week of product renders in Blender, with overnight queues, many owner retakes, and the fixes that ended
them. Engines: `engine/rigs.py` (low-key rig as data plus a Blender applier; focus on a point; plane check) and
`../nazar-study/engine/match.py` (measure against the approved reference).

## Plan the shot like a director
- Decide what the shot is about (the number, the cut end, the count, the rest), then pose for it. Real physics: nothing floats, true scale (`../nazar-packaging/engine/render_math.py rest`).
- **Put the hero details in one plane square to the lens.** Focus between them with `rigs.py focus --point ... --check ...`, and check the zone. At macro distances depth of field is a few millimetres: 85 mm at f/16 and 0.2 m holds about 3 mm. A detail 40 mm off the focal plane dissolves and reads as "missing", not "soft". Re-pose before stopping down further, because diffraction softens everything past about f/22.
- Focus on a world point (`FOCUSPT x,y,z` → its distance along the view axis), never a guessed focus distance.
- White packs need about 1 stop more exposure than black ones in the same rig. Set exposure per SKU tone, not per scene.

## The low-key "chic" look is a number
- The owner's favourite reference measured mean luminance ~24/255 with ~72% of pixels below 30/255. Port the reference's rig rather than inventing one: `rigs.lowkey(subject, albedo, strip=...)` gives a small warm key raking low-left, a cool rim, and a top soft, foot fill and optional strip that are **light-linked to the hero only**. The floor and pack stay near-black.
- Scale fill with albedo. White paper needs about 1/4 of the fill dark leaf needs; `lowkey()` does this.
- Check before every final with `match.py lowkey ours.png ref.png`. A grey floor usually means an unlinked fill or a pack-edge light spilling, not the floor material.

## Material still life (instead of compositing onto a plate)
Products composited onto AI plates read as "pasted above the plate" even with a shadow, tone match and light wrap. When that happens, render the product on a real texture floor in ONE render:
- an image-textured floor plane, with no shadow catcher;
- one low raking key with falloff;
- world ambient sampled from the plate at about 0.15 (higher and dark packs go grey).

This is route C in `gemini_routes.md`.

## Preview → QA → OK → final
- Low-res previews of ALL shots first (about 0.3 resolution, 48 samples). Then an independent reviewer at 100% crops, then the owner's OK, then one final queue. Full-res retakes one at a time cost hours per shot and cause most of the frustration.
- Before showing, brief the harsh reviewer with the fixed constraints and the real references. Filter its list against them: keep what the references support, drop what contradicts them (for example, an invented protruding detail), and say which and why. If the reviewer hits a rate limit, say so and do a self-check; never claim QA passed.
- Verify a reviewer's claim (for example, "text is upside down") with a targeted test render before changing anything.
- Batch every change into one render pass, then show it. Don't show half-fixed previews.

## Running the queue
- One Blender job at a time, in ONE detached queue script (`nohup bash queue.sh &`). Never two queues or agents rendering at once: swap fills the system disk and renders die at the end with "Error writing tile".
- Pre-flight the disk before an overnight run: `df -h` on the system disk and `sysctl vm.swapusage`. Point `TMPDIR` and the outputs at a roomy volume.
- The queue logs `done <name>` and checks that the output file exists after each shot. Background listeners die with the session, so the queue must log for itself.
- Never edit a scene script while a queue is using it. Blender reads it at each shot start, so a half-edited file wrecks the rest of the night. Copy it, or wait.
- Keep each shot's approved env line in the queue script as the single source. Retakes run the same script with a shot filter, never retyped flags.
- Give every job a unique scratch name. Nothing is copied to a final folder without a full-size look first: a stale, colliding name once shipped a bad render.
- Before a long job, say how long it will take (measured time per shot × count) and where each output lands.
- No short-interval crons or sleep-polling. The harness reports when a background job ends. When the owner asks "is a cron set?", answer plainly what is and isn't scheduled, delete each cron when its job ends, and kill leftover shells.
