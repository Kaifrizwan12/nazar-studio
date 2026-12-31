# 14 · Leather, cloth, paper, board, lacquer, wood, stone, ceramic, plastic, rubber
Blender 4.5 LTS; 5.x differences marked. [Sn] = the list at the end. [unsourced] is advice, never a rule.

## 1. What for, and when not
Solid, non-metal surfaces seen close: real size, real relief, the right highlight. Metals: chapter 12. Glass, clear plastic, liquids: 13. Skin, food, wax, hair: 15. Cloth that must drape or blow: 25 (physics). A background seen small: a flat material with no relief.

## 2. How it works
- A non-metal shows two things: body colour (diffuse, under any coat) and a neutral mirror layer of about 4 % head-on, rising at grazing angles (R12) [S21a].
- Where a lamp is mirrored, relief shows 2.6 (pale) to 4.4 times (black) more than the same grain in the colour, so the darker the part, the more its texture must live in roughness and normal (R10, tested).
- Relief has three tools: geometry or true displacement (changes outline and shadow), bump, normal map (only turn the shading) (R03).
- Scale decides the tool. Work in real units. px per mm = picture width in px / width of view in mm. A feature under about 2 px is roughness, not relief (tested). Bump is enough for gentle relief; steep relief under a low lamp needs geometry (R03).

## 3. Steps
1. Measure the object: thickness, feature pitch, relief depth. Write px per mm.
2. Model the edges first: thickness, edge round, seam, parting line.
3. Base material: colour, roughness, then coat or sheen (table 4).
4. Relief: geometry for what breaks the outline; maps for the rest.
5. Check every map flat (R08), then on the part.
6. Bent parts: compute strain before posing (R01, R02).
7. Light: one low source across the grain; for polished parts, a card in the mirror direction (R09, R11).
8. 100 % crop beside a photo of the real material.

Script patterns (written here, property names checked in the 4.5 API or source [S54a]; run in 4.5.10):
```python
import bpy
m = bpy.data.materials.new("surf"); m.use_nodes = True
nt = m.node_tree; by = lambda t: next(n for n in nt.nodes if n.type == t); b = by("BSDF_PRINCIPLED")
b.inputs["Roughness"].default_value = 0.45
b.inputs["Coat Weight"].default_value = 1.0      # film finishes only
b.inputs["Coat IOR"].default_value = 1.5
tex = nt.nodes.new("ShaderNodeTexImage")
tex.image = bpy.data.images.load("//height.png")
tex.image.colorspace_settings.name = "Non-Color"
tex.interpolation = "Cubic"
bump = nt.nodes.new("ShaderNodeBump")
bump.inputs["Distance"].default_value = 0.0002   # real depth in metres
nt.links.new(tex.outputs["Color"], bump.inputs["Height"])
nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
assert b.inputs["Normal"].is_linked
```
True displacement (4.5):
```python
m.displacement_method = "DISPLACEMENT"            # or "BOTH"
d = nt.nodes.new("ShaderNodeDisplacement")
d.inputs["Midlevel"].default_value = 0.5
d.inputs["Scale"].default_value = 0.0002
nt.links.new(tex.outputs["Color"], d.inputs["Height"])
nt.links.new(d.outputs["Displacement"], by("OUTPUT_MATERIAL").inputs["Displacement"])
sc = bpy.context.scene; sc.cycles.feature_set = "EXPERIMENTAL"
obj.cycles.use_adaptive_subdivision = True        # needs a Subdivision modifier on obj
sc.cycles.dicing_rate = 1.0                       # micropolygon size in px
# 5.0+: no feature set; use modifier.use_adaptive_subdivision, adaptive_space, adaptive_pixel_size
```

