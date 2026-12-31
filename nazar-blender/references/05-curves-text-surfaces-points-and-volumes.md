# 05 Curves, text, surfaces, points, volumes
Checked on 4.5 LTS (source tag 4.5.9) and the newest release 5.3.1 (Dec 2026). Script parts: run in 4.5.10.

## 1. Which type for what
| Need | Use | Not |
|---|---|---|
| Logo, letters, die-cut sheet | 2D Bézier curve, filled, extruded | image trace on a plane |
| Tube, cable, strap edge, wire, seal | path curve + round or custom section | hand-extruded mesh |
| Exact arc or circle for a machine part | mesh from the formula, or NURBS (exact) [S03] | Bézier circle: only an approximation [S03] |
| Smooth car-like panel | subdivision mesh; NURBS surface only for simple patches, because points come and go in whole rows [S06] | |
| Quick melted or merged blobs (cream, wax) | metaballs, then convert to mesh [S07] | anything with an edge |
| Scan points, grains, bubbles | point cloud [S08] | one object per grain |
| Fog, steam, smoke | volume object or a box with a volume shader [S09] | flat smoke card, unless far away |

## 2. How it works
- A curve is few control points; Blender computes points between each pair (`resolution_u`), then a section is swept. **Render U = 0 means "use the preview value"** [S02].
- **2D or 3D matters.** Only 2D closed splines fill. 3D ones never do, even when flat [S01][S02].
- **Round bevel:** a tube has 2 x bevel resolution + 4 sides (measured). Side error = r(1 - cos(pi/n)). Pick n so the error is under a quarter pixel: n = pi / acos(1 - e/r). A cable 200 px thick (r = 100 px, e = 0.25) needs 45 sides, resolution 21; at 20 px, 14 sides, resolution 5.
- **Bevel adds size.** The front face keeps the drawn outline; the body swells outward by the bevel depth, and total thickness = 2 x (extrude + bevel depth) [S20]. For a logo with a fixed footprint, set `offset = -bevel_depth`, or bevel the mesh inward.
- **Tilt and radius** are per control point: tilt turns the section, radius scales it [S01].
- **Text** is a curve with a font. Blender reads the letter widths only. **It never reads the font's kerning table**: the only kerning is the per-letter value, still so in 5.3 [S11][S12].
- Letter step = width x (1 + kern/40) + 0.5 x (spacing - 1) [S11]. So "Character Spacing" adds the same gap to every letter (true tracking), it does not scale.

## 3. Steps

### Logo or SVG to a clean solid
1. In the drawing program: text to outlines, strokes to outlines, unite overlaps, remove clipping, gradients and effects.
2. Import. **Size:** the importer counts 90 units per inch [S16]; the web standard is 96. A file in plain px comes in 6.7 % too big [S50]; one drawn in points (72 per inch) at 0.8 of its size; height in mm comes in right. Measured with a 10 mm square: mm 10, px 10.67, pt numbers 8, but cm 100, inch 254, and a viewBox without width 2.82. Set the size from one known length, never by eye.
3. Join the pieces of one colour. Check 2D, fill Both.
4. Resolution 12 to 24 for close letters; use the pixel formula.
5. **4.5: test overlaps.** The fill is an older method without support for self-crossing outlines [S13][S14]. Unite them first (Python union, or nodes: see below).
6. Extrude, then bevel. Bevel under half of the thinnest stroke and half the smallest inner corner radius, or it crosses itself.
7. Convert to mesh for booleans, cloth, or your own bevel.
```python
# run in 4.5.10. Clean letters from any curve or text, 4.5
cu = ob.data
cu.dimensions, cu.fill_mode = '2D', 'BOTH'
cu.resolution_u, cu.render_resolution_u = 16, 0
cu.extrude, cu.bevel_depth, cu.bevel_resolution = t/2 - b, b, 3   # t = full thickness, b = bevel
cu.offset = -b                                                      # keep the drawn width
```

### Text with real kerning
Read the pair values with fontTools, then write them per letter. `k` and `adv` in font units:
```python
# run in 4.5.10
for i, (k, adv) in enumerate(pairs):            # pair i, i+1
    txt.body_format[i].kerning = 40.0 * k / adv  # from step = width * (1 + kern/40)
```
Or skip the text object: outlines from Python (fontTools), joined, placed with the font's own numbers, sent as a mesh or curve. That is the safer path for a brand name.

