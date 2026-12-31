# 06 Geometry nodes and simulation nodes
Checked on 4.5 LTS (source 4.5.9); newest release 5.3.1 (Dec 2026). Scripts: run in 4.5.10. "Derived" = our own geometry, checked by arithmetic [S62].

## 1. What for, and when not
| Job | Best tool |
|---|---|
| Many copies, scatter, stitches, beads, links | nodes, as instances |
| A part someone will keep adjusting (count, pitch, length) | nodes with named inputs |
| One relief from one formula, fixed size | Python + numpy mesh: easier to test, not tied to node names |
| Exact letters, dielines, offsets | Python 2D geometry, then mesh |
| Pattern finer than about 2 pixels | shader, no geometry (rule G18) |
| Things that fall and rest | physics; nodes only for simple, known motion |

## 2. How it works
- **Field = formula.** It is worked out for each point, edge or face at the node that uses it. The same field at two nodes can give two answers, because the shape changed in between [S25].
- **Attribute = stored value.** Capture Attribute stores a field for use further down the same tree; Store Named Attribute also makes it readable in shaders, but names can clash [S27].
- **Socket shapes (4.5):** round = one value; diamond = field; diamond with dot = could vary, now does not. Dashed link = field. Red link = error [S25].
- **Where values live (domain):** point, edge, face, corner, spline, instance. Blender averages between them. Yes/no values follow rules: a face is chosen only if all its points are; a point if any of its faces is [S27].
- **Type changes that surprise:** decimal to whole number cuts off, it does not round; vector to decimal is the mean of the three; above 0 is "true" [S27].
- **Instance = pointer to a shape + a transform.** A node after it works once per distinct shape, so every copy gets the same result [S26]. Limit: 8 nested levels when rendering [S26].
- **UV maps and byte colours** have no socket: write them with Store Named Attribute [S27].
- **Curve values** (spline parameter, tilt) no longer exist after Curve to Mesh: capture first [S27][S31].

## 3. Steps

### Any generator, by hand
1. Add the modifier, make the group, name inputs in real units (mm in the name).
2. Build points or curve, then instance, then set material, then output.
3. Look at numbers in the Spreadsheet through a Viewer; switch on node timings to find the slow node [S34].
4. Realize only if rule G10 says so. Bake heavy still parts with a Bake node set to Still [S28].

### The same by script
```python
# run in 4.5.10; names also read in the source [S30][S35][S38]
import bpy
ng = bpy.data.node_groups.new("Scatter", "GeometryNodeTree")
I = ng.interface.new_socket
I("Geometry", in_out='INPUT',  socket_type='NodeSocketGeometry')
I("Geometry", in_out='OUTPUT', socket_type='NodeSocketGeometry')
s = I("Distance", in_out='INPUT', socket_type='NodeSocketFloat')
new, link = ng.nodes.new, ng.links.new
gi, go = new('NodeGroupInput'), new('NodeGroupOutput')
pt, ins = new('GeometryNodeDistributePointsOnFaces'), new('GeometryNodeInstanceOnPoints')
pt.distribute_method = 'POISSON'
link(gi.outputs['Geometry'], pt.inputs['Mesh'])
link(gi.outputs['Distance'], pt.inputs['Distance Min'])
pt.inputs['Density Max'].default_value = 10 / d**2          # rule G12
link(pt.outputs['Points'], ins.inputs['Points'])
link(pt.outputs['Rotation'], ins.inputs['Rotation'])
link(ins.outputs['Instances'], go.inputs['Geometry'])
m = ob.modifiers.new("Scatter", 'NODES'); m.node_group = ng
m[s.identifier] = d                                          # 5.2 adds m.properties [S37]
```
- Take sockets by name, never by number. Some nodes hold several sockets with one name for different types: then filter on `enabled`. [unsourced]
- Read the result from the evaluated object, and print point and instance counts as the check.
- **Settings turn into sockets between versions.** Fill Curve: `node.mode` in 4.5, a "Mode" input in 5.x [S17]. Wrap each such setting in one helper function.

