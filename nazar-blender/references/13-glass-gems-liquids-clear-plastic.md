# 13 Glass, gems, liquids, clear plastic
Metre scenes, Cycles 4.5 LTS; [5.3] marks what changed. Sources at the end, rules in our research notes (not in the kit). Scripts run in 4.5.10.

## 1. What it is for
| You have | Build it as | Not as |
|---|---|---|
| Bottle, jar, lens, thick block | Closed mesh, true wall, refraction | One skin with thickness faked |
| Cover glass, screen, vitrine | Closed slab, real thickness, camera sees it, shadow rays pass | A hidden cover in a hero view |
| Film, blister, bubble | One face: Transparent + Glossy; [5.3] Thin Wall [S6] | Two faces 0.05 mm apart |
| Cut stone | Flat facets, roughness 0, the cut's real angles | A bevelled block "with sparkle" |
| Glass far away or out of focus | EEVEE or Transparent + Glossy | Full refraction |

## 2. How it works
- The index says how far light bends and how much it mirrors. Straight on, one face mirrors R = ((n-1)/(n+1))^2: glass 4 %, sapphire 8 %, diamond 17 %. At 60 deg glass 9 %, sapphire 13 %.
- Beyond the critical angle, asin(1/n), light inside cannot leave: 41 deg in glass, 34 in sapphire, 24.4 in diamond [S17 S18]. That mirror makes gems bright. A back facet flatter than this is a window.
- Clear glass has no colour of its own to light. You see the ground through it and lamps or cards on its edges [S31].
- In Cycles a ray that has passed glass counts as a transmission ray, and reflections inside glass count as glossy bounces [S8].

## 3. Steps
**Any clear thing**
1. Model at true size, closed, walls with real thickness, all faces outward. A face wound inward swaps glass and air.
2. Index from the table, roughness 0, colour white. Tint by depth with a volume (below).
3. Ground first, then edges: a lit ground no wider than the picture with black beside it (tested: edge 0.11 of the ground; with a panel 10 times as wide the edge is gone), or dark ground and side strips behind.
4. Bounces and caustics from the settings table. Test at 25 % size, crop at 100 %.
5. Mask, focus and clearances measured through the glass, not from the bare model.

**Drink in a bottle.** The drink touches the wall. A gap makes extra mirrors [S30], a pale rim and a drink that looks 15 % too narrow (tested). Two ways:
- *Split walls (exact, one face per change of index [S43]):* three open meshes that share edges. Outer wall and the dry inner wall: glass 1.52. Wet wall, normals pointing into the glass: 1.52 / 1.333 = 1.14 (or pointing into the drink: 0.877). Drink surface: 1.333. The Glass node accepts values below 1 [S41].
- *Overlap (quick):* closed drink, larger than the hollow by a tenth of the wall. Bending is right; the wet wall mirrors about 6 % instead of 0.4 %. Fine for most pictures.
- A drink fills the bottle to its outer edge in the picture while outer / inner radius is under 1.33 (from Snell, T5). Model a rim at the top of the drink: it climbs the wall by 1 to 3 mm [unsourced].

**Drops and condensation.** Beads are caps with a flat contact, not spheres: height = base radius x tan(contact angle / 2); 60 deg gives 0.58, 30 deg gives 0.27. Scatter three sizes, few large, many small, no overlaps, some run down with cleared trails [unsourced]. Instance them, index 1.333, sunk slightly into the wall. Photographers spray half water, half glycerin (index about 1.40, estimate) so beads stay round [S35]. Keep the glass above the drink line dry [unsourced].

**Ice.** Index 1.31: nearly vanishes in water (0.01 % mirror), so show melted edges, cracks as thin inner air sheets, a cloudy core with bubbles, a part above the drink [unsourced]. Overlap it with the drink, not with the glass.

**Lens or screen.** Lens: closed solid with true curves, blackened edge, thin-film coat on each face. Screen: emission picture 0.5 to 1 mm under a cover slab, dark when off; the cover mirrors the room, so give it one shaped card or nothing.

**Cut stone**
1. Build from planes (engine E1), facets flat, each edge used once each way. Round: table 57 %, crown 34.5, pavilion 40.75 deg. Emerald: table 60 %, crown 40-34.5-32, pavilion 53.5-42-37.5 [S19 S24 S42].
2. Trace before lighting: window share under 2 % head-on and at your tilt.
3. Broad soft light round it, dark at the camera (23 deg round the lens), two to five small bright lamps.
4. Seat: real metal, open or bright where the stone shows it.
5. Measure each stone over the whole piece.