### Cable, cord, tube
1. Path as 3D Bézier or poly line, points only where direction changes.
2. Smallest bend radius over the tube radius, or the inside folds.
3. Bevel round, or an object section drawn flat in its own XY plane [S01].
4. Twist: Minimum for free paths; Z-Up for flat bands that must not roll [S02]. Closed loop with a section: check the join, spread the leftover angle over all points as tilt.
5. Fill caps on, or round ends by radius.
- **A section curve that has modifiers is read without them** [S01]. Use the Curve to Mesh node instead.

### Sizes for cords, chains, stitches
| Thing | Recipe |
|---|---|
| Round-link chain, 4 mm wire (DIN 763) | pitch 32, inside width 7.2, outside 16.8; 6 mm: 42, 10.8, 25.2 [S48]. Turn every second link 90 degrees |
| Twisted cord, n strands | strand diameter = D sin(pi/n) / (1 + sin(pi/n)): 3 strands 0.46 D, 6 round a core 0.33 D [S62]; one full turn per 6 to 7.5 D (hunch) |
| Machine stitch, leather garment | 12 to 14 per 3 cm = 2.1 to 2.5 mm, thread Tex 40 to 45 [S49]; thread sinks in, holes at both ends |
| Heavier top stitch | Tex 70 about 0.3 mm thick (hunch) |

### Volume for fog or steam
1. Closed box, normals out, no surface shader [S39]. Or a VDB file: Principled Volume reads `density`, `color`, `temperature` [S09].
2. Density per metre: haze that hides things at distance V: 3 / V (light down to 5 % [S52]). Haze over a 2 m set, 10 % loss: 0.05. Steam plume 5 cm thick, 30 % loss: 7. Colour white, anisotropy 0.3 to 0.6 for back light [unsourced]. Tested: density counts per real metre.
3. Steam and smoke need noise with soft edges: density = max(0, noise - threshold) x fade with height. Even haze needs none and is far cheaper.
4. Volume bounces are 0 by default [S39]: thick white steam looks grey. Try 2 to 4.
5. Time in 4.5: raise the step rate only while brightness and detail hold (tested: rate 3 saved 24 % of the time and made a detailed cloud 1.8 times too bright). 5.0 and later sample without steps; the setting only counts with Biased on [S40].
6. Not in the World: it blocks sun and sky light [S39].

## 4. Settings
| Setting | Value | Why | Cost, limit |
|---|---|---|---|
| `resolution_u` | 12 default [S36]; 24 to 64 for big letters | flats on curves show in reflections | points = segments x value |
| `bevel_resolution` | 0 crisp chamfer; 2 to 4 small edge; 4 default [S36]; 8 to 16 thick tube | sides = 2b + 4 (measured) | max 32 [S21] |
| `bevel_depth` | true edge radius | catches light | grows the outline |
| `offset` | minus bevel depth | keeps width | self-crossing at sharp points: "can quickly lead to artifacts" [S05] |
| `use_fill_caps` | on for cut cables | closed ends | caps are flat |
| `bevel_factor_mapping_*` | Spline | true share of length [S01] | the default, Resolution, counts points only [S36] |
| `twist_mode` | Minimum / Z-Up | see cable | |
| NURBS order | 4; Endpoint on | curve reaches its ends [S03] | order 2 to 6 in the panel |
| Volume precision | Half | less memory [S09] | detail in thin smoke |
| Volume space (files) | Object | density stays when scaled [S09] | World when mm matter. A box with a volume shader always counts per metre (tested) |
| Metaball stiffness | a little over threshold [S07] | else invisible | |

## 5. Rules
**Tested in Blender 4.5.10:** G01, G02, G03, G04, G05, G06, G07, G08, G20, G23, G24, G25. Nothing left untested.


## 6. Lessons from real work
- A letter widener fell back in silence when its outline crossed; two letters were 24 % thinner than the rest. Measure the stem of every letter after building [S23].
- Letters of a variable font are drawn from overlapping pieces; given thickness without joining, they grew spikes [S23].
- An inner outline with the outer one's corner radius broke through the corner. Inner radius = outer radius minus the offset [S23].
- A word cut right through a 7 mm sheet read as a real object; the same word with ink and bump read as print [S23].