## 4. Settings and true sizes
### 4a Render settings
| Setting | Value | Why / cost | Stops at |
|---|---|---|---|
| Displacement method | Bump for fine grain; Displacement for outline relief; Both for two scales | bump is cheapest [S6a, S7a] | very fine dicing: drop the bump [S6a] |
| Adaptive subdivision | 4.5: Experimental on [S1a]; 5.0+: normal [S4a] | memory grows as pixel size shrinks [S2a] | instances in pixel space [S5a] |
| Dicing rate | 1 px default; 2 px for tests; max subdivisions 12 [S54a] | tested on a 500 px picture: 2 px 257 MB, 1 px 356 MB, 0.5 px 648 MB; 1 px is within 5 % of 0.5, 2 px 16 % off | off-screen scale also costs memory [S2a] |
| Height map | 16/32 bit, Cubic (R05) | no stair steps [S6a, S11a] | colour maps: 8 bit is fine |
| Normal map | Non-Color, green up (R06) | [S12a, S13a] | 5.0+ uses the undisplaced base with displacement (R07) |
| Ray visibility of a lamp, Glossy off | removes its mirror image from a part [S15a] | not physical | hunch H1 |

### 4b Surfaces
| Surface | True size | Shading | Watch for |
|---|---|---|---|
| Leather, grain side | density about 1.0 g/cm3 [S17a]; pores are slits in rows or clusters, not round dots [S17a] | coat 1.5 if finished (R13); sheen 0 | pore size in mm not found: measure a scaled photo |
| Suede, velvet | fibres | sheen on, no coat (R14) | [S14a, S21a] |
| Thread and seam | pitch 25.4/spi: fine 2.8-3.6 mm, heavy 4-6 mm; thread 0.6-1.0 mm (R18) [S30a, S31a] | thread is its own material with twist | stitches are tubes dipping into holes, not paint [unsourced] |
| Woven cloth | poplin 92-132 x 64-92 threads/inch (0.2-0.4 mm); denim about 70 x 43 (0.36 x 0.59 mm) (R25) [S47a] | yarn highlights run along the yarn; sheen for fuzz | twill slant flips on the back [S48a] |
| Paper, card, board | caliper from sheet: 300 g solid board 395 um, 350 g 465 um [S26a]; cotton 300 g about 0.5 mm, 640 g 1.3-1.5 mm [S35a] | roughness high; coat only if varnished | R15, R16 |
| Crease (converting) | groove = 1.5 x caliper + rule width; depth = caliper [S25a] | radius about one caliper [unsourced] | one source only |
| Letterpress | impression 0.2-0.6 mm on thick cotton (one printer); 0.6 mm (a blog) [S35a, S55a] | real geometry: a deboss catches a shadow wall | thin coated stock cannot take depth [unsourced] |
| Foil | metal film is nanometres to microns; what you see is the pressed die [S56a] | metal shader on the pressed floor | hunch H4 |
| Lacquer, varnish | nitrocellulose piano build up to 0.18 mm [S29a] | coat; orange peel 0.5-10 mm waves (R19) [S27a, S28a] | a mirror-flat large panel reads as plastic film |
| Wood | rings are cylinders; face cut sets figure (R24) [S43a, S44a]; pores show as fine grooves, darker when stained [S44a] | film finish = coat; oiled = no coat | end grain darker and rougher [unsourced] |
| Stone | finish changes lightness, most on dark stone [S49a] | polished: low roughness, which is also darker off the mirror angle (tested on black: 0.038 at roughness 0.05, 0.084 at 0.6); honed: matt, even; sawn/flamed: true relief | veins run through the block, so they wrap edges [unsourced] |
| Glazed ceramic | glaze on a stoneware mug about 0.5 mm [S50a]; thins at edges, pools in hollows [S50a] | coat or low roughness; foot ring bare and matt [S50a] | porcelain glaze is thinner [S50a] |
| Moulded plastic | draft 1-2 deg, textured 3 deg+ (R22) [S41a, S42a] | IOR: PMMA 1.49, PET 1.575, PC 1.60 [S51a] | parting line, gate mark, ejector marks |
| Soft-touch | 0.6-3 gloss units at 60 deg (R23) [S45a, S46a] | roughness 0.6-0.8, weak specular [unsourced] | black goes grey under a big front source |
| Rubber | as moulded plastic: parting line, slight flash [S42a] | roughness 0.5-0.8 [unsourced] | no IOR source found |

