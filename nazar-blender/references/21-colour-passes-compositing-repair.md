# 21 Colour, passes, compositing, repair
4.5 LTS. Newest stable today: 5.3 (2026-11-10); 5.2 is the newer LTS [S29]. [S..] = the list at the end,

## 1. What it is for
Turning render data into the delivered picture without losing colour, light or edges. Fix shape, material and light in the 3D scene first; composite only what is colour, join, noise or export. A print layout, label text or logo is set in the layout tool, not painted in the compositor.

## 2. How it works
- Cycles works in linear light (Rec.709 primaries in 4.5). A view transform turns it into screen values [S1].
- EXR holds the linear data with nothing lost; PNG/JPEG hold the view-transformed result [S1].
- Passes are extra layers: light groups (add back to Combined), denoising data, Cryptomatte, depth [S6].
- The compositor is premultiplied [S5].

## 3. Steps
By hand
1. Choose the view transform before lighting (table below).
2. View Layer: add light groups and assign every lamp and the world; enable Cryptomatte Object; enable Denoising Data [S6].
3. Output: OpenEXR MultiLayer, Half, ZIP [S6, R11].
4. Render a small size. Check exposure with False Color [S1].
5. Composite: add light groups, denoise once (R04), grade, masks from Cryptomatte, export.
6. Compare with the approved picture by cells (R01), look at the worst cell at 100 %.
7. Export copies per destination (section 4).

By script (run in 4.5.10; names checked against https://docs.blender.org/api/4.5/ [S33])
```python
import bpy
s = bpy.context.scene; vl = bpy.context.view_layer
s.view_settings.view_transform = 'Khronos PBR Neutral'   # 'AgX', 'Standard'
s.view_settings.exposure = 0.0                            # stops
for n in ('key', 'fill', 'rim'):
    vl.lightgroups.add(name=n)
bpy.data.objects['KeyLight'].lightgroup = 'key'
vl.use_pass_cryptomatte_object = True
vl.pass_cryptomatte_depth = 6
vl.cycles.denoising_store_passes = True
s.cycles.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
s.cycles.denoising_prefilter = 'ACCURATE'
im = s.render.image_settings
im.file_format = 'OPEN_EXR_MULTILAYER'; im.color_depth = '16'; im.exr_codec = 'ZIP'
# Cryptomatte layers stay 32 bit in this file (tested)
```
Repair one region only (run in 4.5.10; the region equals the full frame exactly before denoising):
```python
r = s.render
r.use_border, r.use_crop_to_border = True, False        # keeps full-frame registration
r.border_min_x, r.border_max_x = 0.40, 0.55             # 0..1 of the frame
r.border_min_y, r.border_max_y = 0.30, 0.45
```
Save the repair to its own file name; never over the first pass. Join noisy, with the same seed and samples, then denoise once (denoised apart, the seam is 2 % off, one row in ten more; tested); check the seam by cells.

## 4. Settings
| Setting | Value | Why | Cost / limit |
|---|---|---|---|
| View, exact brand colour | Khronos PBR Neutral | base colour kept: 3 to 5 levels off on lit plastic, 3 to 9 for dark or saturated colours (tested) [S2] | flat print needs the inverse value (R07) |
| View, flat artwork only | Standard | 1:1 up to 1.0 [S1] | clips and skews hue above 1.0 [S3] |
| View, hot metal, glass, mood | AgX | 16.5 stops, soft highlights [S1] | whites grey: 1.0 shows 197 [T5] |
| Filmic | do not start new work | deprecated [S1] | old files only |
| Exposure | multiply, 2^stops | no re-render [S1] | clamp (R02) |
| Indirect clamp | default 10; raise or 0 to test lost highlights | scales bright samples at render [S8] | more fireflies |
| EXR colour | Half, ZIP | lossless [S1] | 3500x3500: RGBA half is 98 MB raw per layer (8 bytes x 12.25 Mpx); 14 light groups + combined about 1.5 GB before compression (arithmetic) |
| EXR data / Cryptomatte | Full float, lossless | IDs break in half [S23] | 196 MB raw per RGBA layer |
| DWAA/DWAB | previews only | a dim layer made 4 times brighter was up to 8 levels off, ZIP half 0.04 (tested); a third of the size | never on data |
| Denoise | OIDN, Albedo+Normal, Accurate, High | detail [S1, S11] | time |
| Compositor device / precision | CPU; Auto gives full precision in final renders [S1] | laptop | memory grows with pixels x layers: test full size once |
| Web | sRGB, profile embedded; JPEG 4:4:4 or PNG | untagged = sRGB by spec [S30]; R03 | larger files |
| Print | convert with the printer's profile and ink limit; proof | gamut smaller | [unsourced beyond ECI profile list] |

## 5. Rules with proof
**Tested in Blender 4.5.10:** R01, R02, R03, R04, R05, R06, R07, R08, R09, R10, R11, R12, R13, R14, R15, R16, R17, R19, R20. Not tested: R18 (albedo limits, from tables).

 In order of use:
- Colour: R06, R07 (exact swatch needs the inverse value), R08, R18 (true albedo; fix brightness in light).
- Exposure and files: R02, R11.
- Masks: R09, R10.
- Layers: R04, R05, R12, R13, R14.
- Join and repair: R15, R16, R17.
- Check and export: R01, R20, R03, R19.

**Brand colour, order of work.** 1) Ask what must be exact: flat print on the product, or the lit material. 2) Flat art: inverse emission or composite the artwork after the view. 3) Lit material: put the hex as base colour, light white, render a swatch in the scene, read it, correct light first; if the colour is outside 0.08 to 0.8 adjust base colour and record the value. 4) Metals tint reflections; a highlight goes to white in any good transform [S3].
- Glass bottle: label exact by R07; liquid and glass judged by eye, never "exact".
- Shoe: leather base colour from a measured swatch; read the render for red suede too.
- Phone: screen content is emission with inverse value; body colour measured on the lit face.