### Stitches, beads, links, lights along a curve
1. Resample Curve by length, or Curve to Points by length. The count is rounded down so a whole number fits [S31]; so set the pitch to length / whole number.
2. Instance on the points; Rotation output already holds direction and normal [S31].
3. Turn every second copy: angle = 90 degrees x (Index modulo 2) for chain.
4. Small random turn and scale from the `id`, so copies stay the same when the count changes [S30].

### Natural scatter
1. Footprint diameter d; Poisson, Distance Min = d, Density Max = 10 / d2, in metres [S30]. Kept points, own calculation [S62], confirmed in Blender (0.22, 0.41, 0.52, 0.61, 0.65):

| Density Max x d2 | 0.35 | 0.7 | 1.15 | 3 | 10 | 30 | tightest possible |
|---|---|---|---|---|---|---|---|
| Points kept x d2 | 0.23 | 0.32 | 0.41 | 0.52 | 0.60 | 0.66 | 1.15 |
2. Three to five shapes through Pick Instance; turn at random round the normal.
3. Density mask: more in corners and under edges, less where hands wipe.
4. Close shot: things must rest and touch. Use a rigid body drop, then freeze.
- The scatter turns only the normal; the spin round it is arbitrary [S30]. Add your own.

### Stack of packs, coins, sheets
Running total of heights: Accumulate Field, **Trailing** = the base height of each piece [S27]. Add 0.2 to 1 mm side shift and 0.5 to 2 degrees turn by random value [unsourced].

### Letters
String to Curves gives one instance per letter; equal letters share one shape [S32]. Fill Curve works flat in (x, y), z is lost, and treats all curves of a Group ID together [S17]. Realize before changing a single letter.

### Simulation zone
- State goes in once at the first frame, then passes from frame to frame; use Delta Time so speed does not depend on frame rate; it runs only while frames advance [S28].
- Anonymous attributes are lost unless added to the zone's state [S28].
- For a still: play from frame 1 to the good frame, bake to disk, render. A lone render of frame 80 without a cache is wrong. [unsourced]
- Save the file before baking. Baked data may not open in another version [S28].
- Not available in node tools [S34].

### Loops
Repeat zone: a fixed number of passes. For Each Element: only for few, heavy pieces; on thousands of small ones it is always slower [S29].

## 4. Relief patterns by formula
Height in mm; u along, v across; p pitch; h depth; tri(x) = 1 - |2 frac(x) - 1|. All derived unless marked.

| Pattern | Formula | Real sizes |
|---|---|---|
| Round rib, wave | z = h/2 (1 + cos 2 pi u/p) | |
| V groove, angle a | z = h tri(u/p), h = p / (2 tan(a/2)); 90 degrees: h = p/2 | |
| Straight knurl | on a cylinder, N = round(pi D/p) teeth | p 0.3 to 2.0 mm, 90 degrees [S47] |
| Diamond knurl, helix b (30 or 45 [S47]) | z = h min(tri((s cos b + x sin b)/p), tri((s cos b - x sin b)/p)); N = round(pi D cos b / p) | same |
| Rosette (guilloche) | groove k: r = r0 + k p + A cos(n t + k f); f = 0 waves in step, f = pi barleycorn; grooves cross when f = pi and 2A > p | |
| Round holes, 60 degrees | rows C x 0.866 apart, shift C/2; open = 90.69 D2/C2 % [S46] | D/C 0.5 = 23 %, 0.9 = 74 % [S46] |
| Honeycomb, wall w | same centres; hexagon C - w across flats; open = ((C - w)/C)2 | |
| Plain weave, yarn d | warp i: z = (-1)^i (d/2) cos(pi v/p); weft the opposite | |
| Twill 2/2 | warp on top when (i + j) mod 4 < 2 | |
| Rope of n strands | strand radius r = R sin(pi/n), R + r = D/2: 3 strands 0.464 D, 6 round a core 0.333 D; angle = 2 pi s / lay | |

"Guilloche is nested sums and products of sine waves" is the only published definition we found [S54]; the rosette line is ours. Groove spacing shrinks on steep parts of the wave by cos(atan(A n / r)).