**By script (4.5 names)** [S40 S41]
```python
import bpy, math
def clear(name, ior, tint=None, depth=0.05, coat_nm=0):
    """tint = share of light left (r, g, b) after `depth` metres"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    by = lambda t: next(n for n in nt.nodes if n.type == t)      # names change with the interface language
    p, out = by("BSDF_PRINCIPLED"), by("OUTPUT_MATERIAL")
    for k, v in {"Roughness": 0, "IOR": ior, "Transmission Weight": 1,
                 "Thin Film Thickness": coat_nm, "Thin Film IOR": 1.38}.items():
        p.inputs[k].default_value = v
    p.inputs["Base Color"].default_value = (1, 1, 1, 1)
    if tint:
        s = [-math.log(max(t, 1e-3)) / depth for t in tint]; d = max(max(s), 1e-6)
        v = nt.nodes.new("ShaderNodeVolumeAbsorption"); v.inputs["Density"].default_value = d
        v.inputs["Color"].default_value = (*[1 - x / d for x in s], 1)
        nt.links.new(v.outputs["Volume"], out.inputs["Volume"])
    return m
def cover(ob, sc):                  # matt part under the cover gets its light
    ob.visible_shadow = False
    sc.cycles.caustics_refractive = False      # left on, the light counts twice
def stones(sc):
    c = sc.cycles
    c.max_bounces, c.glossy_bounces, c.transmission_bounces = 16, 12, 12
    c.sample_clamp_indirect = 0         # 100 already cuts small strong lamps
```

## 4. Settings
**Index at yellow light, Abbe number** [S17]

| Material | Index | Abbe | Critical angle |
|---|---|---|---|
| Ice / water / ethanol | 1.310 / 1.333 / 1.362 | 53 / 56 / 60 | 50 / 49 / 47 |
| Glycerin | 1.47 | - | 43 |
| Acrylic / PET / polycarbonate | 1.49 / 1.57 / 1.585 | 53 / 28 / 28 | 42 / 40 / 39 |
| Bottle glass / BK7 | 1.523 / 1.517 | 64 / 64 | 41 |
| Lead crystal type (F2) / dense (SF10) | 1.62 / 1.728 | 36 / 28 | 38 / 35 |
| Sapphire, ruby | 1.768 | 72 | 34 |
| Diamond | 2.417 | 55 | 24.4 |

Old gem tables give colour split as "B-G": diamond 0.044, sapphire 0.018 [S18]. That is not the Abbe number.

**Cycles**

| Setting | Value | Why | Cost, limit |
|---|---|---|---|
| Glossy bounces | 12 stones; 4 to 6 bottles | Inner reflections count here | Default 4 loses 13 to 15 % in stones, 2 up to 40 % (tested) |
| Transmission | 12, more with many layers | Each wall crossing is one | Default 12 |
| Total | 16 | Caps both; 24 gives nothing more (tested) | Default 12 |
| Transparent | 8, plus one per film | Shadow rays through films | Black where it runs out |
| Clamp Indirect | 0; else 100 | Default 10 cuts lamps seen through glass: brightest point 158 falls to 32 at 100, 16 at 50, 3 at 10 (tested) | Fireflies |
| Filter Glossy | 1 is safe | Acts only after a rough bounce | 0 only to compare |
| Caustics | Refractive off, with G10 | Saves noise; on together with G10 counts light twice (2.19 against 0.87, tested) | On for a drink's light on the table, then without G10 |
| Roughness | 0 polished; frosted 0.3 up | Under 0.0038 counts as 0 (tested) | Stones: 0.012 changes 1 %, 0.03 5 %, 0.1 a quarter of the picture |
| Coat | 100 nm, 1.38, both faces | 1.4 % (sapphire), 3 % (glass) over two faces | 105 nm leans violet |

**Caustics that matter** (light through a drink on the table): turn Refractive on, lamp of real size, many samples; or mark lamp, caster and receiver for Shadow Caustics. That method takes at most 6 surfaces, smooth normals only, no volumes [S3], so never for facets.

**Dispersion.** 4.5 has none. [5.3] Principled > Transmission: Scale 1, Abbe from the table; it samples one wavelength per path, so more samples [S6 S7].

## 5. Rules with proof
**Tested in Blender 4.5.10:** G01, G02, G03, G04, G05, G06, G08, G09, G10, G11, G12, G13, G14, G15, G16, G17, G18, G20, G22, G23, G24. Not tested: G07 (index values, from tables); G19 (step cut angles, traced outside Blender only); G21 (judging stone by stone).

G01 to G24 in our research notes (not in the kit). The five that change most:
- G01 A cover shifts its content by t (tan a - tan b). Two millimetres of glass at 35 deg: 0.59 mm.
- G03 Glossy bounces, not only Transmission, for stones.
- G05 and G06 Dark at the lens, broad light, few small lamps.
- G09 to G11 A dark part under glass: first light linking, then shadow rays, last caustics.
- G14 No gap between drink and glass.

A cover also pulls its content nearer by t (1 - 1/n), a third of its thickness for glass. In macro, focus through it (tested: 3.38 mm for 10 mm, formula 3.33).

