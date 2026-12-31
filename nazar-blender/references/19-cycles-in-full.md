# Chapter 19 (light, noise and light paths half): Cycles
Blender 4.5 LTS. Sources at the end, rules L## in our research notes (not in the kit). Speed, memory, tiles, sample budgets: the speed half. Lamps and linking: chapter 16.

## 1. What for, when not
Open this when a render is speckled, sparkle is missing or dull, a part changes brightness for no clear reason, or light must be rebalanced after the render. If two seeds show the same speckle, it is not noise: go to the material (chapters 10 to 13) or the lamp (16).

## 2. How it works
1. A ray leaves the camera, hits a surface, asks one lamp "do I see you?" and bounces on. Many such samples are averaged per pixel.
2. **Two ways to find a lamp**, weighted together: aim at it (good for matt parts, small lamps) or bounce into it (good for mirrors, big lamps). Switching one off, or hiding a lamp from one ray type, can change the picture [B9, open bug].
3. **Which lamp?** The light tree guesses the most useful one per surface point. It ignores ray visibility, custom falloff and textures on lamps [S3a]; narrow area lamps get too little weight [B12, open]. With linking, each set of linked lamps has its own tree, so foreign lamps cost nothing [C6, S14a].
4. **Lamp count.** Brightness stays (1.000x, T2, clamp off); noise changes [B2]. Tested with clamp 10 and 0, light tree on and off: an added lamp moves another lamp's light by about 1 %.
5. **Direct or indirect?** Lamp seen by the surface, or in ONE mirror: direct. After two bounces, or through refracting glass: indirect [C3, S2a]. A Transparent BSDF does not count as a bounce [C11].
6. **Clamping** cuts each single contribution above the limit: compares R+G+B with 3 x limit and scales down [C3]. Lamp brightness is about watts / (pi x area): 10 W on 0.1 x 0.1 m = 318. A glint of it covering 1 % of a pixel should add 3.2; clamped at 10 it adds 0.1 [derived]. Tested through glass: a lamp of brightness 80 keeps 39 % at clamp 10, one of 8 loses nothing. So small strong lamps lose, large soft cards do not.
7. **Light groups** are written with the same samples, after clamping, at very little extra cost [S12a, C3]. They stay noisy: Blender does not denoise them, 4.5 to 5.3 [C4].

## 3. Steps
**Speckle: find out what it is**
1. Crop the spot (render region), same samples, seeds 1 and 2.
2. Take off the broad shading (subtract a blurred copy), then correlate the two crops: r. Signal to noise = r / (1 - r): r .5 is 1, .9 is 9, .98 is 49 [P4].
3. r high: it is the scene. Bump too fine, stone facets, a tiny lamp in a mirror: fix there. More samples do nothing (own work).
4. r low: it is noise. Go on in this order: (a) bigger or softer lamp; (b) which group sparks? read the groups; (c) light tree on or off; (d) more samples; (e) denoise; (f) clamp indirect, high value first; (g) several seeds joined by E1 for the few wild pixels left, on those pixels only: on whole glass it is no better than the plain mean and darkens it to 0.92 (tested).

**Shiny final**
1. Clamp direct 0, indirect 0, one crop at final samples.
2. Too many sparks: indirect 100, then 30, then 10. Stop at the first value where the sparkle in the approved crop is still the same. A clamp above every lamp's brightness, watts / (pi x area), takes nothing.
3. Freeze that value, the light tree switch and the sample pattern for all views and versions; changing any of them can change brightness [B1, B6, S11a].

**Rebalance after the render**
1. Every light in a group (L05). Render to EXR, 32 bit float.
2. Check: noisy combined minus the sum of groups is about 0.
3. Denoise each group with albedo and normal, multiply, add; or multiply and add the noisy groups, then denoise the sum once. Both are within 4 % of a real render at gain 3; noisy groups just added 7 % (tested). In linear, before the view transform (L07).
4. Gain above 3 on a noisy group: raise the lamp and render again (L12).