**Geometry, bump or roughness?** By pixels per pitch: under 2 roughness; from 4 bump looks like relief; on the outline or in grazing light geometry (G18, tested).
**Points per wave** (error in height): 4: 29 %, 8: 8 %, 12: 3 %, 16: 2 %, 24: 1 % [S62]. Texture nodes on a coarse mesh give moire [S33].
**Cost:** a 40 x 40 mm plate, pitch 0.5 mm, 12 points per pitch = 0.9 million points. The same as one tile in instances = 144 x 6,400 copies.

## 5. Settings
| Setting | Value | Limit |
|---|---|---|
| Curve to Mesh: Fill Caps | on | flat ends |
| Section with sharp edges | handles Free or Vector: Blender marks those edges sharp [S31] | |
| Fillet Curve | true circle arcs, Limit Radius on [S31] | bevel first, then resample |
| Merge by Distance | under half the smallest detail; use Selection to save time [S30] | |
| Curve normals | Minimum Twist; Z-Up for flat bands; Free set last, after all turns [S31] | |
| Voronoi, Gabor | 2D where flat: cheaper [S33] | |
| Seeds | one input for the whole tree | |

## 6. Rules
**Tested in Blender 4.5.10:** G07, G08, G09, G10, G11, G12, G13, G14, G16, G17, G18. Not tested: G15 (knurl norm); G21 (5.x node changes).


## 7. Lessons from real work
- A ribbed panel was squeezed to fit rounded corners: ribs bent and crossed. Keep the ribs, trim at the outline [S23].
- A groove looked like a dotted line because the mesh grid crossed it at an angle. Shear the mesh so an edge runs in the groove, or give the groove 5 cells across (tested: 7.3 % uneven at 2.4 cells, 0.5 % at 4.8) [S23].
- Loose parts "free" by nearest corner lay across other parts. Free ground = filled outlines plus distance, longest part first [S23].

## 8. Faults
| You see | Cause | Fix |
|---|---|---|
| Nothing changes | field used on the wrong domain, or empty selection | Spreadsheet, Viewer |
| Second step uses moved positions | field worked out again | Capture first |
| All copies change together | working on instances | instance attribute, or realize |
| Memory jumps | realized copies | keep instances; one extra level of nesting costs nothing |
| Scatter thinner than asked | distance caps it [S30] | table above |
| Copies jump when count changes | random by index | random by `id` |
| Seam in a ring pattern | pitch not whole | rule G14 |
| Red link | value socket fed with a field | Sample Index or Attribute Statistic [S25] |
| Colour missing in the render | name differs, or it lives on the instance | shader Attribute node set to Instancer (tested) |
| Script fails in 5.x | setting became a socket | helper per version |

## 9. 5.x: what is new and useful [S19 unless marked]
| Version | For product work |
|---|---|
| 5.0 (Nov 2025) | volume grids: SDF offset, fillet, mean; field to grid; lists, bundles; fog without steps [S40] |
| 5.1 (Mar 2026) | Fill Rule for overlapping outlines [S14]; grid dilate, clip |
| 5.2 (Jul 2026) | Mesh Bevel node, merge points, cluster, sort and filter lists, transfer attributes, XPBD solver, font input |
| 5.3 (Nov 2026) | mitre scale in Curve to Mesh [S18], construct curves, rasterize points |

Node tools (menu commands from nodes): cannot use simulation or viewer; shape keys are removed when run on a mesh [S34].

