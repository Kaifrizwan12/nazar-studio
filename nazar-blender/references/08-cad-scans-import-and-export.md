# 08 CAD, scans, import and export
## 1 Use for / something else
Bringing in or sending out geometry. Linking between .blend files: ch 01. Modelling from drawings when the CAD is bad or unavailable: ch 04.

## 2 How it works
CAD (STEP, IGES) is exact surfaces; Blender needs triangles, so something tessellates, set by linear and angular deflection [S22]. Mesh files are already triangles/quads. Every file has a unit and up-axis convention or none; check size every time (R01). Blender: Z up, Y forward [S4].

## 3 Steps
CAD in: 1 get STEP with a drawing or one known size. 2 Work out tolerance from the biggest picture (E3). 3 Convert to GLB (cascadio or Mayo). 4 Import; check size and part count. 5 Clean: keep hierarchy; delete hidden internals; check shading; bevel dead-sharp edges (real parts are never perfectly sharp [unsourced]). 6 Materials by part.

Script (the Blender half run in 4.5.10; the converter half not tested, cascadio is not installed here; API https://docs.blender.org/api/4.5/bpy.ops.wm.html not fetchable):
```python
# outside Blender
import cascadio, math, pathlib
r, s = 0.020*1000, 0.025                      # radius and gap, file units mm
glb = cascadio.load(pathlib.Path("part.step").read_bytes(), tol_linear=s, tol_angular=math.radians(12))
pathlib.Path("part.glb").write_bytes(glb)
# inside Blender
import bpy
bpy.ops.import_scene.gltf(filepath="part.glb")
o = bpy.context.selected_objects
print([(x.name, [round(d*1000, 3) for d in x.dimensions]) for x in o if x.type == 'MESH'])  # mm: assert against the drawing
bpy.ops.wm.stl_import(filepath="p.stl", global_scale=0.001)   # STL drawn in mm, scene in m
bpy.ops.wm.fbx_import(filepath="p.fbx")                        # 4.5 new importer [S9]
```

## 4 Formats
| format | carries | does not carry / watch | use |
|---|---|---|---|
| glTF/GLB | meshes (triangulated), PBR metal-rough, images PNG/JPEG/WebP, object/bone/shape animation, lights, cameras [S3, S27] | procedural nodes, curves, physics or material animation; custom properties only if ticked [S3]; +Y up [S27] | web, AR, delivery |
| USD/USDZ | meshes, curves, lights, cameras (perspective only), volumes, armatures, hair parent strands [S2] | import ignores layers and references; preview-surface nodes limited; only visible objects; absolute shape keys; UDIM in usdz [S2] | AR on Apple, pipelines |
| OBJ | geometry, UVs, normals, groups, MTL, NURBS curves, vertex colour [S5] | cameras, lights, rigs, parenting, transforms; scale unknown [S5] | simple exchange |
| STL | triangles [S4] | units, colour, UVs, hierarchy | print |
| PLY | mesh, UVs, normals, vertex colour (sRGB/linear) [S6] | materials, hierarchy | scans |
| FBX | rigs, takes, custom normals in, cameras [S8, S20] | material fidelity varies; scale options matter [S21] | animation, game tools |
| Alembic | baked vertex and transform motion, UVs, colour, face-set names, hair as curves, particles as points [S7] | materials, modifiers as procedures, armatures; normals only if custom or flat [S7] | simulation handover |
| SVG | paths to curves in (io_curve_svg add-on) [S21]; several at once since 4.5 [S9] | check size: scale comes from the file's units [unsourced] | logos, dielines |
| 3MF | print mesh with units, default mm [S41] | not built into Blender's list [S47] | print |
usdz is an uncompressed zip, 64-byte aligned, png/jpeg/exr/avif images: zipping by hand breaks it [S32]; export with the .usdz extension [S2].

Export settings that bite:
| setting | value | note |
|---|---|---|
| glTF Apply Modifiers | off by default: turn on | prevents shape keys [S21] |
| glTF +Y up | on | [S21] |
| glTF Draco | off; positions 14, normals 10, UV 12 bits | lossy quantisation [S21] |
| glTF custom properties | tick if needed | [S3] |
| FBX Apply Unit | on; test the receiver | scale options differ by app [S21] |
| FBX Apply Transform | off | experimental, breaks rigs [S21] |
| STL/OBJ/PLY Scale or Scene Unit | Scene Unit off at both ends keeps the numbers (10 stays 10); on at export only gives 0.01 in a mm scene (tested) | [S4] |

## 5 Rules
**Tested in Blender 4.5.10:** R01, R07, R09, R10, R16. Not tested: R08 (glTF validator, not installed); R17 (texture memory); R18 (crease groove).

R01 size check; R07 bake; R08 validate; R09, R10 tolerance; R16 metres; R17 texture memory; R18 crease. Converter defaults differ: cascadio 0.01 and 0.5 rad [S23], build123d 0.001 and 0.1 rad [S58]: always pass both.

## 6 CAD clean-up
- Faceted or blotchy: imported custom normals or unwelded seams between CAD faces. Try in order: converter `merge_primitives`, Merge by Distance with a tiny threshold, clear custom split normals, sharp by angle, Weighted Normal modifier. Forum-level order, check by eye [S54 hint].
- Since 4.5 free normals can be set by node and do not follow deformation [S20].
- Booleans need closed parts (ch 04).

## Scans
| step | do |
|---|---|
| subject | matte, textured, rigid; not glossy, clear, very thin [S36] (R02) |
| light | soft, even, unchanging [S37, S38] (R03) |
| shots | 3+ views per point, ~10 degrees, several heights, f/8-16, low ISO, fixed ~50 mm [S37, S38] (R04); flip object, keep overlap with last pass, not for symmetric or soft things [S36] |
| software | COLMAP BSD, dense needs CUDA, else another dense tool [S37]; Apple Object Capture on iPhone Pro [S36]; RealityScan free under US$1M revenue (search listing) |
| scale | reconstruction scale is arbitrary: measure two marks on the object, scale to that, check a third [unsourced; COLMAP aligns by 3+ known positions S37] |
| clean | delete ground and strays, fill holes, voxel or decimate a copy, unwrap, bake colour and normal from the raw scan (ch 10) |

## Web and AR
100k triangles, 2048 textures, 10 MB, 1 UV set, 1 mesh per material, up to about 10 materials, no baked shadows, one looping animation, sRGB colour maps (Scene Viewer) [S28]. Extensions: R06. Pack occlusion R, roughness G, metallic B; normals +Y [S3]. Texture memory is width x height x 4 x 1.33 bytes (4096 = about 90 MB) whatever the file size [S59]; KTX2 stays compressed on the GPU, needs multiple-of-4 sizes; ETC1S for flat colour, UASTC for normal and ORM maps [S60]. glTF units are metres [S57]. True size: export in true scale and check in AR (R01). Validate (R08), then open on a phone.

## 3D print
Units mm, closed manifold, normals out (R12), walls per R11; overlapping parts: union them. Blender's 3D Print Toolbox add-on checks non-manifold, thickness, volume [S47, search listing]; own engine/mesh_check.py checks edges, winding, volume. A render model is often not printable: thin shells need Solidify.

## Flat dieline to folded pack
1 Dieline in mm: cut and crease layers separate. 2 One face set/object per panel, split on creases. 3 UV = the flat layout itself, so artwork maps 1:1. 4 Parent panels in a tree from the base; pivot each on its crease; one fold angle drives all (script or bones). 5 Give thickness inward (Solidify); shorten inner flaps by about one board thickness so layers do not share a plane [unsourced]. 6 Round creases with a small bevel; die practice: channel width = 1.5 x caliper + rule width, depth about caliper [S42, S61]; fold toward the bead [S43]. 7 Show flat layout beside the 3D pack and check top/bottom (SVG y runs down) [own, one case]. 8 No part outside the shell in the closed state [own].
Rigid box: separate wrapped boards, not one folded sheet [unsourced].

## 7 Faults
| see | cause | fix |
|---|---|---|
| 1000x too big/small | unit not applied (R01) | scale at import, apply |
| lies on its back | up axis | set forward/up (-Z, Y for Y-up apps) [S4] |
| rotated empties | USD/FBX axis on root [S2] | keep, or apply on a copy |
| flat grey in viewer | procedural material [S3] | bake (R07) |
| file huge | textures; quads split; hard edges and UV splits add vertices [S3] | resize, fewer seams |
| facets on curves | tolerance | re-tessellate (R09, R10); smoothing does not fix the outline; a mirror finish needs about 4 degrees a side (R10) |
| flicker | coincident faces from double parts | delete doubles (ch 04) |
| old FBX script fails or differs | new importer lacks old axis overrides [S9] | use new options |
| .dae will not open in 5.x | Collada removed [S10] | convert with 4.5 |

## Manual: Media Formats
Images [S55]: PNG 8/16-bit alpha; JPEG 8-bit no alpha; OpenEXR 16/32 float (masters and passes); TIFF 8/16; WebP 8-bit. Video [S56]: render image sequences; MP4 H.264 for compatibility (even width and height), ProRes/FFV1 for masters, alpha needs FFV1, PNG or QuickTime Animation. Details ch 26.

## 8 Engines, versions
our research notes (not in the kit) E1 to E8. 4.5: new FBX importer (experimental), MaterialX OpenPBR in USD [S9]. 5.0: new FBX default, Collada removed, OBJ Apply Transforms option [S10]. 5.1: USD indexed UVs [S11]. 5.2: glTF meshopt export, point clouds, iridescence, dispersion; STL viewport/render choice [S12]. 5.3: KTX2 import/export in glTF, Gaussian splat import (USD, glTF), USD collection importer, Alembic subdivision [S13].

## Sources
- [S2] Manual, USD, 4.5. https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/files/import_export/usd.rst  "the importer does not yet handle certain USD composition concepts, such as layers and references"
- [S3] Manual, glTF 2.0, 4.5. https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/addons/import_export/scene_gltf2.rst  "Extensions", "Animation"
- [S4] Manual, STL, 4.5. https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/files/import_export/stl.rst
- [S5] Manual, OBJ, 4.5. https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/files/import_export/obj.rst
- [S6] Manual, PLY, 4.5. https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/files/import_export/ply.rst
- [S7] Manual, Alembic, 4.5. https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/files/import_export/alembic.rst
- [S8] Manual, FBX, 4.5. https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/files/import_export/fbx.rst
- [S9] Release notes 4.5 Pipeline/IO (2025). https://projects.blender.org/blender/blender-developer-docs/raw/branch/main/docs/release_notes/4.5/pipeline_assets_io.md  "new experimental FBX importer"
- [S10] Release notes 5.0 Pipeline/IO. https://projects.blender.org/blender/blender-developer-docs/raw/branch/main/docs/release_notes/5.0/pipeline_io.md  "Collada ... removed"
- [S11] Release notes 5.1 Pipeline/IO and Sculpt. https://projects.blender.org/blender/blender-developer-docs/raw/branch/main/docs/release_notes/5.1/pipeline_io.md , https://projects.blender.org/blender/blender-developer-docs/raw/branch/main/docs/release_notes/5.1/sculpt.md
- [S12] Release notes 5.2 LTS Pipeline/IO and Sculpt (July 2026). https://projects.blender.org/blender/blender-developer-docs/raw/branch/main/docs/release_notes/5.2/pipeline_io.md , https://projects.blender.org/blender/blender-developer-docs/raw/branch/main/docs/release_notes/5.2/sculpt.md  "KHR_meshopt_compression export"
- [S13] Release notes 5.3 (10 Nov 2026) index, Pipeline/IO, Sculpt. https://projects.blender.org/blender/blender-developer-docs/raw/branch/main/docs/release_notes/5.3/index.md , https://projects.blender.org/blender/blender-developer-docs/raw/branch/main/docs/release_notes/5.3/pipeline_io.md , https://projects.blender.org/blender/blender-developer-docs/raw/branch/main/docs/release_notes/5.3/sculpt.md
- [S20] Manual, Mesh structure (normals). https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/modeling/meshes/structure.rst
- [S21] Source read (not run): Blender 4.5 bundled add-ons io_scene_gltf2/__init__.py and io_scene_fbx/__init__.py (GPL; facts only, nothing copied). Same code: https://projects.blender.org/blender/blender/src/branch/blender-v4.5-release/scripts/addons_core
- [S22] Open CASCADE, Mesh user guide (current). https://occt3d.com/dev/doc/overview/html/occt_user_guides__mesh.html  "Linear deflection has an absolute meaning"
- [S23] cascadio README and src/main.cpp, request.hpp; main branch, commit 042ac2a (2026-12-01). https://github.com/trimesh/cascadio , https://raw.githubusercontent.com/trimesh/cascadio/main/pyproject.toml . Licence field: "MIT AND LGPL-2.1-only WITH OCCT-exception-1.0 AND BSD-3-Clause"
- [S27] Khronos glTF 2.0 specification, section 3.4. https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html  "+Y as up, +Z as forward"
- [S28] Google, Scene Viewer. https://developers.google.com/ar/develop/scene-viewer  "100,000 triangles" , "2048 x 2048"
- [S32] AOUSD/Pixar usdz specification. https://openusd.org/dev/spec_usdz.html  "zero compression, unencrypted"
- [S36] Apple, WWDC23 session 10191, Object Capture. https://developer.apple.com/videos/play/wwdc2023/10191/  "best to avoid objects that are reflective, transparent, or contain very thin structures"
- [S37] COLMAP tutorial, FAQ, licence (new BSD). https://colmap.github.io/tutorial.html , https://colmap.github.io/faq.html , https://colmap.github.io/license.html  "except the dense reconstruction part"
- [S38] Swedish National Heritage Board, photogrammetry procedures. https://www.raa.se/in-english/outreach-and-exhibitions/guide-for-publishing-3d-models/equipment-and-procedures-for-photogrammetry/  "50-60 per cent overlap"
- [S41] 3MF Consortium core specification. https://raw.githubusercontent.com/3MFConsortium/spec_core/refs/heads/master/3MF%20Core%20Specification.md  "Manifold edges"
- [S42] CITO creasing calculator, cartonboard. https://cito.de/en/MG/boxline/rillzurichtungen/cito-abakus_online/karton  "B = (c × 1.5) + d"
- [S43] Holmen paper academy, creasing and folding. https://www.holmen.com/en/board-and-paper/insights/paper-academy/paperboard-creasing-and-folding/  "deep and narrow"
- [S47] Manual import/export index 4.5. https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/files/import_export/index.rst
- [S54] [hint only] Forum and add-on pages on CAD shading (search results).
- [S55] Manual, image formats. https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/files/media/image_formats.rst
- [S56] Manual, video formats. https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/files/media/video_formats.rst
- [S57] Khronos glTF 2.0 specification source. https://raw.githubusercontent.com/KhronosGroup/glTF/main/specification/2.0/Specification.adoc  "The units for all linear distances are meters."
- [S58] build123d exporters3d.py, dev branch (Apache-2.0 project per its repo; LICENSE not opened). https://raw.githubusercontent.com/gumyr/build123d/dev/src/build123d/exporters3d.py  "linear_deflection: float = 0.001", "angular_deflection: float = 0.1"
- [S59] Don McCurdy, web texture formats (2024-02-11). https://www.donmccurdy.com/2024/02/11/web-texture-formats/  "Multiply by 1.333 to include mipmaps"
- [S60] Khronos 3D-Formats-Guidelines, KTX Artist Guide. https://github.com/KhronosGroup/3D-Formats-Guidelines/blob/main/KTXArtistGuide.md  "fully uncompressed when loaded in GPU memory"
- [S61] Specialist Creasing Matrix sheet (die supplier). https://static1.squarespace.com/static/5cd577a4d86cc94d79f09863/t/5ed55f11aec4287e58e4a571/1591041811736/Specialist+Matrix+v3.pdf  "Solid Board = Channel Width A = F x 1.5 + B"

