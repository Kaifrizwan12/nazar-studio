# 15 · Soft and living things: food, skin, cream, hair, plants, wax
4.5 LTS; newest release 5.3 (10 Nov 2026) [S12]. [Sn] the list at the end, R our research notes (not in the kit), E our research notes (not in the kit), T our research notes (not in the kit). [unsourced] = advice only.

## 1. What for, and when not
Matter that light enters: food, skin, cosmetics, wax, soap, petals, hair, steam. Glass, ice, clear liquid: chapter 13. Cloth, paper, leather: 14. Pouring and splashing: 25. A close human face or hand as the subject is the hardest case; a photographed hand with the product composed in is often the better route [S33, one project].

## 2. How it works
- Subsurface: light goes in, bounces, comes out nearby. Radius per colour says how far; red goes furthest in flesh [S1].
- Translucency of a sheet: light goes through without moving sideways (Translucent BSDF) [S5].
- Volume: light meets particles in a space (steam, a liquid body) [S5].
- Hair: thin curves with their own shader; colour is mostly light bouncing from strand to strand, so bounces matter [S16, S31].
- Shine on top is separate from all of these.

## 3. Steps
1. Scale: model in real size, apply scale.
2. Form first: lumps, cuts, pores, folds. No shader repairs a smooth blob [unsourced].
3. Mesh: closed, manifold, no inner faces (R01). Sheets: R02.
4. Base colour from a photo, linear; radius from E1 or the table below.
5. Surface: roughness map; coat only where wet or greasy (R12).
6. Light with one side-back source; set translucency under it (R09).
7. Compare a 100 % crop with a real photo.