## 7. Faults
| You see | Cause | Fix |
|---|---|---|
| Letter partly empty or black where strokes cross | overlapping outlines, old fill (4.5) | unite first; 5.1+: Fill Solver Delaunay, Fill Rule Non-Zero [S14] |
| Same, 5.1 text with extrude | fault fixed in March 2026 [S15] | update |
| Counter of "o" filled | rule Non-Zero and the hole runs the same way round | reverse that spline, or Even-Odd |
| Spikes at sharp corners | bevel or offset wider than the corner allows | smaller bevel; round the corner; bevel the mesh |
| Letters too fat | bevel swells outward | negative offset |
| Uneven gaps (AV, To) | font kerning ignored | write pair values |
| Tube pinched at a corner | section squeezed at the mitre | round the path corner; 5.3: Miter Scale [S18] |
| Tube turns over itself | twist | Minimum, twist smooth, tilt |
| Section comes out sideways | section not flat in XY | redraw, apply rotation |
| Surface black | direction inside out | Switch Direction [S06] |
| Logo microscopic or huge | SVG units | scale from a known length |
| Two metaballs melt together | same name family [S07] | rename one |

## 8. 5.x differences
5.1: fill solver and fill rule for curves and text, new text uses the robust one [S14]. 5.2: NURBS order and weight nodes, font input node [S19]. 5.3: mitre scale in Curve to Mesh [S18]. The SVG importer is still the 90-per-inch script [S16].
Manual parts used here: S01 to S10. Hair curves (Curves New) hang on a surface mesh through a UV map; after a UV change run Snap to Nearest Surface [S10].

