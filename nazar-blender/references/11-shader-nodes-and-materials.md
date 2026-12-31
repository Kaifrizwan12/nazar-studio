# 11 · Shader nodes and materials (4.5 LTS)

`[Sn]` = the list at the end. `[unsourced]` may not become a rule. Scripts are run in 4.5.10. Metals, glass, leather etc. have their own chapters (12-15).

## 1. What for
Start every solid surface with **Principled BSDF** (based on OpenPBR [S3]). Use Emission for screens and flat colour proofs, Glass/Volume nodes for clear bulk (ch.13), OSL only when no node does it (CPU or OptiX only [S40]).

## 2. How it works
Layers, outside in [S3, S18]: Alpha, Sheen, Coat, Emission, then the base: Metal, Transmission, Specular over Subsurface/Diffuse. Each takes energy from what is below [S35]. Internal GGX alpha = roughness squared [S18], so roughness steps matter most at the low end [unsourced].

## 3. Steps
1. Decide metal or not. 2. Base colour from a table (below). 3. IOR. 4. Roughness from a photo of the real thing. 5. Extra layers only if the object has them. 6. Relief: geometry, displacement, bump (R07). 7. Variation masks, weak. 8. Judge on the test object, then in the shot.

### Script (run; https://docs.blender.org/api/4.5/bpy.types.ShaderNodeBsdfPrincipled.html)
```python
import bpy
def lin(c):
    return tuple(v/12.92 if v <= 0.04045 else ((v+0.055)/1.055)**2.4 for v in c)

def material(name, **inputs):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")   # names follow the interface language
    for key, value in inputs.items():
        p.inputs[key.replace("_", " ")].default_value = value
    return m
# material("abs_red", Base_Color=(*lin((0.7, 0.05, 0.05)), 1), Roughness=0.35, IOR=1.5)
```
### Script: library group (run; https://docs.blender.org/api/4.5/bpy.types.NodeTreeInterface.html)
```python
g = bpy.data.node_groups.new("LIB_dust", "ShaderNodeTree")
g.interface.new_socket("Amount", in_out="INPUT", socket_type="NodeSocketFloat")
g.interface.new_socket("Mask", in_out="OUTPUT", socket_type="NodeSocketFloat")
g.asset_mark()
```

## 4. Settings
### Principled inputs (source ranges [S17]; meaning [S3])
| Input | Default | Range | Use |
|---|---|---|---|
| Base Color | 0.8 | colour, linear | 0.8 is brighter than most things: always set |
| Metallic | 0 | 0-1 | 0 or 1 |
| Roughness | 0.5 | 0-1 | microfacet width |
| IOR | 1.5 | 1-1000 | sets reflection strength of non-metals |
| Alpha | 1 | 0-1 | cut-outs |
| Diffuse Roughness | 0 | 0-1 | Oren-Nayar, chalky surfaces; Cycles only |
| Subsurface Weight / Radius / Scale | 0 / (1, 0.2, 0.1) / 0.05 m | 0-1 / 0-100 / 0-10 | set Scale (R18) |
| Subsurface IOR / Anisotropy | 1.4 / 0 | 1.01-3.8 / 0-1 | Random Walk; needs closed mesh |
| Specular IOR Level | 0.5 | 0-1 | 0.5 = neutral, 0 none, 1 double |
| Specular Tint | white | colour | metals: edge colour (F82); leave white for non-metals |
| Anisotropic / Rotation | 0 / 0 | 0-1 | brushed; needs Tangent. The manual mentions negative values, the 4.5 source clamps at 0 |
| Transmission Weight | 0 | 0-1 | glass, liquid |
| Coat Weight / Roughness / IOR / Tint | 0 / 0.03 / 1.5 / white | IOR 1-4 | lacquer, varnish; tint = absorption |
| Sheen Weight / Roughness / Tint | 0 / 0.5 / white | 0-1 | fibres; dust |
| Emission Color / Strength | white / 0 | 0-1e6 | 1.0 reproduces the colour [S3] (tested under Standard view) |
| Thin Film Thickness / IOR | 0 / 1.33 | nm | interference colours; OpenPBR writes micrometres [S35] |

Blender is not all of OpenPBR: coat IOR default 1.5 vs 1.6, no coat darkening input [S17, S35].