**By script** (run in 4.5.10; names from the 4.5 add-on source [C8]; lightgroup operators: [bpy.ops.scene](https://docs.blender.org/api/4.5/bpy.ops.scene.html))
```python
import bpy
sc = bpy.context.scene; c = sc.cycles; vl = bpy.context.view_layer
c.sample_clamp_direct = 0.0; c.sample_clamp_indirect = 0.0      # 0 = off
c.use_light_tree = True; c.light_sampling_threshold = 0.01
c.blur_glossy = 1.0                                             # Filter Glossy
c.use_guiding = False
c.use_animated_seed = False
vl.cycles.denoising_store_passes = True                         # noisy picture + albedo + normal
sc.render.image_settings.file_format = 'OPEN_EXR_MULTILAYER'
sc.render.image_settings.color_depth = '32'
for seed in (1, 2):
    c.seed = seed
    sc.render.filepath = f'//noise/seed{seed}'
    bpy.ops.render.render(write_still=True)
```
Outside Blender, on two linear grey crops (run on made-up data: r .50, SNR 1.0; and on renders: polished ring .99 and cut glass .60 are the scene, smooth floor .28 is mostly noise):
```python
import numpy as np

def blur(a, r):                     # box blur; Pillow's BoxBlur refuses float pictures
    k = np.ones(2 * r + 1) / (2 * r + 1)
    a = np.pad(a, r, mode='edge')
    a = np.apply_along_axis(np.convolve, 0, a, k, 'valid')
    return np.apply_along_axis(np.convolve, 1, a, k, 'valid')

def snr(a, b, r=4):                 # known answer: r .5 gives 1
    a, b = a - blur(a, r), b - blur(b, r)
    k = float(np.corrcoef(a.ravel(), b.ravel())[0, 1])
    return k, (k / (1 - k) if k < 1 else float('inf'))
```
One wild pixel can spoil r: clip both crops at their 99.9 percentile first [unsourced].

## 4. Settings
Defaults are the same in 4.5 and 5.3 [C8].
| Setting | Default | For shiny products | Why, cost | Limit |
|---|---|---|---|---|
| Clamp direct | 0 = off | 0 | keeps lamp glints [S2a] | |
| Clamp indirect | 10 | 0 first, see steps | 10 cuts sparkle in glass, gems, double mirrors [C3] | off = more fireflies, more samples [B7] |
| Filter Glossy | 1.0 | keep; try 0 if caustic light must stay sharp | blurs shiny bounces after a rough one [S2a, S5a] | pure mirror chains untouched |
| Light tree | on | on; one A/B per scene | less noise with many lamps [S3a] | weak with lamp visibility, falloff, textures [S3a]; flicker reports open [B12] |
| Light threshold | 0.01 | 0 if tiny weak lamps matter | skips weak lamps by chance [S3a] | high value = more noise |
| Max bounces | 12; diffuse 4, glossy 4, transmission 12 | glossy 8 for mirror-in-mirror [unsourced]; glass: chapter 13 | too few = dark | time |
| Transparent bounces | 8 | raise when stacked cut-outs or leaves turn black [unsourced] | | time |
| Caustics, reflective and refractive | on | on; off when they only add sparks | off = shadows of glass go too dark | S5 |
| Shadow caustics | off | see below | | |
| Path guiding | off | off; for light that arrives by bounces, from about 500 samples (tested: such a part 30 to 50 % less error for 2.2 times the time; nothing at 64) | processor only [S3a]; skipped under roughness 0.05 and on see-through surfaces [C8]; 128 to 256 training samples are usually enough [S3a] | not made for hard caustics |
| Seed | 0 | fixed for comparisons, two seeds for tests | | film: animated seed |

**Shadow caustics (MNEE):** light through glass into its own shadow, for example under a bottle or lens. Tick it on lamp, caster and receiver. Needs a mesh with smooth normals, refraction only, at most 4 refractive surfaces in a row, ignores bump, only inside the shadow [S9a, S12a]. Black spots can appear [B13, open]. The code drops steps under 0.001 scene units [C7]: at metre scale that is 1 mm, so small glass shows nothing (tested, scene in metres: a lens 115 mm wide throws a patch 3.7 times brighter, 23 mm 0.21, 6 mm 0.02). Enlarge the scene for small glass, for example work in mm units. Refractive caustics must be on.

**Denoising** [S3a, R4]
- Give it albedo and normal; without them fine print and grain smear.
- Denoise once, on the full picture, at the end; keep the noisy picture in the file (Store denoising data).
- It hides noise, not wrong light. A firefly before denoising becomes a soft blob after: remove it first (E1).
- Look at 100 % beside a clean crop: stone facets, engraving, weave and small type go first [unsourced].

## 5. Rules
**Tested in Blender 4.5.10:** L03, L05, L06, L09, L10, L11, L12, L16. Nothing left untested.

L03 lamp count is neutral. L05 groups add up to the NOISY picture. L06 groups are not denoised. L09 indirect clamp cuts glints. L10 direct clamp 0. L11 two seeds. L12 gain limit 3. L16 guiding. Details, limits and proof in our research notes (not in the kit).
Hunches: r limits, weak groups stay noisy because adaptive sampling looks at the full picture only (H04).

**Examples**
- Perfume bottle: sparks on the ground under the glass. Two seeds differ, group "back" holds them: larger back card, then indirect clamp 100.
- Running shoe: speckle in the mesh, r .97: the weave, not noise. Blur the bump or render larger, do not add samples.
- Cut-glass bowl: dull after switching to defaults: indirect clamp 10. Set 0, twice the samples.
- Kitchen interior through a window: matt walls, bounce light only: guiding on, 500 samples or more, indirect clamp 0 or 100 (10 throws away half of that light), portal in the window [S7a].
(The four are worked applications of the rules, not rendered cases.)

## 6. Lessons
| What went wrong | Evidence | Do |
|---|---|---|
| Grain in a stone, samples raised for nothing | 64 and 256 samples agree at .98 (own work) | two seeds first |
| Speckle after a relight | gain 9.5 on one group at 64 samples (own work) | gain up to 3, else render |
| Black dots after a relight | a noisy layer taken from a denoised picture; 12 to 21 dots per patch (own work) | denoise before the gain (L06) |
| We blamed lamp count for 1.67x | our own story was wrong: T2 gives 1.000 | search L03's causes |
| Grey sheet over polish, no lamp to blame | glowing strips and world were in no group (own work) | L05 |
| Final did not match its preview | gains file named groups that did not exist (own work) | L13 |

## 7. Faults
| See | Cause | Fix |
|---|---|---|
| Single white dots | small lamp found only by a mirror bounce | bigger lamp, caustics off, clamp indirect, E1 |
| Dots only in one group | that lamp or glowing part | change it alone |
| Sparkle weaker than in the test | clamp 10 is the default | L09 |
| Brightness shifts with light tree on or off | indirect clamping [B6] | clamp off, or freeze both |
| Speckle stays with more samples | detail finer than a pixel | fix bump or stone, render larger |
| Smeared grain, blobs | denoiser without albedo and normal, or a firefly before it | see Denoising |
| Relit picture noisy | groups are noisy | L06, L12 |
| Sum of groups is below the picture | ungrouped light; shadow catcher | L05 |
| Glass shadow black | refractive caustics off, or too few transmission bounces | switch on, raise; a thin cover: Transparent mix |
| Flicker in film | light tree reports open [B12] | test with the tree off |
| Film grain stands still like a dirty lens | fixed seed | animated seed |

## 8. Engines, sources, versions
Engines: E1 seed join without fireflies, E2 noise test, E3 relight, E4 noise per detail size, E6 merge of sample ranges, E7 picture difference.
Versions: 4.2 new files use blue-noise sampling [release notes 4.2]. 5.0 tiling always on; 5.1 denoises textured see-through parts better; 5.2 world shadow switch; 5.3 colour split (dispersion) in the Principled material, DLSS for the NVIDIA viewport only [S15a]. Clamp, guiding limits and group noise unchanged up to 5.3 [C4, C8].

# Chapter 19 (speed and memory half): Cycles on a processor
Blender 4.5 LTS. Current 5.3 [S23b]. Sampling theory, materials and noise by light: see the light half.

## 1. What for, when not
Use when a picture is too slow, too big for memory, or must be made in parts. Real-time look is enough: chapter 20. A wrong light or scene is not fixed by samples: render twice with two seeds; speckle that stays put is the scene.

## 2. How it works
- Each pixel averages random paths; variance falls as 1/samples, so half the noise costs about 4x [S38b] (tested: 4x leaves 0.41 to 0.58).
- Adaptive sampling stops a pixel when two halves of its samples agree (error scaled by exposure and brightness), checked every 16 samples; an unconverged pixel keeps its neighbours sampling [S2b,S3b,S4b].
- Time = fixed part (sync, acceleration structure, denoise, compositing) + samples actually taken x cost per sample.
- Memory = scene data + render buffer (pixels x floats x 4 bytes) + denoiser + compositor layers. Tiles hold only the tracing buffer on disk; the full frame returns at the end [S25b,S8b].

## 3. Steps
By hand: Render > Sampling, Light Paths, Performance. Order: (1) noise threshold and max samples, (2) denoise with albedo and normal, (3) light tree A/B, (4) bounces down until a difference shows, (5) persistent data for sequences, (6) tile size only if memory is short.

By script (run in 4.5.10; names checked in the installed add-on [S1b] and https://docs.blender.org/api/4.5/bpy.types.RenderSettings.html):
```python
import bpy
sc = bpy.context.scene; c = sc.cycles; r = sc.render
sc.render.engine = 'CYCLES'; c.device = 'CPU'
c.samples = 256; c.use_adaptive_sampling = True
c.adaptive_threshold = 0.01; c.adaptive_min_samples = 0   # 0 = automatic
c.use_light_tree = True; c.use_guiding = False
c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'
c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; c.denoising_prefilter = 'ACCURATE'
r.use_persistent_data = False
```
Window (border) render:
```python
W, H = r.resolution_x, r.resolution_y
def window(x0, y0, x1, y1, pad=96):            # pixels from top-left
    r.use_border = True; r.use_crop_to_border = True
    r.border_min_x = max(0, x0 - pad) / W; r.border_max_x = min(W, x1 + pad) / W
    r.border_min_y = 1 - min(H, y1 + pad) / H; r.border_max_y = 1 - max(0, y0 - pad) / H
```
Trim the pad after joining. Check the joined size pixel-exactly (border fractions round).

## 4. Settings
| Setting | Value | Why / cost | Stops working when |
|---|---|---|---|
| Noise threshold | 0.01 default; 0.02-0.05 tests | main quality knob [S1b,S7b] | 0 = automatic max(0.001, 1/samples) [S2b] |
| Min samples | 0 | automatic max(4, ceil(16/thr^0.3)): 0.1 about 32, 0.01 about 64 [S2b] | small bright details missed: raise it [unsourced] |
| Max samples | 128-512 studio [unsourced] | ceiling | threshold never reached: max decides time |
| Light tree | on; A/B | 40 lamps: a third of the noise, 26 % slower per sample; 1 lamp: hardly any gain (tested) | custom falloff, ray visibility, textured emitters [S7b] |
| Light threshold | 0.01 [S1b] | skips weak lights | many tiny lights that matter: 0 |
| Path guiding | off | CPU only, learns hard indirect paths [S7b] | not a caustic solver |
| Max bounces | 12 default [S1b] | time | glass and gems need more transmission [unsourced here] |
| Clamp indirect | 10 default [S1b] | kills fireflies | biased: light above the clamp is cut (R07, light half) |
| Denoise | OIDN, albedo+normal, accurate, high | [S7b] | prefilter None only if aux passes are clean |
| Persistent data | on for sequences | keeps data between frames, costs RAM [S8b] | memory short |
| Tiling / tile | on, 2048 | less memory; small tiles can help one slow small object [S8b] | 5.x: always on [S14b,S26b] |
| Threads | auto, or one less to keep working [S8b] | | |

## 5. Rules
**Tested in Blender 4.5.10:** R03, R04, R05, R07, R10, R16, R19. Nothing left untested.

- R03 estimate from two sample counts. R04 memory test at final size. R05 count pass memory.
- R10 window renders: noisy, 96 px spare, join, denoise once (tested: 1.9 % error at the join without spare, 0.2 % with 96 px).
- R16 4x samples for half the noise. R19 light tree A/B. R07 freeze clamp and sampling strategy after approval.
Numbers for R05: measured peak 36 bytes per pixel for each light group: 440 MB at 3500 px, 1.3 GB at 6000 px. Each compositor layer copy adds 16 bytes per pixel (196 and 576 MB).

Examples: (bottle) one window over the label re-rendered after an artwork change; (shoe) 6000 px with 3 light groups instead of 12; (furniture interior) guiding A/B, open studio sets usually need none (hunch H05).

## 6. Lessons
| What went wrong | Evidence | Fix |
|---|---|---|
| Final died of memory though previews passed | 14 light-group passes added about 6 GB at 4000 px (own work) | 1-sample memory test at final size; keep only groups that will change |
| 1-sample test predicted 9 h, render took 44 min | 277 s x 115 vs 2651 s (own work) | two-point estimate |
| A part nobody touched changed brightness after a lamp change | cause never proven; extra lamps alone do not brighten other parts with clamp off (measured: ratio 1.000) | compare every part; after any clamp change check again |

## 7. Faults
| See | Cause | Fix |
|---|---|---|
| "Error writing tile" at the end | temp drive full or swap | free disk, set temp directory (R15) |
| Seam in joined windows | denoised separately, or adaptive edge | join noisy, pad, denoise once |
| Brightness changed after a speed tweak | clamp + other sampling | clamp 0 to compare, or revert |
| More samples, same speckle | it is the scene (reflections) | fix light; compare two seeds |
| Slower with light tree | few lights | turn off; the gain with one lamp is small |

## 8. Engines, sources
E2 two-buffer error, E5 OIDN. Sources at the end. Versions: 5.0 tiling forced on [S14b]; 5.1 CPU rendering on Windows often 5-20% faster [S20b]; 5.2 texture cache cuts texture memory [S21b]; 5.3 adds dispersion for glass [S23b] (cost not measured).

## Sources
- [S2a] Light Paths, manual 4.5. https://docs.blender.org/manual/en/4.5/render/cycles/render_settings/light_paths.html . "other bright lights/reflections will be dimmed as well"
- [S3a] Sampling, manual 4.5. https://docs.blender.org/manual/en/4.5/render/cycles/render_settings/sampling.html . "Path guiding is only available when rendering on a CPU."
- [S5a] Reducing Noise, manual 4.5. https://docs.blender.org/manual/en/4.5/render/cycles/optimizations/reducing_noise.html . "If set too low this can cause missing highlights in the image"
- [S7a] Light Settings (Cycles), manual 4.5. https://docs.blender.org/manual/en/4.5/render/cycles/light_settings.html . "smaller values create sharper light simulating a gridded softbox"
- [S9a] Cycles Object Data, manual 4.5. https://docs.blender.org/manual/en/4.5/render/cycles/object_settings/object_data.html . "MNEE Caustics are an approximation of caustics"
- [S11a] Release notes 3.5, Cycles. https://developer.blender.org/docs/release_notes/3.5/cycles/ . "Clamping is a biased method that depends on the sampling strategy."
- [S12a] Release notes 3.2, Cycles. https://developer.blender.org/docs/release_notes/3.2/cycles/ . Sections "Light Groups", "Shadow Caustics"
- [S14a] Cycles light and shadow linking, developer handbook. https://developer.blender.org/docs/features/cycles/light_linking/ . "a specialized light tree is built for every light set"
- [S15a] Release notes 5.0, 5.1, 5.2, 5.3 (Cycles, rendering, EEVEE). https://developer.blender.org/docs/release_notes/5.3/cycles/ (change the number). Tag v5.3.1 is the newest 5.x tag in the Blender repository on 2026-12-26.
- [B1] #162535 https://projects.blender.org/blender/blender/issues/162535 (Alaska, 2026-08-10): "Light clamping behaves differently as the number of lights in the scene increases"
- [B2] #101418 https://projects.blender.org/blender/blender/issues/101418 (Brecht Van Lommel, 2022-09-29): "More lights in the scene means samples are more noisy, which means different clamping results."
- [B6] #166993 https://projects.blender.org/blender/blender/issues/166993 (Alaska, 2026-11-22): light tree on or off changes indirect light "if you use indirect light clamping"
- [B7] #167275 https://projects.blender.org/blender/blender/issues/167275 (2026-11-27): raising the default indirect clamp from 10 to 100 was refused; Brecht: "a real trade-off"
- [B9] #103977 https://projects.blender.org/blender/blender/issues/103977 (Sebastian Herholz, open, confirmed 2026-02): ray visibility switches on lamps give different results by sampling method
- [B12] #141576 https://projects.blender.org/blender/blender/issues/141576 (open): narrow area lamps get too little weight in the light tree. #158837 https://projects.blender.org/blender/blender/issues/158837 , #147592 https://projects.blender.org/blender/blender/issues/147592 (open): flicker with the light tree
- [B13] #100861 https://projects.blender.org/blender/blender/issues/100861 (open): shadow caustics leave a black spot. #144258 https://projects.blender.org/blender/blender/issues/144258 : linking exclusion leaks with subsurface materials
- [C3] https://github.com/blender/blender/blob/blender-v4.5-release/intern/cycles/kernel/film/light_passes.h: `film_clamp_light`, `film_write_direct_light`, `film_write_surface_emission`; "Clamping is done on a per-contribution basis"
- [C4] https://github.com/blender/blender/blob/blender-v4.5-release/intern/cycles/scene/pass.cpp (`support_denoise = !is_lightgroup`) and https://github.com/blender/blender/blob/blender-v4.5-release/intern/cycles/blender/sync.cpp (light groups added as `PassMode::NOISY`); same in 5.0, 5.1, 5.2, 5.3; main (5.4 alpha) still adds them as noisy
- [C6] https://github.com/blender/blender/blob/blender-v4.5-release/intern/cycles/kernel/light/tree.h `light_tree_root_node_index`: one tree root per receiver set
- [C7] https://github.com/blender/blender/blob/blender-v4.5-release/intern/cycles/kernel/integrator/mnee.h: `MNEE_MIN_DISTANCE 0.001f`, 6 casters, smooth normals needed, triangle mesh only
- [C8] https://github.com/blender/blender/blob/blender-v4.5-release/intern/cycles/kernel/integrator/surface_shader.h (guiding switched off when not fully opaque or roughness under the threshold), https://github.com/blender/blender/blob/blender-v4.5-release/intern/cycles/blender/addon/properties.py (defaults; 5.3 values are the same)
- [C11] https://github.com/blender/blender/blob/blender-v4.5-release/intern/cycles/kernel/integrator/path_state.h: "ray through transparent keeps same flags from previous ray and is not counted"
- [P4] Radermacher, Ruiz, on cross-correlation and noise, equations 3 to 8 (cites Frank and Al-Ali 1975). https://par.nsf.gov/servlets/purl/10092637
- [R4] Intel, Open Image Denoise documentation. https://www.openimagedenoise.org/documentation.html . "the prefiltered auxiliary images can be reused for denoising multiple AOVs"
- [S1b] cycles add-on properties.py, Blender 4.5 install, Apache-2.0, https://github.com/blender/blender/blob/v4.5.0/intern/cycles/blender/addon/properties.py
- [S2b] integrator.cpp v4.5.0, Apache-2.0, https://github.com/blender/blender/blob/v4.5.0/intern/cycles/scene/integrator.cpp
- [S3b] adaptive_sampling.h v4.5.0, Apache-2.0, https://github.com/blender/blender/blob/v4.5.0/intern/cycles/kernel/film/adaptive_sampling.h
- [S4b] Dammertz, Hanika, Keller, Lensch, A Hierarchical Automatic Stopping Condition for Monte Carlo Global Illumination, https://jo.dreggn.org/home/2009_stopping.pdf
- [S7b] Manual 4.5, Cycles sampling, https://docs.blender.org/manual/en/4.5/render/cycles/render_settings/sampling.html
- [S8b] Manual 4.5, Cycles performance, https://docs.blender.org/manual/en/4.5/render/cycles/render_settings/performance.html
- [S14b] 5.0 Cycles notes, https://developer.blender.org/docs/release_notes/5.0/cycles/
- [S20b] 5.1 notes, https://developer.blender.org/docs/release_notes/5.1/cycles/ , https://developer.blender.org/docs/release_notes/5.1/python_api/
- [S21b] 5.2 LTS notes, https://developer.blender.org/docs/release_notes/5.2/cycles/ , https://developer.blender.org/docs/release_notes/5.2/python_api/
- [S23b] 5.3 notes (current stable, 10 Nov 2026) and release index, https://developer.blender.org/docs/release_notes/5.3/cycles/ , https://developer.blender.org/docs/release_notes/5.3/python_api/ , N/
- [S25b] tile.cpp, path_trace.cpp, session.cpp v4.5.0, Apache-2.0, https://github.com/blender/blender/blob/v4.5.0/intern/cycles/session/tile.cpp , https://github.com/blender/blender/blob/v4.5.0/intern/cycles/integrator/path_trace.cpp , https://github.com/blender/blender/blob/v4.5.0/intern/cycles/session/session.cpp
- [S26b] sync.cpp v5.0.0 and v4.5.0, Apache-2.0, https://github.com/blender/blender/blob/v4.5.0/intern/cycles/blender/sync.cpp
- [S38b] Pharr, Jakob, Humphreys, Physically Based Rendering 4e, Monte Carlo basics (CC BY-NC-ND), https://pbr-book.org/4ed/Monte_Carlo_Integration/Monte_Carlo_Basics