## 6. Lessons from real work
| What went wrong | Evidence | What fixed it |
|---|---|---|
| Stones under a cover black, same stones outside bright | 0.000 against 0.126, linked lamps | Cover out of glossy rays, or in the light set |
| Polished parts under a cover dark, blamed on caustics | 16-20 of 255; 253 with the cover hidden | Same cause as above, or shadow rays |
| "Dark" stones measured, picture was fine | Mask 60 px off at 35 deg | Mask through the glass |
| Black window in every step-cut stone | 13.6 % near black | Seat bright where seen through |
| Grey outlines round black stones | A plate cut through the stones; facets wound inward | Opening under each stone; edge check |
| Bars gone after softening the glass | Roughness 0.012 to 0.028 | Back to 0, grain cleaned in the picture |
| Light tuned on a crop | Flashes fell from 18 % to 6 % on the whole ring | Judge all stones |
| Stones went flat when the camera moved 17 mm | Same light | A new camera is a new light setup |
| Rainbow speckle from a three-lobe fake | Preview | One index |

## 7. Faults
| You see | Cause | Fix |
|---|---|---|
| Black patches deep in a stone | Glossy or total bounces used up | 12 / 16 |
| See the table through the stone | Pavilion too flat for the index | Steeper cut, or the right index |
| Stone white and flat | Full white dome | Dark at the lens, cards |
| Pale ring round a drink | Air gap | Overlap or split |
| Drink looks shrunken | Gap, or wrong normals on the wet wall | Same |
| Dark, dirty shadow under glass | Caustics off, no trick | Shadow rays pass |
| Glass vanishes on white | Nothing dark to mirror | Black cards at both sides |
| Tint same in thin and thick parts | Colour on the surface | Volume absorption |
| Flickering stripes where drink meets wall | Two faces in one place | Overlap or one shared face |
| Mask beside the object | Refraction | G01, G02 |
| Coloured confetti [5.3] | Too few samples for dispersion | More samples, smaller scale |
| Facet edges smeared | Denoiser has no guide there | More samples: at 32 the denoiser took off only 4 to 6 % of the error, 128 raw samples halved it (tested) |

**Three products.** Perfume bottle: split walls, amber tint at 40 mm depth, lit white ground, two black cards. Blister pack: PET as one face of the Transparent and Glossy mix (a single Glass face bends the view, tested), transparent shadow, one long soft strip on the curve. Phone or watch: coated slab, mask through the cover, no lamp in the mirror angle of the flat face.

## 8. Engines, sources, versions
our research notes (not in the kit): E1 stone builder and tracer, E2 coating, E3 index and dispersion, E4 thin pane, E5 slab shift. In 5.3 (newest tag seen: 5.3.1): dispersion, Thin Wall, thin film and roughness anisotropy on the Glass node [S6 S7]. No nested-glass priority was found in the 5.3.0 files we read.

## Sources
- [S3] https://docs.blender.org/manual/en/4.5/render/cycles/object_settings/object_data.html · manual 4.5
- [S6] https://docs.blender.org/manual/en/5.3/render/shader_nodes/shader/principled.html · manual 5.3
- [S7] https://developer.blender.org/docs/release_notes/5.3/cycles/ · release notes 5.3 · CC BY-SA 4.0
- [S8] Blender code https://raw.githubusercontent.com/blender/blender/v4.5.0/intern/cycles/kernel/integrator/path_state.h · Apache-2.0
- [S17] https://github.com/polyanskiy/refractiveindex.info-database · CC0 1.0
- [S18] https://www.folds.net/diamond_design/index.html · M. Tolkowsky, Diamond Design, 1919, edited web text
- [S19] https://www.gia.edu/doc/A-Foundation-for-Grading-the-Overall-Cut-Quality-of-Round-Brilliant-Cut-Diamonds-v2.pdf · Moses et al., Gems & Gemology 40(3), 2004
- [S24] https://patents.google.com/patent/US11478052B1/en · Emerald-cut diamond method (patent, read for numbers only)
- [S30] https://help.autodesk.com/cloudhelp/ENU/AR-Core/files/ac-shading/ac-surface-shaders/ac-standard-surface/ac-transmission/arnold_user_guide_ac_transmission_ac_nested_dielectrics_html.html · Autodesk Arnold
- [S31] https://sekonic.com/classroom/whiteline-and-blackline-lighting/ · Glenn Rand
- [S35] https://www.slrlounge.com/15-rules-for-an-eye-catching-cocktail-photoshoot/ · SLR Lounge
- [S40] https://docs.blender.org/api/4.5/bpy.types.Object.html and https://docs.blender.org/api/4.5/bpy.types.ViewLayer.html · API 4.5
- [S41] Blender code https://raw.githubusercontent.com/blender/blender/v4.5.0/source/blender/nodes/shader/nodes/node_shader_bsdf_glass.cc , https://raw.githubusercontent.com/blender/blender/v4.5.0/source/blender/nodes/shader/nodes/node_shader_bsdf_principled.cc · GPL-2.0-or-later, read only
- [S42] https://www.igi.org/assets/pdf/cut-grading/igi-fancy-shape-cut-guidelines.pdf · IGI, file dated 19 Mar 2026, pages 8-9
- [S43] https://mitsuba.readthedocs.io/en/v3.9.1/src/generated/plugins_bsdfs.html · Mitsuba 3.9.1 manual, BSDF chapter