### 4c Bending (belts, straps, handles, ribbons, cards, cables)
- Strain t/(2R_in + t). 3 mm part, inner radius 10 mm: 13 %. 2.4 mm at 5 mm: 19 %.
- One dry vegetable-tanned cowhide: stiffness about 94-100 MPa, grain cracked at 4 % strain along the back and 11 % across [S17a]. Heavy leathers in the standard test range from 6 % to over 40 % [S16a].
- Hanging shape: G = (L/Lgb)^3 (R17, E3) [S18a].
| Need | Method |
|---|---|
| Still picture, one plane, known supports | planar rod solver (E3) then sweep the section along the curve |
| Twist, loops, self-contact | 3D rod or cloth simulation, chapter 25 |
| Card or page curl | arc about an axis along the grain (R16) [S22a] |
| Fold | crease line plus two stiff flats; never one smooth bend |

## 5. Rules with proof
**Tested in Blender 4.5.10:** R01, R03, R04, R05, R06, R08, R09, R10, R12, R13, R14, R17, R20, R24. Not tested: R02 (10 % strain limit); R07 (5.x normal map change); R15 (board thickness); R16 (paper curl); R18 (stitch pitch); R19 (orange peel size); R21 (licences); R22 (mould draft); R23 (soft-touch gloss); R25 (yarn pitch).

 For this chapter: R01-R10, R12-R25. Strongest: R01 (strain), R03 (bump changes no outline), R04 (adaptive version), R09 (low light reads rougher [S19a, S20a]), R13, R15, R18, R24.

## 6. Lessons from real work (one project; generic wording) [S40a]
| Went wrong | Evidence | Fix |
|---|---|---|
| A texture map stayed inverted for days: grooves bright | only judged in near-black light | view flat beside a photo first (R08) |
| Dark part's grain barely changed when colour grain was doubled | contrast moved 0.86 to 0.77 | drive roughness/normal (R10) |
| Close leather glittered like rubber | one front lamp carried all sparkle (light pass) | front lamp colour only, shine from side strips (H1) |
| Folds looked illogical | 2.4 mm leather bent at 5 mm on many parts | strain check before posing (R01) |
| A strap drawn or bent by hand looked like a toy | owner-level rejection | solved bending strip (R17) |
| Dotted line in lacquer grooves | mesh grid crossed the grooves | shear mesh along the ridges (R20) |
| Mirrored texture seam drew a dotted line in leather | seen only at 100 % | no mirrored fold on a visible part; ease edges |
| Punched holes read as discs | flat colour inside | a hole shows a dark near wall, a lit far wall, a sliver of ground (H2) |
| A material factor hid a part when light changed | several dimmed inside materials | materials hold true values; correct in light |
| Word printed on a sheet looked flat | cut through a thick sheet it read real | make the form, not ink with bump |

## 7. Faults
| You see | Cause | Fix |
|---|---|---|
| Plastic-looking leather | one even roughness, no coat break-up | roughness map with the grain; coat on top |
| Sparkle, rubbery glitter | small lamp near the lens axis on low roughness | move shine to the side; read light passes |
| No grain on black | relief only in colour; big soft front light | R10; lower a source (R09) |
| Stair steps on waves | 8-bit map, Linear/Closest, coarse dicing | R05; smaller dicing rate |
| Flat outline on knurl or weave | bump only | displacement or geometry (R03) |
| Grooves look like ridges | sign or green channel | R06, R08 |
| Normal map changed after upgrade | 5.0+ base change | R07, Base option in 5.1 [S12a] |
| Repeating blotches | tiled non-seamless map | one tile along the grain, or hex tiling (E6) |
| Pack edges look like a brick | no caliper, no crease, sharp cube | R15, edge round, crease |
| Wood looks like a sticker | same face texture on every side | R24 |
| Cloth moire in render | weave pitch under 2 px | replace with anisotropic roughness (tested: 1.5 px makes moire, 2 px an even tone) |

## 8. Engines and sources; versions
Engines: E1 map check, E2 bump formula (Apache-2.0), E3 elastica, E4 Fresnel, E5 normals to height, E6 hex tiling (MIT), E7 strain.
Libraries: ambientCG, Poly Haven (CC0, R21).
Versions: newest release found 5.3 [S53a]. 5.0: adaptive subdivision standard, object-space option, normal map uses undisplaced base [S4a]. 5.1: Normal Map "Base" and DirectX option [S12a]. 5.2: texture cache cuts texture memory [S52a]. 5.3: dispersion and glass anisotropy (not for this chapter) [S53a]. 4.5 bump gained Filter Width, default 0.1 px [S3a, S8a].
Three products: a bag (grain R09, seam R18, strap bend R01, edge paint coat R13); a carton (caliper R15, crease, curl R16, soft-touch R23, deboss); a chair (wood cut R24, lacquer R13/R19, woven seat R25).

