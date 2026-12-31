# 18 A render in a photo, tracking and masks
[S#] = the list at the end. P-date = studio project log. Scripts: run in 4.5.10. Examples: a bottle on a kitchen table, a shoe on pavement, a ring on a hand, a chair in a room, a phone held up.

## 1 What for, and when not
Put a CG product into a real picture or clip. Do not use it when the picture needs heavy contact with soft things you cannot model (hair, deep fabric folds): re-shoot or build the whole scene [unsourced]. Never paint shadow and contact onto a product rendered in empty space (P-12-24).

## 2 How it works
Three matches, in this order: **camera** (geometry), **light** (direction, size, surroundings), **finish** (tone, colour, edge, grain). Then join with differential rendering: the render of the local scene with and without the product gives the change the product makes, which is added to the plate: final = plate + (with - without) [S18][S19]. On matt ground multiply instead: plate x with / without. Tested on a ball beside a red wall: both 0.3 levels off when the ground model is exact; with the ground modelled half as bright the ratio is 0.7 off, the difference 5.3.

## 3 Steps
1. **Read the plate:** pixel size and aspect (keep both), EXIF focal length and sensor if present [S43], which surfaces the product touches.
2. **Camera**, pick by what is visible:
| Visible | Method |
|---|---|
| Two sets of parallel edges at right angles (table, shelf, room) | vanishing points, E6 [S13] |
| Points of known size on the object or a stand-in (4+ flat, 6+ spatial) | PnP: IPPE for flat; see all solutions [S15] |
| A circle (rim, lid, coaster) | ellipse; two answers, needs a second cue [S17] |
| Video with parallax | Blender motion solve [S43] |
Check: draw the model's own outline over the plate and look before any light work (P-12-23).
3. **Local scene:** simple geometry for every surface touched or reflecting strongly, with roughly its colour [S18].
4. **Light:** sun or window direction from a shadow of known height; environment built from the plate (project the photo onto a sphere, paint the unseen side plain). Product lamps off until this works (P-12-24).
5. **Render twice** (with, without), same seed and samples; plus alpha and a part map.
6. **Composite** in scene-linear (E2), then match tone by zones, then edge softness, then grain last, after all resizing.
7. **Check** at 100 % beside the plate: contact line, edge, black, grain, shadow direction; then a second reviewer.

Shadow direction from one vertical thing: sun elevation = atan(height / shadow length on level ground); azimuth = shadow direction + 180 deg (geometry [unsourced]); needs a solved camera to map pixels to the ground.

```python
# run in 4.5.10
sc = bpy.context.scene; vl = bpy.context.view_layer
cam = sc.camera.data
bg = cam.background_images.new(); bg.image = bpy.data.images.load(PLATE)
bg.alpha = 0.5; bg.frame_method = 'FIT'; cam.show_background_images = True
W, H = bg.image.size; sc.render.resolution_x, sc.render.resolution_y = W, H
sc.render.film_transparent = True
ground.is_shadow_catcher = True
vl.cycles.use_pass_shadow_catcher = True     # then: plate x this pass, and the object over it
vl.use_pass_cryptomatte_object = True
```
```python
# run. E2, plain numpy, all inputs linear float HxWx3, M HxWx1
def composite(plate, r_obj, r_none, M, matt=True):       # matt=False: glossy ground, light is added
    ground = plate*(r_obj + 1e-4)/(r_none + 1e-4) if matt else plate + r_obj - r_none
    return np.clip(M*r_obj + (1-M)*ground, 0, None)
```
```python
# run: exact points give 0.0 %, points read to 0.5 px 1.3 %, to 2 px 6 %. Vanishing-point camera (E6). v1, v2 in pixels, c = image centre, y down
def focal_and_axes(v1, v2, c):
    a, b = np.subtract(v1, c), np.subtract(v2, c)
    f2 = -float(a @ b)
    if f2 <= 0: raise ValueError("not perpendicular directions, or wrong centre")
    f = f2**0.5
    r1 = np.append(a, f); r2 = np.append(b, f)
    r1 /= np.linalg.norm(r1); r2 /= np.linalg.norm(r2)
    return f, np.stack([r1, r2, np.cross(r1, r2)], 1)   # CV axes; flip y,z for Blender
# Blender: cam.sensor_fit='HORIZONTAL'; cam.lens = f * cam.sensor_width / W
```
**Motion (video).** Movie Clip Editor: set sensor width and focal length [S43] -> detect or add markers -> track (motion model to the movement; match against keyframe to avoid drift) [S43] -> Solve; camera only turning: enable Tripod [S43] -> refine focal length or distortion only from a near-true start [S43] -> remove high-error tracks -> set origin, floor, scale -> "Setup Tracking Scene". Ops: `bpy.ops.clip.detect_features`, `track_markers`, `solve_camera`, `setup_tracking_scene` [S40]; they need a clip editor context [unsourced].
**Lens distortion.** Blender has Polynomial, Division, Nuke and Brown models; coefficients are set by hand or calibrated elsewhere (OpenCV grid) [S43]. Undistort the plate for matching, or distort the render before joining, never neither [unsourced].
**Masks.** Image or clip editor in Mask mode; splines in layers; layers add where they cross, splines in one layer make holes; feather sets a soft edge; open (unfilled) splines mask thin things such as hair or wire; can follow tracks or be keyed; used by the compositor [S44]. Use a mask where something in the plate must stand in front of the product (fingers, a leaf), with the edge softened to the plate's blur (E5).

## 4 Settings
| Setting | Value | Why | Stops working |
|---|---|---|---|
| Frame | plate's own aspect and pixels | a 3:4 photo forced into 4:5 squashed a subject 6 % and moved every point (P-12-23) | |
| Film | Transparent | alpha for joining [S40] | |
| Catcher | object Shadow Catcher + pass on | pass on, times the plate: 0.3 levels off a full render; pass off, laid over: 2.4; pass on but the normal picture laid over: no shade at all (tested) | rewritten in 3.0 [S31]; glossy ground needs a real local scene |
| Holdout | on plate-side occluders (hand, stem) | cuts alpha where the plate wins [S40] | soft edges: use a mask |
| Edges | Cryptomatte or alpha | index passes are not anti-aliased [S32] (tested: 0 of 602 edge pixels) | |
| Colour | composite in linear; the plate must not be tone-mapped twice (view transform Standard for the plate path) | [unsourced]; see the colour chapter | |
| Light direction | within 20 deg azimuth of plate | below detection [S20][S21] | polished parts show the surroundings; sun behind camera: stricter [S21] |
| Grain | per channel, var = a*y + b from flat plate patches | photon + read noise [S25]; differs in darks and lights [S26] | denoised phone plates: copy from patches |
| Softness | blur render to the plate's measured edge sigma (E5: read at the crest of the edge, on a denoised plate) | | where DOF is known, set it in the camera instead |
| Tone | match shadow zone and highlight zone, CCT, saturation | zones beat global means [S23]; black and white points [S24] | wrong light direction cannot be graded out |

## 5 Rules
| Rule | Proof |
|---|---|
| Differential render join | a: S18, S19; tested: 0.3 levels off, by ratio or shadow catcher too |
| Key azimuth within 20 deg; over 40 deg is seen | a: S20, S21 (S22: viewers miss much) (not tested) |
| Contact shadow and bounce, computed from touching geometry | a: S27, S28 (share an author) (not tested) |
| Match by zones | a: S23, S24 (not tested) |
| Grain by brightness | a: S25, S26; tested: 0.0200 read for 0.02 |
| Two vanishing points give focal length | a: S13, S14; tested: 1.3 % when points are read to half a pixel |
| Circle alone is twofold | a: S15, S17; tested: outlines of +35 and -35 deg differ by 2.5 % of the radius seen from 20 radii |
| Environment from the plate before colour matching | b: S18 + P-12-24 (not tested) |
| Under a clear cover, move part maps to the picture; fail above 2 px | b: refraction, tested within 0.04 mm; P-12-24 (5-21 px at 3000 px) |
| Mask pass before beauty: every required part has pixels | b: S32 + P-12-17 (needs no test: it is a check) |
HUNCH: "edges, black, warmth, grain, contact, bounce" fail in a fixed order. No study ranks them. Known: shadow softness and surface smoothness change rated realism, number of lights does not [S29].

## 6 Lessons
| Wrong | Evidence | Fix |
|---|---|---|
| Looked like a sticker for days: plate camera was wrong (loose points, turn by eye) | 6 mm and 80 deg errors, P-12-23 | robust fit on many points, outline overlay, a second measured dimension must close |
| Pose read by eye from a visible side face | P-12-17 | level of symmetric point pairs = turn; ellipse ratio = tilt |
| Product alone in empty space, shadows painted: eight rounds of retouching failed | P-12-24 | the touched surface is in the 3D scene |
| Glossy product mirrored a white studio outdoors | P-12-24 | environment from the plate |
| Soft plate, sharp product (detail 1.8 vs 8.6 elsewhere) | P-12-23 | measure plate detail, edge and grain, match |
| Painted-over "empty" plate had lost the true shadow and skin | P-12-24 | keep the original plate everywhere outside the object |
| Recolouring after joining left a halo | P-12-23 | change the plate first, then join |
| Flat layer on a still-life with height read as toy | P-12-24 | solve pose from a stand-in in the plate |
| Same edge failed four checks | P-12-24 | after two failed fixes, reframe so the edge is not needed |

## 7 Faults
| You see | Cause | Fix |
|---|---|---|
| Floating | no contact shadow, ground plane height wrong | local geometry, check contact line |
| Slides in video | focal or distortion wrong, few tracks | refine, undistort, more parallax |
| Dark box around product | catcher pass or world counted twice | plate x catcher pass, or the ratio of two renders with identical settings |
| Bright or dark fringe | premultiplied/straight alpha mix | composite premultiplied [unsourced] |
| Sticker look | edges harder, blacks deeper, no grain | match E5, zones, E3/E4 |
| Toy look | mirrored surroundings or scale wrong | plate environment; known size |
| Labels on parts shifted | map rendered without the clear cover | measure offset, move map |
| Join lines in stitched windows | denoise or noise differs | same settings, overlap |

## Part map and visibility check before rendering
Render a mask-only pass at few samples from the final camera. Count pixels per required part (Cryptomatte or index [S32]); set a floor per part (e.g. a logo: cap height in px); check blur at the part with the DOF circle: blur_px = (focal_mm x aperture_mm x |d - focus|) / (d x focus) x W / sensor_mm, aperture_mm = focal_mm / N. That is Blender's lens, tested within 1 %; a real lens has (focus - focal_mm) in place of focus, 1.5 times more blur at 300 mm with a 100 mm lens. Fail the shot, not the render.

## Small product in a wide picture
Render the product as a window of the same camera (our research notes (not in the kit) E1), or with Border + "crop to border" [S40], at 2x or more, then place by the known window rectangle, not by matching likeness (a likeness test picked the soft source exactly on fine detail, P-12-26). Overlap a margin so denoising and filters have neighbours [unsourced].

## 8 Engines, sources, 5.x
E1-E6 in our research notes (not in the kit), with known answers. Repos: IPPE (BSD-3, take), PoseLib (BSD-3, library), fSpy (GPL, idea only).
5.x: `scene.node_tree` removed (`compositing_node_group`), passes renamed (IndexMA -> Material Index etc.) [S45]; 5.2 added mask layer moving [S45]. Cycles camera maths unchanged on main [S2].

## Sources
- [S2] https://raw.githubusercontent.com/blender/blender/main/intern/cycles/blender/camera.cpp
- [S13] https://bmva-archive.org.uk/bmvc/1999/papers/27.pdf
- [S15] https://docs.opencv.org/4.x/d5/d1f/calib3d_solvePnP.html
- [S17] https://arxiv.org/pdf/1804.04922
- [S18] https://www.pauldebevec.com/Research/IBL/debevec-siggraph98.pdf
- [S19] https://arxiv.org/pdf/1912.12297
- [S20] https://graphics.unizar.es/papers/LopezMoreno_APGV2010.pdf
- [S21] https://people.csail.mit.edu/lavanya/PDF/tanetal15_TAP.pdf
- [S23] https://graphics.cs.yale.edu/sites/default/files/2012sig_compositing.pdf
- [S24] https://learn.foundry.com/nuke/content/reference_guide/color_nodes/grade.html
- [S25] https://webpages.tuni.fi/foi/papers/Foi-PoissonianGaussianClippedRaw-2007-IEEE_TIP.pdf
- [S26] https://benmcewan-website.pages.dev/blog/re-graining-your-comp-using-existing-plate-grain
- [S29] https://techreports.cs.unc.edu/papers/03-031.pdf
- [S31] https://developer.blender.org/docs/release_notes/3.0/cycles/
- [S32] https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/render/layers/passes.rst
- [S40] https://docs.blender.org/api/4.5/ (bpy.types.Camera, CameraDOFSettings, Object, ViewLayer, RenderSettings, CameraBackgroundImage, MovieTrackingCamera, bpy.ops.clip, bpy_extras.object_utils)
- [S43] manual 4.5, motion tracking: https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/movie_clip/tracking/clip/introduction.rst , https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/movie_clip/tracking/clip/toolbar/solve.rst , https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/movie_clip/tracking/clip/toolbar/track.rst
- [S44] manual 4.5, masking: https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/movie_clip/masking/introduction.rst , https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/movie_clip/masking/sidebar.rst
- [S45] https://developer.blender.org/docs/release_notes/5.2/ and /5.3/ (cycles, motion_tracking, animation_rigging, python_api)