### True values (linear base colour [S37], CC0)
| Metal | RGB | Non-metal | RGB |
|---|---|---|---|
| Aluminium | .916 .923 .924 | Office paper | .794 .834 .884 |
| Silver | .991 .985 .974 | Cardboard | .351 .208 .110 |
| Gold | 1.059 .773 .307 | Snow | .85 |
| Brass | .910 .778 .423 | Grey card | .18 |
| Copper | .932 .623 .522 | Black toner | .05 |
| Stainless | .669 .639 .598 | Tyre rubber | .023 |
| Chromium | .654 .685 .701 | Charcoal | .02 |
| Titanium | .441 .400 .361 | Porcelain | .745 .745 .723 |

IOR [S37]: water 1.333, ice 1.31, soda-lime glass 1.52, acrylic 1.49, PP 1.49, PET 1.575, PC 1.585, diamond 2.417, sapphire 1.768.
Roughness in that database is coarse (0, 0.3, 0.5...): take roughness from your reference, not from it.

### Procedural noise
| Node | Gives | Note |
|---|---|---|
| Noise (fBM) | cloudy variation | Detail 0-15, octaves = Detail+1; fraction blends [S21]. Normalize off: range up to ±(Detail+1) [S7] |
| Noise multifractal / ridged / hetero | uneven, creased | [S7] |
| Voronoi | cells, grain, pores, flakes | [S42] |
| Coordinates | Object (true size, scale applied), UV, Generated (stretched) [S41] | |
| Masks | Pointiness (vertex curvature, Cycles) and AO node for edge wear and crevice dirt [S13] | Pointiness needs vertex density |

Against the computer look (craft, [unsourced], see hunches): two or more scales; drive roughness before colour; put wear where hands and supports touch; break a noise mask with a second noise; keep amplitude barely visible at final size.

### Bump, normal, displacement
| | Changes | Input | Units |
|---|---|---|---|
| Bump | shading normal from 3 height samples [S4] | height (grey) | Distance x Height, scene units [S19, S20] |
| Normal Map | shading normal from RGB [S5] | Non-Color RGB | Strength |
| Displacement | real vertices (method must be set) [S2] | height | (Height - Midlevel) x Scale [S19]; default 0.5 / 0.01 in 4.5 [S6, S17b] |

Order [S4 Normal input]: Normal Map, into Bump.Normal, into Principled.Normal (large baked first, fine procedural last). Coat has its own normal: leave it smooth over a grainy base [S3]. Displacement goes to Material Output; bump below it for the finest scale; drop bump once the mesh resolves it [S2].
Bump Filter Width: 0.1 px; raise for a soft step on hard-edged masks [S4, S29].

### Test object and light [unsourced method]
Sphere 50 mm, a flat plate, one sharp and one bevelled edge; 18 % grey floor; one large soft lamp at 45 degrees plus a dim even world; view Standard for value checks, the job's view for looks. Change one input per render. A liked version is kept and rendered beside the new one.

## 5. Rules with proof
**Tested in Blender 4.5.10:** R03, R07, R08, R09, R10, R15, R16, R18, R19, R20, R23, R24. Not tested: R01 (colour table); R02 (fix brightness by light); R17 (weights 0 or 1); R21 (assert links); R22 (map beside a photo).


## 6. Lessons from real work
| Seen | Fix |
|---|---|
| Parts dimmed inside materials vanished when light changed | R02 |
| A liked material redrawn twice, natural detail lost | First put the last liked version under the new light |
| A comment swallowed a link; material rendered white | R21 |
| Dark surface: more colour grain did nothing; its grain is reflection | Drive roughness/normal on dark non-metals; measure in the final frame (one object: hunch) |
| Flat metal under even light read as plastic | Fix what it mirrors (ch.12, ch.16) |

## 7. Faults
| You see | Cause | Fix |
|---|---|---|
| Pink surface | image file missing | relink [unsourced] |
| Looks like plastic metal | base colour typed by eye, roughness flat | table; variation |
| Pattern stretched | Generated coords or unapplied scale | R16 |
| Speckle that shimmers in motion | noise finer than a pixel | R15 |
| No displacement, only shading | method left at Bump Only (tested: outline does not move) | R08 |
| Black terminator patches with bump | strong bump | Bump Map Correction on [S16]; lower Distance or use displacement [S2] |
| Skin/wax glows through | SSS scale | R18 |
| Holes in SSS | open or overlapping mesh | close it [S3] |
| AO/Bevel node wrong | shadow-caustic setup or OSL on OptiX [S13] | turn off |