# 14 · Supplement only: light through, and wet, for surfaces (main chapter: leather_paper/chapter_14.md)
[Sn] the list at the end of soft_materials. Sizes, grain, bending, coats and prints are in the main chapter.

## What it adds
Thin or pale non-metals also let light in: paper, card edges, lamp fabric, porcelain, marble, pale plastic, rubber. And any of them can be wet.

## Light through
| Surface | Use | Values |
|---|---|---|
| Paper, label, shade, thin cloth seen back-lit | Translucent mix (4.5-5.1); Thin Wall (5.2+) [S11b] | share by eye against a photo [unsourced] |
| Marble, pale stone | Random Walk, closed solid [S1b] | 4.5: 5.7 4.8 4.2 mm, colour .83 .79 .75 [S13b, E1] |
| Porcelain, pale or natural plastic, silicone | Random Walk, short radius | no measurement found [unsourced] |
| Dark or filled materials, leather, wood | none | |
Set it under the final light (R09). Check at the thinnest edge; if nothing changes there, turn it off and save noise.

```python
# not run; 4.5 socket names
p = bpy.data.materials["stone"].node_tree.nodes["Principled BSDF"]
p.subsurface_method = "RANDOM_WALK"
p.inputs["Subsurface Weight"].default_value = 1.0
p.inputs["Subsurface Radius"].default_value = (5.7, 4.8, 4.2)
p.inputs["Subsurface Scale"].default_value = 0.001
```

## Wet
| State | Do | Source |
|---|---|---|
| Damp porous (stone, clay, suede, unsealed wood, cloth) | darker, more saturated base; little shine | [S21b, S22b] |
| Film or puddle | add coat IOR 1.33, roughness near 0.03, over the darkened base | R07; T2 |
| Wet paper or cloth back-lit | more translucent | R08 |
| Sealed or glossy (lacquer, glass, waterproof) | base unchanged; drops as geometry | [unsourced] |

## Faults
| You see | Cause | Fix |
|---|---|---|
| Wet looks like varnish | coat only | darken base too (R07) |
| Wet looks like a stain | darkened only | add film |
| Stone looks like painted resin | no veins through, or scattering far too long | R06 |

## Lessons
None from our own work on these two subjects.

