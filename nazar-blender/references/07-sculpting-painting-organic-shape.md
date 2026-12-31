# 07 Sculpting, painting, organic shape
## 1 Use for / use something else
- Use for dents, folds, padding, food, lumps, wear, soft edges that modifiers cannot give.
- Exact hard shape: mesh and modifiers (ch 04). Whole-object drape or inflate: cloth simulation (ch 25). Fine grain, scratches, pores: shader bump or normal map (ch 11), not geometry.

## 2 How it works
| way | what it does | keeps | loses | for |
|---|---|---|---|---|
| Multires | subdivision levels, each sculptable [S1, S17] | base mesh, UVs | editing base topology after subdividing corrupts detail [S1] | dents, creases on a finished model |
| Voxel remesh | rebuilds an even closed mesh from the volume [S19] | mask, face sets, colour if ticked | UVs (the layer keeps its name, its values are wrong; tested) and other data layers; ignores modifiers, shape keys [S19] | blocking, joining lumps, food, scans |
| Dyntopo | adds/removes triangles under the brush [S1, S18] | shape | UVs, colours, face sets may be lost or corrupted [S1] | pulling new forms (snake hook) |
| Plain mesh + shape key | move existing vertices | everything | no new detail | soft dents that switch on and off [unsourced] |
Voxel and dyntopo cannot run together [S1]. Voxel needs a closed volume (holes smaller than a voxel pass) [S1].

## 3 Steps
By hand: 1 keep the clean model, sculpt a copy [unsourced]. 2 Apply scale [S16]. 3 Choose the way above. 4 Work large to small: low level or big voxel first. 5 Mask what must stay exact (seams, logo, mating faces). 6 For stills, stop; bake to normal map if the mesh goes to web [S17]. 7 Compare silhouette beside the reference.