## 8. Versions, engines, sources
| Version | Change that matters |
|---|---|
| 4.0 | Principled rebuilt: sheen on top, coat above emission, multiscatter default [S28] |
| 4.5 | Bump Filter Width; better bump terminator [S29] |
| 5.0 | Thin film on metals; more accurate SSS; with displacement the Normal Map uses the undisplaced normal; volumes unbiased [S30] |
| 5.1 | Normal Map OpenGL/DirectX switch and displaced/undisplaced option; Raycast node [S31] |
| 5.2 LTS | Principled "Thin Wall"; SSS anisotropy -1..1, radius rescaled (old files switch to Random Walk Legacy); texture cache [S32] |
| 5.3 | Dispersion; anisotropic roughness for transmission [S33] |

In 4.5, pick a glTF/Unreal-style green channel by hand (invert G) [unsourced]. Manual covered: Materials, Shader Nodes, Shader Editor, Texture Nodes (legacy texture nodes not researched: gaps.md).

**Examples**: injection-moulded appliance (IOR 1.5, roughness from reference, fine Voronoi bump); varnished carton (paper base + Coat on a spot-UV mask); oiled wood table (image base, coat low); phone screen (R24).

## Sources
- [S2] https://docs.blender.org/manual/en/4.5/render/materials/components/displacement.html
- [S3] https://docs.blender.org/manual/en/4.5/render/shader_nodes/shader/principled.html
- [S4] https://docs.blender.org/manual/en/4.5/render/shader_nodes/vector/bump.html
- [S5] https://docs.blender.org/manual/en/4.5/render/shader_nodes/vector/normal_map.html
- [S6] https://docs.blender.org/manual/en/4.5/render/shader_nodes/vector/displacement.html
- [S7] https://docs.blender.org/manual/en/4.5/render/shader_nodes/textures/noise.html
- [S13] https://docs.blender.org/manual/en/4.5/render/shader_nodes/input/ao.html, https://docs.blender.org/manual/en/4.5/render/shader_nodes/input/bevel.html, https://docs.blender.org/manual/en/4.5/render/shader_nodes/input/geometry.html
- [S16] https://docs.blender.org/manual/en/4.5/render/cycles/material_settings.html
- [S17] https://raw.githubusercontent.com/blender/blender/v4.5.0/source/blender/nodes/shader/nodes/node_shader_bsdf_principled.cc ; https://raw.githubusercontent.com/blender/blender/v4.5.0/source/blender/nodes/shader/nodes/node_shader_displacement.cc
- [S17b] https://raw.githubusercontent.com/blender/blender/v4.5.0/source/blender/nodes/shader/nodes/node_shader_bsdf_principled.cc ; https://raw.githubusercontent.com/blender/blender/v4.5.0/source/blender/nodes/shader/nodes/node_shader_displacement.cc
- [S18] https://raw.githubusercontent.com/blender/blender/v4.5.0/intern/cycles/kernel/svm/closure.h
- [S19] https://raw.githubusercontent.com/blender/blender/v4.5.0/intern/cycles/kernel/svm/bump.h, https://raw.githubusercontent.com/blender/blender/v4.5.0/intern/cycles/kernel/svm/displace.h
- [S20] https://raw.githubusercontent.com/blender/blender/v4.5.0/source/blender/nodes/shader/nodes/node_shader_bump.cc
- [S21] https://raw.githubusercontent.com/blender/blender/v4.5.0/intern/cycles/kernel/svm/fractal_noise.h ; https://raw.githubusercontent.com/blender/blender/v4.5.0/source/blender/nodes/shader/nodes/node_shader_tex_noise.cc
- [S28] https://developer.blender.org/docs/release_notes/4.0/shading/
- [S29] https://developer.blender.org/docs/release_notes/4.5/cycles/
- [S30] https://developer.blender.org/docs/release_notes/5.0/cycles/ ; https://developer.blender.org/docs/release_notes/5.0/modeling/ (18 Nov 2025)
- [S31] https://developer.blender.org/docs/release_notes/5.1/rendering/ and cycles/ (17 Mar 2026)
- [S32] https://developer.blender.org/docs/release_notes/5.2/cycles/ and rendering/ (14 Jul 2026)
- [S33] https://developer.blender.org/docs/release_notes/5.3/cycles/ ; https://developer.blender.org/docs/release_notes/5.3/sculpt/ (10 Nov 2026)
- [S35] https://github.com/AcademySoftwareFoundation/OpenPBR/blob/main/index.html v1.1.2, 2026-10-28
- [S37] https://api.physicallybased.info/v2/materials (A. Palmqvist), updated 2026-12-21
- [S40] https://docs.blender.org/manual/en/4.5/render/shader_nodes/osl.html
- [S41] https://docs.blender.org/manual/en/4.5/render/shader_nodes/input/texture_coordinate.html
- [S42] https://docs.blender.org/manual/en/4.5/render/shader_nodes/textures/voronoi.html