## Sources
- [S1a] https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/render/cycles/object_settings/adaptive_subdiv.rst
- [S2a] https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/render/cycles/render_settings/subdivision.rst
- [S3a] https://projects.blender.org/blender/blender-developer-docs/raw/branch/main/docs/release_notes/4.5/cycles.md
- [S4a] https://projects.blender.org/blender/blender-developer-docs/raw/branch/main/docs/release_notes/5.0/cycles.md
- [S5a] https://projects.blender.org/blender/blender-manual/raw/branch/blender-v5.0-release/manual/modeling/modifiers/generate/subdivision_surface.rst
- [S6a] https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/render/materials/components/displacement.rst
- [S7a] https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/render/cycles/material_settings.rst
- [S8a] https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/render/shader_nodes/vector/bump.rst
- [S11a] https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/render/shader_nodes/textures/image.rst
- [S12a] https://projects.blender.org/blender/blender-manual/raw/branch/blender-v5.1-release/manual/render/shader_nodes/displacement/normal_map.rst
- [S13a] https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/render/shader_nodes/vector/normal_map.rst
- [S14a] https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/render/shader_nodes/shader/principled.rst
- [S15a] https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/render/cycles/object_settings/object_data.rst
- [S16a] https://cdn.standards.iteh.ai/samples/31149/87ce848aadc647548832ce3202e6b19d/ISO-3378-2002.pdf
- [S17a] https://pubs-en.cstam.org.cn/data/article/amss/preview/pdf/gtlxxb-e200901004.pdf
- [S18a] https://elan.inrialpes.fr/people/vromerog/pdf/romero2021b.pdf
- [S19a] https://pmc.ncbi.nlm.nih.gov/articles/PMC2761220/
- [S20a] https://www.bmva-archive.org.uk/bmvc/1994/bmvc-94-044.pdf
- [S21a] https://google.github.io/filament/Filament.md.html
- [S22a] https://cool.culturalheritage.org/don/dt/dt0931.html
- [S25a] https://cito.de/en/IT/boxline/rillzurichtungen/cito-abakus_online/karton
- [S26a] https://www.holmen.com/en/board-and-paper/products/paperboard/invercote/invercote-g/
- [S27a] https://patents.google.com/patent/EP0596017A4/en
- [S28a] https://www.worldoftest.com/orange-peel-meter-wave-scan/
- [S29a] https://www.mohawk-finishing.com/mhk_cds/product_pds/m610-130x%20piano%20lacquer.pdf
- [S30a] https://cdn.shopify.com/s/files/1/0577/8253/4343/files/Hand_Sttiching_Chisel_Needle_Guide.pdf
- [S31a] https://weaverleathersupply.com/pages/hand-sewing-leather
- [S35a] https://www.elegantepress.com/blog/all-you-need-to-know-about-card-stock-paper-weight-and-thickness/
- [S40a] Own notes or measurement, no public link
- [S41a] https://www.protolabs.com/resources/design-tips/improving-part-moldability-with-draft/
- [S42a] https://www.fictiv.com/articles/draft-angle-injection-molding
- [S43a] https://www.cedengineering.com/userfiles/S02-021%20-%20Wood%20as%20An%20Engineering%20Material%20-%20Structure%20and%20Function%20of%20Wood%20-%20US.pdf
- [S44a] https://arxiv.org/pdf/1511.04224
- [S45a] https://industrial.sherwin-williams.com/emeai/gb/en/industrial-wood/media-center/news/velvet-shield.html
- [S46a] http://www.lamberti.com/dam/jcr:7d364983-81a4-444f-a1d2-ddc64eb6fcdc/Luxury%20packaging%202024.pdf
- [S47a] https://mytextilenotes.blogspot.com/2009/12/count-construction-and-width-of-common.html and https://mytextilenotes.blogspot.com/2009/04/finished-properties-of-some-common.html
- [S48a] https://en.wikipedia.org/wiki/Twill
- [S49a] https://minerva.usc.gal/bitstreams/8505506c-f03e-4a24-9257-11bf408e5725/download
- [S50a] https://digitalfire.com/glossary/glaze+thickness
- [S51a] https://en.wikipedia.org/wiki/List_of_refractive_indices
- [S52a] https://projects.blender.org/blender/blender-developer-docs/raw/branch/main/docs/release_notes/5.2/cycles.md
- [S53a] https://projects.blender.org/blender/blender-developer-docs/raw/branch/main/docs/release_notes/5.3/cycles.md
- [S54a] https://docs.blender.org/api/4.5/ and blender-v4.5-release source (https://raw.githubusercontent.com/blender/blender/blender-v4.5-release/source/blender/makesrna/intern/rna_material.cc , https://raw.githubusercontent.com/blender/blender/blender-v4.5-release/source/blender/makesrna/intern/rna_object.cc , https://raw.githubusercontent.com/blender/blender/blender-v4.5-release/source/blender/nodes/shader/nodes/node_shader_bsdf_principled.cc , https://raw.githubusercontent.com/blender/blender/blender-v4.5-release/intern/cycles/blender/addon/properties.py); https://raw.githubusercontent.com/blender/blender/blender-v5.0-release/source/blender/makesrna/intern/rna_modifier.cc
- [S55a] https://www.printpeppermint.com/guides/file-setup/letterpress-file-setup
- [S56a] US stamping foil patents (search results)
- [S1b] https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/render/shader_nodes/shader/sss.rst
- [S11b] https://projects.blender.org/blender/blender-developer-docs/raw/branch/main/docs/release_notes/5.2/cycles.md, https://projects.blender.org/blender/blender-developer-docs/raw/branch/main/docs/release_notes/5.2/rendering.md
- [S13b] https://graphics.stanford.edu/papers/bssrdf/bssrdf.pdf
- [S21b] https://groups.csail.mit.edu/graphics/pubs/wet_materials_egwr99.pdf
- [S22b] https://arxiv.org/pdf/2401.15628