## Sources
- [S01] Blender 4.5 manual (Markdown copy): https://github.com/wlk-r-dev/blender-manual-4.5/blob/main/modeling/curves/properties/geometry.md
- [S02] Blender 4.5 manual (Markdown copy): https://github.com/wlk-r-dev/blender-manual-4.5/blob/main/modeling/curves/properties/shape.md
- [S03] Blender 4.5 manual (Markdown copy): https://github.com/wlk-r-dev/blender-manual-4.5/blob/main/modeling/curves/structure.md , https://github.com/wlk-r-dev/blender-manual-4.5/blob/main/modeling/curves/properties/active_spline.md
- [S05] Blender 4.5 manual (Markdown copy): https://github.com/wlk-r-dev/blender-manual-4.5/blob/main/modeling/texts/index.md , https://github.com/wlk-r-dev/blender-manual-4.5/blob/main/modeling/texts/introduction.md , https://github.com/wlk-r-dev/blender-manual-4.5/blob/main/modeling/texts/editing.md , https://github.com/wlk-r-dev/blender-manual-4.5/blob/main/modeling/texts/properties.md
- [S06] Blender 4.5 manual (Markdown copy): https://github.com/wlk-r-dev/blender-manual-4.5/blob/main/modeling/surfaces/introduction.md , https://github.com/wlk-r-dev/blender-manual-4.5/blob/main/modeling/surfaces/primitives.md , https://github.com/wlk-r-dev/blender-manual-4.5/blob/main/modeling/surfaces/structure.md
- [S07] Blender 4.5 manual (Markdown copy): https://github.com/wlk-r-dev/blender-manual-4.5/blob/main/modeling/metas/introduction.md , https://github.com/wlk-r-dev/blender-manual-4.5/blob/main/modeling/metas/properties.md , https://github.com/wlk-r-dev/blender-manual-4.5/blob/main/modeling/metas/structure.md
- [S08] Blender 4.5 manual (Markdown copy): https://github.com/wlk-r-dev/blender-manual-4.5/blob/main/modeling/point_cloud/index.md , https://github.com/wlk-r-dev/blender-manual-4.5/blob/main/modeling/point_cloud/tools.md , https://github.com/wlk-r-dev/blender-manual-4.5/blob/main/modeling/point_cloud/properties.md
- [S09] Blender 4.5 manual (Markdown copy): https://github.com/wlk-r-dev/blender-manual-4.5/blob/main/modeling/volumes/introduction.md , https://github.com/wlk-r-dev/blender-manual-4.5/blob/main/modeling/volumes/properties.md
- [S10] Blender 4.5 manual (Markdown copy): https://github.com/wlk-r-dev/blender-manual-4.5/blob/main/modeling/curves_new/index.md , https://github.com/wlk-r-dev/blender-manual-4.5/blob/main/modeling/curves_new/structure.md , https://github.com/wlk-r-dev/blender-manual-4.5/blob/main/modeling/curves_new/tools/draw.md
- [S11] Blender source, text pen step: https://github.com/blender/blender/blob/v4.5.9/source/blender/blenkernel/intern/vfont_curve.cc , https://github.com/blender/blender/blob/v5.3.1/source/blender/blenkernel/intern/vfont_curve.cc
- [S12] Blender source, font reading: https://github.com/blender/blender/blob/v4.5.9/source/blender/blenkernel/intern/vfontdata_freetype.cc , https://github.com/blender/blender/blob/v4.5.9/source/blender/blenkernel/intern/vfont.cc
- [S13] Blender source, curve fill, `BKE_displist_fill`: https://github.com/blender/blender/blob/v4.5.9/source/blender/blenkernel/intern/displist.cc
- [S14] Commit 7693dafb9a, 30 Jan 2026, https://github.com/blender/blender/commit/7693dafb9a
- [S15] Blender commit 8eed0d7c31, 17 Mar 2026: https://github.com/blender/blender/commit/8eed0d7c31
- [S16] Blender source, SVG import: https://github.com/blender/blender/blob/v4.5.9/scripts/addons_core/io_curve_svg/svg_util.py , https://github.com/blender/blender/blob/v4.5.9/scripts/addons_core/io_curve_svg/import_svg.py
- [S18] Blender source, Curve to Mesh node: https://github.com/blender/blender/blob/v4.5.9/source/blender/nodes/geometry/nodes/node_geo_curve_to_mesh.cc , https://github.com/blender/blender/blob/v5.3.1/source/blender/nodes/geometry/nodes/node_geo_curve_to_mesh.cc
- [S19] Blender source, list of the geometry node files, 4.5.9 to 5.3.1: https://github.com/blender/blender/tree/v4.5.9/source/blender/nodes/geometry/nodes , https://github.com/blender/blender/tree/v5.0.0/source/blender/nodes/geometry/nodes , https://github.com/blender/blender/tree/v5.1.0/source/blender/nodes/geometry/nodes , https://github.com/blender/blender/tree/v5.2.0/source/blender/nodes/geometry/nodes , https://github.com/blender/blender/tree/v5.3.1/source/blender/nodes/geometry/nodes
- [S20] Blender source, curve bevel: https://github.com/blender/blender/blob/v4.5.9/source/blender/blenkernel/intern/curve_bevel.cc
- [S21] Blender source, curve settings: https://github.com/blender/blender/blob/v4.5.9/source/blender/makesrna/intern/rna_curve.cc , https://github.com/blender/blender/blob/v5.3.1/source/blender/makesrna/intern/rna_curve.cc
- [S23] Own notes or measurement, no public link
- [S36] Blender source, curve defaults: https://github.com/blender/blender/blob/v4.5.9/source/blender/makesdna/DNA_curve_defaults.h
- [S39] Blender 4.5 manual (Markdown copy): https://github.com/wlk-r-dev/blender-manual-4.5/blob/main/render/materials/components/volume.md , https://github.com/wlk-r-dev/blender-manual-4.5/blob/main/render/cycles/render_settings/volumes.md , https://github.com/wlk-r-dev/blender-manual-4.5/blob/main/render/shader_nodes/shader/volume_principled.md
- [S40] Blender commit a7283fc1d5, 13 Aug 2025: https://github.com/blender/blender/commit/a7283fc1d5 , and https://github.com/blender/blender/blob/v4.5.9/intern/cycles/blender/addon/properties.py , https://github.com/blender/blender/blob/v5.0.0/intern/cycles/blender/addon/properties.py , https://github.com/blender/blender/blob/v5.3.1/intern/cycles/blender/addon/properties.py
- [S48] DIN 763 chain table, https://fasten.it/en/norms/norm/din_763
- [S49] Coats, leather coats thread table, https://coats.com/en/?p=22937
- [S50] W3C CSS Values and Units 4, https://www.w3.org/TR/css-values-4/
- [S52] Met Office, How we measure visibility, https://weather.metoffice.gov.uk/guides/observations/how-we-measure-visibility
- [S62] Own notes or measurement, no public link