**Joining an approved small look to a large render.** Fit at small size, apply to large pixels (R16). Guide in colour, not gray, where edges differ only in colour [S14]. Check the reference for faults first (R17). Pixel distances (blur, radius, dot size) are written as a fraction of picture width.

**Glare, grain, spot repair** [unsourced, craft]: glare only from real highlights (Glare node has Threshold, Maximum, Strength [S1]) and judged off/on; grain once, after all joins; 4.5 has no grain node, 5.2 ships a Film Grain asset [S29].

## 6. Lessons from real work (one studio job; evidence, fix)
| Seen | Evidence | Fix |
|---|---|---|
| Average hid a damaged strip | part mean moved 0.3 while a patch fell from 36 to 13 of 255 | R01 |
| Burnt metal pulled to one grey looked drawn | values already clipped; window re-rendered 1.5 stops darker matched (.994) | keep EXR; re-render only if clipped (R02) |
| Large finals copied the small ones' faults and pixel steps | two final sets | R16, R17 |
| Bright dots after a colour step | nearly clear edge pixels | R14 |
| Picture denoised, light layers not: black dots after rebalancing | 12 to 21 pixels in one patch | R04 |
| Mask showed the cover glass, not the part behind | index pass stopped at glass | R10 |
| A second pass overwrote the first pass's files | light-group EXR lost | own file names per pass |
| A region layer read as a full frame | crop misplaced | keep full frame (use_crop_to_border off) or name it as a crop |
| Part map did not sit on the picture under a clear cover (refraction shifts it) | several pictures | shift the map per depth; fail above 2 px |
| A fix judged on one view became the default and broke others | several parts | pass it at 100 % on the spot and in three camera families first |
| Veil over a small product in a wide picture | two pictures | lift it inside a round soft mask only (one job; hunch) |

