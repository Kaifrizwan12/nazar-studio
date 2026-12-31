# Chapter 23 (animation half): keys, curves, drivers, rigs of motion
Blender 4.5 LTS. Frames, blur, aliasing, loops, output: see speed_film/chapter_23_film.md (not repeated). Rigs: ch. 24. Sims: ch. 25.

## 1. What for, when not
Camera moves, turntables, assembly and opening films, mechanisms. One still: pose it, no keys.

## 2. How it works
Keys store values; F-curves interpolate [S16a]. Data lives in an Action; since 4.4 an Action has slots and each animated thing uses one slot [S16a]. Drivers compute a value from other values. Constraints override transforms. Shape keys add weighted vertex offsets [S18a]. NLA stacks whole actions as strips [S16a].

## 3. Steps
1. Decide fps, length, holds. 2. Put each moving group under one empty at its real pivot. 3. Block with few keys. 4. Set handles. 5. Followers by drivers. 6. Check peak speed (M19) and every state, not only the first. 7. Playblast, then test frames.

Script (not run; API https://docs.blender.org/api/4.5/bpy.types.Keyframe.html): minimum-jerk move as one key per frame, so no handle guesswork.
```python
import bpy
def move(ob, path, i, a, b, f0, f1):
    for f in range(f0, f1 + 1):
        u = (f - f0) / (f1 - f0)
        s = u*u*u * (10 - 15*u + 6*u*u)          # [S30a]
        v = list(getattr(ob, path)); v[i] = a + (b - a) * s
        setattr(ob, path, v); ob.keyframe_insert(path, index=i, frame=f)
```

## 4. Settings
| Setting | Value | Why | Stops |
|---|---|---|---|
| Handle type | Auto Clamped | no overshoot past keys [S16a] | plain Automatic when overshoot is wanted |
| Handle smoothing | None or Continuous Acceleration | the second is smoother but one edit changes a long stretch [S16a] | |
| Interpolation | Linear for steady spin; eased for start-stop | [S16a, S42a] | Constant only for blocking |
| Ease length | about a quarter to a third of the move [unsourced] | | hunch H1 |
| Driver inputs | driver variables, not `bpy.data` paths in the expression | dependencies are tracked [S16a] | simple expressions for farms [S42a] |
| Constraint parent | Child Of + Set Inverse, key Influence | hand a part from one mover to another [S19a] | |

## 5. Which tool
| Need | Tool |
|---|---|
| Camera that keeps looking at the product | Damped Track to an empty (shortest swing) [S19a]; animate the empty for reframing |
| Part follows a surface | Shrinkwrap constraint [S19a] |
| Exact ratios, gears, linked opening | driver from one master value [S42a] |
| Vertex shape change (squeeze, press, fill) | shape keys; mesh topology must be final, no vertex can be added inside one key [S18a] |
| Swinging part | rotation at pivot, never a shape key (M14) |
| Reusing a move on several products | Actions, NLA strips [S16a] |
| Checking a path | motion paths (red past, green future) [S16a] |
| Edit points of a film | timeline markers; camera can be bound to a marker [unsourced] |

Turntable: rotate the product or an empty holding camera and lights? Rotating the product makes reflections travel over it; rotating the camera rig keeps reflections fixed on the product [unsourced, physics of mirrors; test by eye].

Assembly film: end state is the truth. Key the assembled pose on the last frame first, move parts out along their real fitting axis, stagger, hold at both ends. Three product examples: furniture (panels along dowel axes), bottle (cap rotates and lifts by thread pitch: a driver, z = turns x pitch), phone (layers along the normal).

## Editors (manual sections)
| Editor | Use it to | Note |
|---|---|---|
| Timeline | play, set range, see cache | 5.0 shows cache in Dope Sheet too [S26a] |
| Dope Sheet | retime many keys at once; change interpolation | 5.1 colours interpolation lines [S26a] |
| Graph Editor | shape eases, handles, F-curve modifiers (Cycles, Noise) | judge speed by slope |
| Drivers Editor | inspect variables and expression [S16a] | |
| NLA | stack or reuse actions; top track wins [S16a] | tweak mode to edit a strip |
| Motion Paths | update after key edits; selected bones or objects [S16a] | |

A film is done when: every state checked, first and last frames held, no part passes through another (test with a BVH overlap per frame [unsourced]), and the file opens with drivers working.

## 6. Lessons
| Wrong | Evidence | Fix |
|---|---|---|
| Mechanism animated and judged in one state | our project log: the second operating state was never simulated | list states, animate each, check clearances in all |
| One local fix broke another clearance | our project log, 12 Dec | solve coupled limits together |

## 7. Faults
| See | Cause | Fix |
|---|---|---|
| Value swings past its end pose | unclamped Automatic handles | Auto Clamped [S16a] |
| Spin pulses once per turn | Bezier ease on every key | Linear [S42a] |
| Script fails on `action.fcurves` in 5.x | removed with slotted actions | channelbags [S42a] |
| Driver lags or stale | direct data path in expression | variables [S16a] |
| Child jumps on constraint | no Set Inverse [S19a] | press it with other constraints off |

## 8. Versions, engines
5.0: shape key UI and Make Basis, bone visibility moved to pose bones (breaks scripts), Geometry Attribute constraint [S26a]. 5.1: action and shape key playback over 2x faster in its tests; Gaussian Smooth F-curve modifier [S26a]. 5.3 (10 Nov 2026): world-space copy/paste, `anim.rotation_mode_convert` [S26a]. Engines: E3 spring, E4 minimum jerk.
Sources at the end.

# Chapter 23 (film half): from motion to finished frames
Blender 4.5 LTS. Timing, easing, rigs: see the animation half; here: what makes a product film render correctly.

## 1. What for, when not
Turntable, mechanism, assembly, loop. Stills with moving parts: just pose. Long real-time previews: EEVEE (ch. 20).

## 2. How it works
Keys or drivers set values per frame; motion blur samples the time the shutter is open; each frame is its own noisy render and its own denoise, so noise can boil or stick.

## 3. Steps
1. Choose fps and loop length N. 2. Master control (one empty's angle); followers by exact ratios. 3. Keys or drivers; bake if a farm will render it. 4. Blur. 5. Test 10 consecutive frames at final crop for flicker and direction. 6. Render an image sequence; then encode.

By script (run in 4.5.10; FModifierCycles https://docs.blender.org/api/4.5/bpy.types.FModifierCycles.html, Keyframe https://docs.blender.org/api/4.5/bpy.types.Keyframe.html):
```python
import bpy, math
sc = bpy.context.scene; N = 96
sc.render.fps = 24; sc.frame_start, sc.frame_end = 1, N
ob = bpy.data.objects['Master']
for f, a in ((1, 0.0), (N + 1, 2 * math.pi)):
    ob.rotation_euler.z = a; ob.keyframe_insert('rotation_euler', index=2, frame=f)
ad = ob.animation_data
# 4.4+ actions have slots; 5.0 removed action.fcurves
from bpy_extras import anim_utils
bag = anim_utils.action_get_channelbag_for_slot(ad.action, ad.action_slot)
for k in bag.fcurves.find('rotation_euler', index=2).keyframe_points: k.interpolation = 'LINEAR'
```
Follower with exact gear ratio (simple expression, runs without auto-run [S33b]):
```python
d = follower.driver_add('rotation_euler', 2).driver
v = d.variables.new(); v.name = 'a'; v.targets[0].id = ob; v.targets[0].data_path = 'rotation_euler.z'
d.expression = '-a * 30 / 12'      # tooth counts, not 2.5 typed by hand
```
For a loop every follower must also end on a whole number of its repeats: master turns x ratio x repeats = integer.

## 4. Settings
| Setting | Value | Why | Stops |
|---|---|---|---|
| fps | 24 or 25; 30 for social [unsourced] | platform | R09 limit scales with it |
| Shutter | 0.5 frame (180 degrees), convention [S34b,S37b] | natural blur | fast parts need more or less; lights are not blurred [S34b] |
| Shutter position | centre default | [S34b] | contact frames: start/end |
| Camera blur | perspective only | orthographic gets none [S34b] | |
| Interpolation | Linear for constant spin | Bezier eases every key [S35b] | |
| Seed | animated (manual advice) | noise reads as grain [S7b] | denoised low samples may boil (H03) |
| Denoise | per frame OIDN; raise samples if it boils | not temporal on CPU (R17) | |
| Output | image sequence, then video | resume, repair one frame [S54b] | |

## 5. Rules
**Tested in Blender 4.5.10:** R08, R09, R17, R18. Nothing left untested.

R08 background drivers. R09 aliasing: turns/s x repeats < fps/2. R17 no temporal denoise on CPU. R18 loop: key N+1 = key 1 pose, render 1..N, linear (tested: every step equal, also over the join; manual: range "should include the duplicated initial key" but render excludes it) [S35b].
R09 worked: 24 fps, gear with 20 teeth: under 0.6 turns/s. A knurled cap with 90 ribs: under 0.13 turns/s, or it shimmers. A wheel of 24 spokes at 1 turn/s stands still [S37b].
Loop checks (numpy, after render): (a) render frame N+1 once: difference to frame 1 at noise level; (b) mean absolute step N->1 within the range of all other steps; (c) watch it three times round.
Flicker check: static camera: mask pixels that should not move, take per-pixel std over 10 frames; compare fixed and animated seed. Formula of the warping error [S51b] not read in full.

Examples: (watch-like mechanism) seconds wheel master, train by tooth counts; (bottle) 8 s turntable 192 frames at 24 fps, label text readable because 45 degrees/s; (packaging) lid opening assembly: eased keys, not a loop, holds at both ends.

## 6. Lessons
| Wrong | Evidence | Fix |
|---|---|---|
| Mechanism judged in one state only | project log, winding/setting states | animate and check every state (ch. 9) |
No film was finished in this project: film rules rest on sources and pending tests only.

## 7. Faults
| See | Cause | Fix |
|---|---|---|
| Parts frozen in farm render | Python drivers blocked (those with `bpy` or a method; built-in functions work) | simple expressions or bake; grep "restricted access" (tested) |
| Gear runs backwards | aliasing | R09: slow it, fewer repeats, higher fps; blur only softens it, the wrong direction stays (tested) |
| Hitch once per loop | first pose rendered twice | R18 |
| Boiling shadows | denoising noisy frames | more samples, lower threshold, fixed seed trial |
| Stuck grain on moving object | fixed seed | animated seed |
| No blur on a fast part | blur off, ortho camera, or light motion | [S34b] |

## 8. Engines, sources
E4 hash per frame range, E9 anim_utils. 5.0: action.fcurves gone, use channelbags [S11b]; EEVEE id renamed [S13b]; VSE properties renamed 5.1 [S20b]. 5.3: new animation tools; rotation-mode conversion in Python [S23b].

## Sources
- [S16a] Manual 4.5: keyframes, F-curve properties, actions, drivers panel, motion paths, NLA, https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/animation/index.rst , https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/editors/index.rst
- [S18a] Manual 4.5: lattice, shape keys, https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/animation/lattice.rst , https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/animation/shape_keys/introduction.rst
- [S19a] Manual 4.5: child of, shrinkwrap, damped track constraints; surface deform, curve modifiers, https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/animation/constraints/index.rst , https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/modeling/modifiers/deform/index.rst
- [S26a] 5.0, 5.1, 5.3 animation notes; 5.3 index (10 Nov 2026), https://projects.blender.org/blender/blender-developer-docs/raw/branch/main/docs/release_notes/5.0/animation_rigging.md , https://projects.blender.org/blender/blender-developer-docs/raw/branch/main/docs/release_notes/5.1/animation_rigging.md , https://projects.blender.org/blender/blender-developer-docs/raw/branch/main/docs/release_notes/5.3/animation_rigging.md , https://projects.blender.org/blender/blender-developer-docs/raw/branch/main/docs/release_notes/5.3/index.md
- [S30a] Movellan, Minimum Jerk Trajectories, 2011 (after Flash and Hogan 1985), https://mplab.ucsd.edu/75/media/minimumJerk.pdf
- [S42a] chapters 19 and 22 of this skill: drivers, loops, aliasing, blur
- [S7b] Manual 4.5, Cycles sampling, https://docs.blender.org/manual/en/4.5/render/cycles/render_settings/sampling.html
- [S11b] 5.0 Python API notes, https://developer.blender.org/docs/release_notes/5.0/python_api/
- [S13b] 5.0 EEVEE notes, https://developer.blender.org/docs/release_notes/5.0/eevee/
- [S20b] 5.1 notes, https://developer.blender.org/docs/release_notes/5.1/cycles/ , https://developer.blender.org/docs/release_notes/5.1/python_api/
- [S23b] 5.3 notes (current stable, 10 Nov 2026) and release index, https://developer.blender.org/docs/release_notes/5.3/cycles/ , https://developer.blender.org/docs/release_notes/5.3/python_api/ , N/
- [S33b] Manual 4.5 drivers panel; fcurve_driver.cc v4.5.0 (GPL-2+, read only), https://docs.blender.org/manual/en/4.5/animation/drivers/drivers_panel.html
- [S34b] Manual 4.5 motion blur, https://docs.blender.org/manual/en/4.5/render/cycles/render_settings/motion_blur.html
- [S35b] Manual 4.5 F-curve modifiers, active keyframe, actions, https://docs.blender.org/manual/en/4.5/editors/graph_editor/fcurves/modifiers.html , https://docs.blender.org/manual/en/4.5/editors/graph_editor/fcurves/properties.html , https://docs.blender.org/manual/en/4.5/animation/actions.html
- [S37b] TV Technology, The Artifacts of Motion, https://www.tvtechnology.com/opinions/the-artifacts-of-motion
- [S51b] Lai et al., Learning Blind Video Temporal Consistency (abstract page only), https://arxiv.org/abs/1808.00449
- [S54b] Manual 4.5, output properties and rendering animations, https://docs.blender.org/manual/en/4.5/render/output/properties/output.html , https://docs.blender.org/manual/en/4.5/render/output/animation.html