## Sources
- [S14] Commit 7693dafb9a, 30 Jan 2026, https://github.com/blender/blender/commit/7693dafb9a
- [S17] Blender source, Fill Curve node: https://github.com/blender/blender/blob/v4.5.9/source/blender/nodes/geometry/nodes/node_geo_curve_fill.cc , https://github.com/blender/blender/blob/v5.3.1/source/blender/nodes/geometry/nodes/node_geo_curve_fill.cc
- [S18] Blender source, Curve to Mesh node: https://github.com/blender/blender/blob/v4.5.9/source/blender/nodes/geometry/nodes/node_geo_curve_to_mesh.cc , https://github.com/blender/blender/blob/v5.3.1/source/blender/nodes/geometry/nodes/node_geo_curve_to_mesh.cc
- [S19] Blender source, list of the geometry node files, 4.5.9 to 5.3.1: https://github.com/blender/blender/tree/v4.5.9/source/blender/nodes/geometry/nodes , https://github.com/blender/blender/tree/v5.0.0/source/blender/nodes/geometry/nodes , https://github.com/blender/blender/tree/v5.1.0/source/blender/nodes/geometry/nodes , https://github.com/blender/blender/tree/v5.2.0/source/blender/nodes/geometry/nodes , https://github.com/blender/blender/tree/v5.3.1/source/blender/nodes/geometry/nodes
- [S23] Own notes or measurement, no public link
- [S25] Blender 4.5 manual (Markdown copy): https://github.com/wlk-r-dev/blender-manual-4.5/blob/main/modeling/geometry_nodes/introduction.md , https://github.com/wlk-r-dev/blender-manual-4.5/blob/main/modeling/geometry_nodes/fields.md
- [S26] Blender 4.5 manual (Markdown copy): https://github.com/wlk-r-dev/blender-manual-4.5/blob/main/modeling/geometry_nodes/instances.md , https://github.com/wlk-r-dev/blender-manual-4.5/blob/main/modeling/geometry_nodes/instances/realize_instances.md , https://github.com/wlk-r-dev/blender-manual-4.5/blob/main/modeling/geometry_nodes/instances/instance_on_points.md
- [S27] Blender 4.5 manual (Markdown copy): https://github.com/wlk-r-dev/blender-manual-4.5/blob/main/modeling/geometry_nodes/attributes_reference.md , https://github.com/wlk-r-dev/blender-manual-4.5/blob/main/modeling/geometry_nodes/attribute/capture_attribute.md , https://github.com/wlk-r-dev/blender-manual-4.5/blob/main/modeling/geometry_nodes/attribute/store_named_attribute.md , https://github.com/wlk-r-dev/blender-manual-4.5/blob/main/modeling/geometry_nodes/utilities/field/accumulate_field.md , https://github.com/wlk-r-dev/blender-manual-4.5/blob/main/modeling/geometry_nodes/utilities/field/evaluate_on_domain.md
- [S28] Blender 4.5 manual (Markdown copy): https://github.com/wlk-r-dev/blender-manual-4.5/blob/main/modeling/geometry_nodes/baking.md , https://github.com/wlk-r-dev/blender-manual-4.5/blob/main/modeling/geometry_nodes/geometry/operations/bake.md , https://github.com/wlk-r-dev/blender-manual-4.5/blob/main/modeling/geometry_nodes/simulation/simulation_zone.md , https://github.com/wlk-r-dev/blender-manual-4.5/blob/main/physics/simulation_nodes.md
- [S29] Blender 4.5 manual (Markdown copy): https://github.com/wlk-r-dev/blender-manual-4.5/blob/main/modeling/geometry_nodes/utilities/for_each_geometry_zone.md , https://github.com/wlk-r-dev/blender-manual-4.5/blob/main/modeling/geometry_nodes/utilities/repeat_zone.md
- [S30] Blender 4.5 manual (Markdown copy): https://github.com/wlk-r-dev/blender-manual-4.5/blob/main/modeling/geometry_nodes/point/distribute_points_on_faces.md , https://github.com/wlk-r-dev/blender-manual-4.5/blob/main/modeling/geometry_nodes/point/distribute_points_in_volume.md , https://github.com/wlk-r-dev/blender-manual-4.5/blob/main/modeling/geometry_nodes/geometry/operations/merge_by_distance.md
- [S31] Blender 4.5 manual (Markdown copy): https://github.com/wlk-r-dev/blender-manual-4.5/blob/main/modeling/geometry_nodes/curve/operations/curve_to_mesh.md , https://github.com/wlk-r-dev/blender-manual-4.5/blob/main/modeling/geometry_nodes/curve/operations/curve_to_points.md , https://github.com/wlk-r-dev/blender-manual-4.5/blob/main/modeling/geometry_nodes/curve/operations/fill_curve.md , https://github.com/wlk-r-dev/blender-manual-4.5/blob/main/modeling/geometry_nodes/curve/operations/fillet_curve.md , https://github.com/wlk-r-dev/blender-manual-4.5/blob/main/modeling/geometry_nodes/curve/operations/resample_curve.md , https://github.com/wlk-r-dev/blender-manual-4.5/blob/main/modeling/geometry_nodes/curve/read/spline_parameter.md , https://github.com/wlk-r-dev/blender-manual-4.5/blob/main/modeling/geometry_nodes/curve/write/set_curve_normal.md , https://github.com/wlk-r-dev/blender-manual-4.5/blob/main/modeling/geometry_nodes/curve/write/set_curve_tilt.md
- [S32] Blender 4.5 manual (Markdown copy): https://github.com/wlk-r-dev/blender-manual-4.5/blob/main/modeling/geometry_nodes/utilities/text/string_to_curves.md
- [S33] Blender 4.5 manual (Markdown copy): https://github.com/wlk-r-dev/blender-manual-4.5/blob/main/modeling/geometry_nodes/texture/index.md , https://github.com/wlk-r-dev/blender-manual-4.5/blob/main/modeling/geometry_nodes/texture/voronoi.md , https://github.com/wlk-r-dev/blender-manual-4.5/blob/main/modeling/geometry_nodes/texture/gabor.md , https://github.com/wlk-r-dev/blender-manual-4.5/blob/main/modeling/geometry_nodes/texture/wave.md , https://github.com/wlk-r-dev/blender-manual-4.5/blob/main/modeling/geometry_nodes/texture/brick.md
- [S34] Blender 4.5 manual (Markdown copy): https://github.com/wlk-r-dev/blender-manual-4.5/blob/main/modeling/geometry_nodes/tools.md , https://github.com/wlk-r-dev/blender-manual-4.5/blob/main/modeling/geometry_nodes/inspection.md , https://github.com/wlk-r-dev/blender-manual-4.5/blob/main/modeling/geometry_nodes/output/viewer.md , https://github.com/wlk-r-dev/blender-manual-4.5/blob/main/modeling/geometry_nodes/output/warning.md
- [S35] Blender source, Distribute Points on Faces node: https://github.com/blender/blender/blob/v4.5.9/source/blender/nodes/geometry/nodes/node_geo_distribute_points_on_faces.cc
- [S37] Blender source, nodes modifier settings: https://github.com/blender/blender/blob/v4.5.9/source/blender/makesrna/intern/rna_modifier.cc , https://github.com/blender/blender/blob/v5.1.0/source/blender/makesrna/intern/rna_modifier.cc , https://github.com/blender/blender/blob/v5.2.0/source/blender/makesrna/intern/rna_modifier.cc , https://github.com/blender/blender/blob/v5.3.1/source/blender/makesrna/intern/rna_modifier.cc
- [S38] Python API pages for bpy.types.NodeTreeInterface, TextCharacterFormat, NodesModifier, copy in https://github.com/bpype/blender_mcp (GPL-3.0 repo, read only, API after 5.1)
- [S40] Blender commit a7283fc1d5, 13 Aug 2025: https://github.com/blender/blender/commit/a7283fc1d5 , and https://github.com/blender/blender/blob/v4.5.9/intern/cycles/blender/addon/properties.py , https://github.com/blender/blender/blob/v5.0.0/intern/cycles/blender/addon/properties.py , https://github.com/blender/blender/blob/v5.3.1/intern/cycles/blender/addon/properties.py
- [S46] McNichols, Perforated Metal Open Area table, https://assets.mcnichols.com/content/dam/mcnichols/resources/PDF/PM-RD-SQ-POA.pdf
- [S47] Hommel+Keller Zeus catalogue 2021, https://cdn.shopify.com/s/files/1/0564/9065/5778/files/HOMMEL_KELLER_ZEUS_kataloog_2021.pdf
- [S54] MathWorld, Guilloche Pattern, https://mathworld.wolfram.com/GuillochePattern.html
- [S62] Own notes or measurement, no public link