## 7. Faults
| You see | Cause | Fix |
|---|---|---|
| Brand red looks orange/brown or dull | AgX/Filmic | R08, R06, R07 |
| White sweep is grey | AgX or Neutral ceiling (Neutral: 1.0 shows about 240) | raise exposure or ground light; Standard for flat white |
| Hue jumps in highlights | Standard clipping per channel | Neutral/AgX |
| Lowering exposure leaves flat patches | clipped file or clamp | R02 |
| Dark or bright fringe on cut-out | straight/premultiplied mix | R12, R13 |
| Coloured halo after blur in Pillow | filter() not premultiplied | R12 |
| Jagged mask edge | ID pass | R09 |
| Halo after look transfer | eps too large (0.01) | eps 1e-4, colour guide (tested) |
| Ringing, negative values after upscale | bicubic/Lanczos on HDR | R15 |
| Bands in a soft backdrop | 8-bit rounding | R19 |
| Red line turns brown in JPEG | 4:2:0 | R03 |
| Smeared grain or weave | denoise without guides or too few samples | R05, more samples |
| Noise returns after a light gain | noisy layer multiplied | denoise before the gain or re-render that group |

## 8. Engines, sources, versions
Engines: our research notes (not in the kit) E1 (exact colour), E2 (local difference), E3 (look transfer), E4 (dE2000), E5 (SSIM), E6 (FLIP), E7 (Cryptomatte), E8 (safe filter), E9 (dither).
5.x against 4.5:
- 5.0: working space per file (Rec.709 default, Rec.2020, ACEScg); ACES 1.3/2.0 and AgX HDR views; Convert to Display node [S29].
- 5.0 scripts: `scene.compositing_node_group` replaces `scene.node_tree`; Composite node removed (Group Output); File Output redesigned (`file_output_items`); Alpha Over inputs renamed Background/Foreground [S28, S29].
- 5.1: Mix node colour mode mixes alpha too; 5.2: Film Grain asset; 5.3: new DLSS viewport denoiser (NVIDIA only) [S29].
- Re-run T4/T5 on the new version's LUTs before reusing colour numbers.

## Sources
- [S1] Blender Foundation, manual 4.5 (CC BY-SA 4.0): Color Management, Denoise node, Sampling, image formats, https://docs.blender.org/manual/en/4.5/render/color_management.html ; https://docs.blender.org/manual/en/4.5/compositing/types/filter/denoise.html ; https://docs.blender.org/manual/en/4.5/render/cycles/render_settings/sampling.html ; https://docs.blender.org/manual/en/4.5/files/media/image_formats.html
- [S2] Khronos, PBR Neutral README (CC-BY-4.0), https://github.com/KhronosGroup/ToneMapping/tree/main/PBR_Neutral
- [S3] E. Lalish, write-up and Blender PR 118936 (2024-03-18), https://modelviewer.dev/examples/tone-mapping ; https://projects.blender.org/blender/blender/pulls/118936
- [S5] Blender manual 4.5, Alpha Convert, Alpha Over, Image settings, https://docs.blender.org/manual/en/4.5/compositing/types/converter/alpha_convert.html
- [S6] Blender manual 4.5, Passes, Film, https://docs.blender.org/manual/en/4.5/render/layers/passes.html ; https://docs.blender.org/manual/en/4.5/render/cycles/render_settings/film.html
- [S8] Blender 4.5 Cycles source (Apache-2.0): kernel/film/data_passes.h, light_passes.h, read.h, integrator/path_state.h, closure/bsdf.h, scene/integrator.cpp, addon/properties.py, film/denoising_passes.h, https://projects.blender.org/blender/blender/src/branch/blender-v4.5-release/intern/cycles
- [S11] Intel, Open Image Denoise README (Apache-2.0), https://github.com/RenderKit/oidn
- [S14] He, Sun, Tang, Guided Image Filtering, TPAMI; He & Sun, Fast Guided Filter, arXiv 1505.00996 (2015). Same authors = one source, https://people.csail.mit.edu/kaiming/publications/pami12guidedfilter.pdf ; https://arxiv.org/abs/1505.00996
- [S23] Blender bug T88049; OpenEXR Deep IDs spec (snippet), https://developer.blender.org/T88049 ; https://openexr.com/en/latest/DeepIDsSpecification.html
- [S28] Blender 5.0 release notes, Python API, https://developer.blender.org/docs/release_notes/5.0/python_api/
- [S29] Blender release notes index and 5.0/5.2 Compositor, 5.0 Color Management, 5.3 Cycles, https://developer.blender.org/docs/release_notes/
- [S30] W3C CSS Color 4, https://www.w3.org/TR/css-color-4/
- [S33] Python API 4.5, https://docs.blender.org/api/4.5/