Script (run in 4.5.10; API page https://docs.blender.org/api/4.5/bpy.ops.object.html not fetchable):
```python
import bpy
o = bpy.context.object
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
# voxel: destroys UVs
o.data.remesh_voxel_size = 0.0007          # object units (metre scene: 0.7 mm)
o.data.use_remesh_preserve_volume = True
bpy.ops.object.voxel_remesh()
# multires on a clean quad copy
m = o.modifiers.new("multi", "MULTIRES")
for _ in range(3):
    bpy.ops.object.multires_subdivide(modifier=m.name, mode='CATMULL_CLARK')
```
Scripted dents without brushes (works headless): displace with a texture through a vertex group, or move vertices with a smooth falloff: d = depth*(1-(r/R)**2)**2 along the normal for r<R [unsourced].

Retopology: manual rebuild over the sculpt (Poly Build, snapping, retopology overlay) when the mesh will deform [S15]. Quad remesh (QuadriFlow) gives an automatic quad base for subdivision or multires; it does not clean intersections; modes ratio, edge length, face count; seed changes the layout [S15]. Decimate reduces dense clean meshes [S15].

## 4 Settings
| setting | value | why / cost | stops working |
|---|---|---|---|
| Voxel size | one third of thinnest wall or less (R15: keeps 97 % of the volume, half the wall 93 %, three quarters 79 %) | smaller = more faces and memory | thin sheets |
| Adaptivity | 0 while sculpting; above 0 only for export | adds triangles, disables Fix Poles [S19] | |
| Preserve Volume | on for repeated remesh | slower [S19] | |
| Dyntopo detail | Constant for even density; Relative follows zoom [S18] | R sets size, Ctrl-R fills [S18] | |
| Dyntopo refine | Subdivide Collapse | adds and removes [S18] | |
| Multires levels | 5 or fewer | slow above 5 [S1] | 16 GB laptop: check face count, 4x per level [unsourced] |
| Multires bake | Viewport level 0, Render level = detail, UVs present [S17] | | |
| Cloth brush area | Local; small brush | large brushes too slow [S49] | |
| Cloth plasticity, pin boundary | raise to keep the form; pin to blend [S49] | | |

## 5 Rules
**Tested in Blender 4.5.10:** R13, R14, R15. Nothing left untested.

R13 remesh before UVs and paint (b). R14 apply scale first (b). R15 voxel size against thinnest wall (b).

## 6 Lessons
- A surface fold passed every numeric check and was seen only by eye: list face normals that turn more than 100 degrees before rendering (engine/mesh_check.py) [own, one case].
- A bar and dark triangle read as a light fault were flipped or flat faces; check the shape before the light [own, one case].
- A leather strip bent too tight looked wrong: check thickness against bend radius (hunch H3) [own, one object].

## 7 Faults
| see | cause | fix |
|---|---|---|
| brush acts stretched | unapplied scale [S16] | apply scale |
| UVs or texture gone | voxel or dyntopo [S1, S19] | remesh first, or multires; re-unwrap |
| remesh does nothing useful / holes | open mesh [S1] | fill holes |
| remesh refused | multires present [S19] | apply or remove it |
| modifier result missing after remesh | remesh ignores modifiers [S19] | apply modifiers first |
| multires spikes after edit | base topology changed [S1] | redo levels; Reshape from a matching copy [S17] |
| baked map flat or wrong | viewport level not 0 [S17] | set 0 |
| script brush size doubled/halved in 5.x | size is now diameter, not radius [S14] | convert |
| slow strokes | dyntopo BVH [S1] | Rebuild BVH, or switch to voxel |

## Manual sections
**Brushes** [S48]: add form (Draw, Draw Sharp, Clay, Clay Strips, Layer, Inflate, Blob, Crease Sharp/Polish); even out (Smooth, Flatten, Plateau, Scrape, Fill, Trim, Multiplane for a hard ridge); move (Grab, Grab Silhouette for outline only, Elastic, Snake Hook, Pose, Boundary for open edges, Pinch, Relax Slide, Twist); cloth (Drag, Push, Inflate, Expand, Pinch Folds for parallel folds, Pinch Point); utility (Density, Mask, Face Sets, multires erase/smear); paint (hard, soft, blend, smear).
For products: dent = Inflate (negative) or Grab; fabric/pouch fold = Pinch Folds Cloth; paper or foil crumple = Grab Random Cloth; wear on a corner = Scrape; bread crust = Clay Strips then Inflate [mapping unsourced].
**Selection and visibility**: texture/vertex/weight paint use selection masking (header: face 1, vertex 2, bone); Alt-click picks a face, L linked, Ctrl-I invert, H hide, Alt-B clip region [S50]. Sculpt uses masks and face sets; hide by face set (H, Shift-H), Alt-H show all, box hide/show [S51]. Mask is the reverse of selection: masked = protected.
**Navigating**: Alt-middle-click centres on the surface under the cursor; Numpad period centres on last stroke; trackball orbit and zoom-to-mouse help [S52].
**Modes**: Sculpt, Texture, Vertex, Weight paint, Curves sculpt [S53]. Vertex colour for masks and quick tint; texture paint needs UVs; weight paint feeds modifiers, cloth pins, scatter density [unsourced].
Mesh filters act on the whole unmasked mesh: smooth, surface smooth (keeps volume), inflate, relax, sharpen, enhance details, randomise [S51].

## Three products
- Pouch or sack: clean bag from modelling; multires; Pinch Folds at corners and seal; mask the printed front so art stays flat.
- Cushion or padded sole: cloth simulation or Inflate Cloth for body; multires creases at seams.
- Food (bread, chocolate, fruit): primitives joined by voxel remesh; clay strips; remesh once more; then quad remesh or unwrap for texture.

## 8 Engines, versions
Built-in only. 5.0: brush size = diameter, unified size/strength now per mode, colours stored linear, multires Conform Base [S14]. 5.1: blur brush in sculpt, face set visibility by script [S11]. 5.2: shrinkwrap-like brush, add primitives in sculpt, voxel remesh interpolates attributes, no confirm on dyntopo [S12]. 5.3: multires shows textures in sculpt mode, per-brush unified settings, weight paint defaults changed [S13].

## Sources
- [S1] Manual, Adaptive resolution (sculpt), 4.5 branch. https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/sculpt_paint/sculpting/introduction/adaptive.rst  Sections "Voxel Remesher", "Dyntopo"
- [S11] Release notes 5.1 Pipeline/IO and Sculpt. https://projects.blender.org/blender/blender-developer-docs/raw/branch/main/docs/release_notes/5.1/pipeline_io.md , https://projects.blender.org/blender/blender-developer-docs/raw/branch/main/docs/release_notes/5.1/sculpt.md
- [S12] Release notes 5.2 LTS Pipeline/IO and Sculpt (July 2026). https://projects.blender.org/blender/blender-developer-docs/raw/branch/main/docs/release_notes/5.2/pipeline_io.md , https://projects.blender.org/blender/blender-developer-docs/raw/branch/main/docs/release_notes/5.2/sculpt.md  "KHR_meshopt_compression export"
- [S13] Release notes 5.3 (10 Nov 2026) index, Pipeline/IO, Sculpt. https://projects.blender.org/blender/blender-developer-docs/raw/branch/main/docs/release_notes/5.3/index.md , https://projects.blender.org/blender/blender-developer-docs/raw/branch/main/docs/release_notes/5.3/pipeline_io.md , https://projects.blender.org/blender/blender-developer-docs/raw/branch/main/docs/release_notes/5.3/sculpt.md
- [S14] Release notes 5.0 Sculpt. https://projects.blender.org/blender/blender-developer-docs/raw/branch/main/docs/release_notes/5.0/sculpt.md  "Brush size values now represent the diameter of the brush"
- [S15] Manual, Retopology 4.5. https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/modeling/meshes/retopology.rst  Sections "Voxel" and "Quad"
- [S16] Manual, Sculpting introduction. https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/sculpt_paint/sculpting/introduction/general.rst  "apply the scale"
- [S17] Manual, Multiresolution modifier. https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/modeling/modifiers/generate/multiresolution.rst  "the Viewport Levels of the Multiresolution modifier must be set to 0"
- [S18] Manual, Dyntopo. https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/sculpt_paint/sculpting/tool_settings/dyntopo.rst
- [S19] Manual, Voxel remesh tool settings. https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/sculpt_paint/sculpting/tool_settings/remesh.rst
- [S48] Manual, brushes. https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/sculpt_paint/sculpting/brushes/brushes.rst
- [S49] Manual, cloth brush. https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/sculpt_paint/sculpting/brushes/cloth.rst
- [S50] Manual, selection and visibility. https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/sculpt_paint/selection_visibility.rst
- [S51] Manual, sculpt menu. https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/sculpt_paint/sculpting/editing/sculpt.rst
- [S52] Manual, paint mode navigation. https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/sculpt_paint/navigation.rst
- [S53] Manual, sculpt_paint index. https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/sculpt_paint/index.rst