Script patterns (not run; names from 4.5 source and API: https://docs.blender.org/api/4.5/bpy.types.ShaderNodeBsdfPrincipled.html):
```python
import bpy
m = bpy.data.materials.new("flesh"); m.use_nodes = True
nt = m.node_tree; p = nt.nodes["Principled BSDF"]
p.subsurface_method = "RANDOM_WALK_SKIN"
p.inputs["Base Color"].default_value = (0.44, 0.22, 0.13, 1)
p.inputs["Subsurface Weight"].default_value = 1.0
p.inputs["Subsurface Radius"].default_value = (3.67, 1.37, 0.68)   # mm
p.inputs["Subsurface Scale"].default_value = 0.001                  # scene in metres
p.inputs["Subsurface IOR"].default_value = 1.4
p.inputs["Roughness"].default_value = 0.5

# leaf or paper, 4.5-5.1
out = nt.nodes["Material Output"]
tr = nt.nodes.new("ShaderNodeBsdfTranslucent")
tr.inputs["Color"].default_value = (0.35, 0.5, 0.03, 1)
mix = nt.nodes.new("ShaderNodeMixShader"); mix.inputs["Fac"].default_value = 0.4
nt.links.new(p.outputs["BSDF"], mix.inputs[1])
nt.links.new(tr.outputs["BSDF"], mix.inputs[2])
nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])

# hair
h = nt.nodes.new("ShaderNodeBsdfHairPrincipled")
h.model = "CHIANG"; h.parametrization = "MELANIN"
h.inputs["Melanin"].default_value = 0.75
sc = bpy.context.scene
sc.cycles_curves.shape = "THICK"          # "RIBBONS" when small on screen
sc.cycles.max_bounces = 24; sc.cycles.transmission_bounces = 24   # pale hair, see T4
sc.cycles.volume_bounces = 2              # thick steam
sc.cycles.debug_use_compact_bvh = True    # memory short

# liquid body
v = nt.nodes.new("ShaderNodeVolumeCoefficients")
v.inputs["Absorption Coefficients"].default_value = (100.1, 165.0, 246.8)  # per metre (cola)
```

## 4. Settings
| Setting | Value | Why / cost | Stops at |
|---|---|---|---|
| Method | Random Walk for objects; Skin for skin and textured colour; Burley if noise kills | [S1, S2]; Burley can be cleaner | Burley poor on thin parts |
| Weight | 0 or 1 | a mix is rarely physical [S2] | |
| Radius x Scale | from mm; never default 50/10/5 mm (R06) | | |
| 4.5 Random Walk | 12.57 x free path (R03) | code factor [S8] | 5.2+: free path itself [S9] |
| Anisotropy | 0; up to 0.8 skin [S2] | clamped 0.9 in 4.5, negative 5.2+ [S8, S11] | |
| Subsurface IOR | 1.4 | Skin method only [S19] | |
| Volume bounces | 0 wisps, 2-4 thick white (R15) | noise, time | |
| Transparent bounces | default 8 [S18]; raise for stacked alpha cards | | |
| Curve shape | R20 | | |

Start radii (4.5, mm, R G B; measured [S13], converted by us, T1 open):
| Material | Random Walk | Skin method | Base colour |
|---|---|---|---|
| Skin, pale | 11.4 7.6 6.5 | 4.8 1.7 1.1 | .63 .44 .34 |
| Skin, darker sample | 16 12 8.4 | 3.7 1.4 0.7 | .44 .22 .13 |
| Apple flesh | 5.5 5.3 6.2 | 7 6.4 1.9 | .85 .84 .53 |
| Potato | 18 18 19 | 14 7 2 | .77 .62 .21 |
| Raw chicken | 76 44 22 | 12 3.9 1.8 | .31 .15 .10 |
| Whole milk | 4.9 3.9 3.3 | 11 6.6 2.5 | .91 .88 .76 |
| Ketchup | 52 12 8.5 | 4.8 0.6 0.4 | .16 .01 .00 |
| Marble (stand-in for wax, soap) | 5.7 4.8 4.2 | 8.5 5.6 4 | .83 .79 .75 [H6] |

## 5. Rules
our research notes (not in the kit) R01-R23. First five to apply: R01, R06, R10, R12, R09.

## 6. Wet, dry, steam, food, cosmetics, plants
- Wet porous: darker base and a water film together (R07); water inside also makes the material scatter more forward, so it absorbs more [S21]. Wet paper flips with back light (R08).
- Drops: separate meshes, varied size, more at the bottom of a cold surface; stylists use glycerin and water so they stay [S26]. See chapter 13 for liquid on glass.
- Steam: volume or a photographed plate; dark ground (R14); keep it off the logo and the product edge [unsourced].
- Food: undercooked, freshly oiled food is what stylists shoot [S26]: in 3D keep colour moist and saturated, edges browned, gloss in patches, crumbs as geometry.
- Cream, lotion: form carries it (peak, swirl, smear); then scatter and a soft broad highlight [unsourced].
- Lipstick, candle: waxy solid, small radius, one soft long highlight [unsourced].
- Leaves: two colours (reflect, transmit), veins in normal and in transmission, waxy top smoother than underside [R22; rest unsourced].

## 7. Hair and fibres
- Budget: memory grows with segments; full character grooms need far more than 16 GB [S20, estimate]. Product fibres (brush, plush, carpet patch) are fine: start with 20 000 curves and measure (T4).
- Chiang: close-up; Huang: near and far, supports flat cross-section (0.8-1 Asian, 0.65-0.9 Caucasian, 0.5-0.65 African hair) [S3, S17].
- Roughness very low looks metallic and sparkles [S3]. Vary strands with Random Color and Random Roughness [S3].
- Pale hair: bounces (R18). Black hair reads by its highlight only: place a long source [unsourced].

## 8. Lessons from real work (one project)
| Went wrong | Fix |
|---|---|
| A product composed on a photographed hand read pasted for many rounds [S33] | the body that touches the product stands in the 3D scene (stand-in surface), so shadow and skin light are computed |
| Skin lost fine detail after an AI recolour (1.8 against 8.6) [S33] | measure detail beside the product; restore from the original |
| Parts dimmed inside their material to suit one lamp vanished under another [S33] | materials hold true values; correct in light |

## 9. Faults
| You see | Cause | Fix |
|---|---|---|
| Painted plastic food | no scattering, one roughness | R10, R12 |
| Wax doll skin | radius too long or grey, detail only in colour | R05, R11 |
| Glowing, see-through small part | default radius | R06 |
| Black lines or patches | overlapping or open mesh | R01 |
| Dead flat leaf | SSS on a plane or no translucency | R02 |
| Grey, dark blond hair | too few bounces | R18 |
| Steam invisible | pale ground | R14 |
| Look changed after upgrade to 5.x | radius rule (5.2), volumes (5.0), subsurface bounces (5.0) | R04, R16 [S10] |

## 10. Three products
Soap bar: closed rounded solid, marble-like radius, side-back light. Coffee cup: liquid from measured coefficients, foam as geometry, steam on dark ground. Hair brush: 3D curves at macro, one long source, pale bristles need bounces.

## 11. Engines, versions
E1-E6. 5.0: better random walk (less dark), null-scattering volumes, linear curves [S10]. 5.2: new Random Walk radius (old = Legacy), negative anisotropy, Thin Wall [S11]. 5.3: nothing found here for these topics [S12].

## Sources
- [S1] https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/render/shader_nodes/shader/sss.rst
- [S2] https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/render/shader_nodes/shader/principled.rst
- [S3] https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/render/shader_nodes/shader/hair_principled.rst
- [S5] https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/render/materials/components/volume.rst, https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/render/cycles/render_settings/volumes.rst, https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/render/shader_nodes/shader/translucent.rst
- [S8] https://projects.blender.org/blender/blender/raw/branch/blender-v4.5-release/intern/cycles/kernel/closure/bssrdf.h (+ https://projects.blender.org/blender/blender/raw/branch/blender-v4.5-release/intern/cycles/kernel/svm/closure.h)
- [S9] https://projects.blender.org/blender/blender/raw/branch/blender-v5.2-release/intern/cycles/kernel/closure/bssrdf.h and https://projects.blender.org/blender/blender/raw/branch/blender-v5.2-release/intern/cycles/kernel/integrator/subsurface_random_walk.h
- [S10] https://projects.blender.org/blender/blender-developer-docs/raw/branch/main/docs/release_notes/5.0/cycles.md
- [S11] https://projects.blender.org/blender/blender-developer-docs/raw/branch/main/docs/release_notes/5.2/cycles.md, https://projects.blender.org/blender/blender-developer-docs/raw/branch/main/docs/release_notes/5.2/rendering.md
- [S12] https://projects.blender.org/blender/blender-developer-docs/raw/branch/main/docs/release_notes/5.3/index.md
- [S13] https://graphics.stanford.edu/papers/bssrdf/bssrdf.pdf
- [S16] https://media.disneyanimation.com/uploads/production/publication_asset/152/asset/eurographics2016Fur_Smaller.pdf
- [S17] https://projects.blender.org/blender/blender/raw/branch/blender-v4.5-release/intern/cycles/kernel/closure/bsdf_util.h
- [S18] https://projects.blender.org/blender/blender/raw/branch/blender-v4.5-release/intern/cycles/blender/addon/properties.py
- [S19] https://projects.blender.org/blender/blender/raw/branch/blender-v4.5-release/source/blender/nodes/shader/nodes/node_shader_bsdf_principled.cc
- [S20] https://www.sci.utah.edu/~wald/Publications/2014/hair/hair.pdf
- [S21] https://groups.csail.mit.edu/graphics/pubs/wet_materials_egwr99.pdf
- [S26] https://expertphotography.com/food-styling-tricks/
- [S31] https://docs.openmoonray.org/user-reference/how-to-guides/ray-depth/
- [S33] Own notes or measurement, no public link

