# 10 · UV, painting and baking (4.5 LTS)

`[Sn]` = the list at the end. `[unsourced]` may not become a rule. Scripts are run in 4.5.10.

## 1. What for
| Need | Use | Not |
|---|---|---|
| Print art, logo, type at an exact size | UV from millimetres | Projection by eye |
| Grain, noise, wear on a hero still | Object-space procedural (ch.11), no UV | UV painting |
| Web/AR/game asset | UV + baked maps | Procedural nodes (do not export) |
| One-off mark or label on a surface | Second UV map or an Empty-driven Object coordinate [S41] | Repainting the base map |

## 2. How it works
A UV map says which point of an image lands on each mesh corner. Unwrap cuts along seams and flattens [S10, S11]. Baking renders a surface property or lighting into the image of the **active Image Texture node** through that map [S1].

Two numbers decide sharpness:
- Render pixels per mm on the object (pinhole geometry, tested): `r = res_x * focal_mm / (sensor_w_mm * distance_mm)`. Example: 4000 px, 100 mm lens, 36 mm sensor, 500 mm away: 22.2 px/mm (564 ppi).
- Texels per mm: `t = island_px / island_mm`. Aim `r <= t <= 2r`, for thin lines and type `2r` to `4r` (tested: a line keeps 82 % of its contrast at r, 95 % at 2r, 99 % at 4r). A 300 ppi print file (11.8 px/mm) is too soft for that close-up; rasterise the vector art again.

## 3. Steps
**Artwork on a flat or developable pack**
1. Get the dieline in mm with bleed. Sheet = its bounding box.
2. Model from the dieline (flat panels, then fold), so each vertex has a known flat (x, y).
3. `u = x / W`, `v = y / H`. Export art at the same sheet box.
4. Proof with a 10 mm grid image; measure one cell in the render.

**Cylinder label (bottle, can, jar)**: label width = `2*pi*(R_body + label_thickness) * wrap_angle/360` [unsourced geometry]; seam at the back; u = arc length / label width. The Image node's Tube projection is for quick looks only [S8].

**Organic or machined part**: mark seams on hidden edges, Unwrap (Angle Based; Conformal for simple shapes; Minimum Stretch for least distortion) [S10, S11]. Machine parts: Smart UV Project with seams [S10]. Check with a grid: squares stay square.

**Paint**: Texture Paint paints through the UVs, in 3D or in the Image Editor; save the image (it is not saved with the mesh unless packed or saved) [S12]. Square power-of-two images paint fastest [S12].

**Bake (procedural to map)**
1. UV map without overlaps. 2. Image: size from the formula; Non-Color for data; 32-bit for height. 3. Image Texture node, selected and active, in every material of the object. 4. Cycles, pick type, set margin. 5. Save the image.

**Bake high to low**: select high, then low (active); Selected to Active; cage extrusion just over the largest gap; join many high parts to save memory [S1].

### Script: UV from millimetres (run; API [S25], https://docs.blender.org/api/4.5/bpy.types.Mesh.html)
```python
import bpy
def uv_from_mm(obj, flat_mm, W, H, name="art"):
    """flat_mm: {vertex_index: (x_mm, y_mm)} on the dieline sheet."""
    me = obj.data
    uv = me.uv_layers.get(name) or me.uv_layers.new(name=name)
    for loop in me.loops:
        x, y = flat_mm[loop.vertex_index]
        uv.uv[loop.index].vector = (x / W, y / H)
    me.uv_layers.active = uv
```
A vertex on a seam needs two positions: key by (face, vertex) there.

### Script: bake (run; https://docs.blender.org/api/4.5/bpy.ops.object.html)
```python
def bake(obj, kind, path, w, h, *, noncolor, float_buf=False, margin=16):
    img = bpy.data.images.new("bake", w, h, float_buffer=float_buf, is_data=noncolor)
    for slot in obj.material_slots:
        nt = slot.material.node_tree
        n = nt.nodes.new("ShaderNodeTexImage")
        n.image = img
        nt.nodes.active = n
    bpy.context.scene.render.engine = "CYCLES"
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.bake(type=kind, margin=margin, margin_type="ADJACENT_FACES",
                        use_selected_to_active=False, use_clear=True)
    img.filepath_raw = path
    img.file_format = "OPEN_EXR" if float_buf else "PNG"
    img.save()
```

## 4. Settings
| Setting | Value | Why / cost | Limit |
|---|---|---|---|
| Margin | 16 px, Adjacent Faces [S23] | No seam lines when filtered [S1] | Below half the island gap |
| Island margin (pack) | Fraction method, >= margin/image size x2 [S10] | Exact pixel gap | Wastes space |
| Samples | Render samples are used for baking [S1] | Low for normal/emit, high for AO/combined [unsourced] | |
| Normal space | Tangent (moving/deforming); Object for rigid [S1] | | Object maps break on deforming meshes |
| Cage extrusion | largest gap + a little | [S1] | Catches neighbours |
| Max ray distance | only without cage; 0 = no limit [S24] | | |
| Cage object | same face count and order [S1, S22] | | |
| Clear Image | off when several objects share one map [S1] | | |
| UDIM | 1001 + u + 10v; `<UDIM>` in file name [S9] | Different resolution per tile | Not for web formats [unsourced] |
| Selected-to-active trim sheets, decals | Offset decal plane 0.01-0.05 mm [unsourced] | | Z-fighting |

**Bake types** [S1]: Combined (all but specular view-dependence), AO (world AO distance, ignores lights), Shadow, Normal, UV, Roughness, Emit, Environment, Diffuse, Glossy, Transmission. Base colour only: Diffuse with only **Color** ticked. Metals have no diffuse: route base colour through Emit [unsourced].

## 5. Rules with proof
**Tested in Blender 4.5.10:** R04, R05, R06, R11, R12, R13, R14. Nothing left untested.


## 6. Lessons from real work
| Seen | Fix |
|---|---|
| A map was inverted for days, judged only in dim light | View every map flat beside a photo |
| A mirrored pattern drew a dotted line at a seam | No mirrored fold on a visible part; ease over the last millimetres |
| "Picture changed after lock" was framing only | Compare sources byte by byte, then aligned pictures per part |

## 7. Faults
| You see | Cause | Fix |
|---|---|---|
| "No active image found" [S22] | A material slot lacks the active image node | Add node to every slot |
| "No active UV layer" [S22] | Missing UV | Unwrap |
| "Circular dependency for image" [S22] | The baked image also feeds the shader | Unlink it while baking |
| "Invalid cage object" [S22] | Cage topology differs | Duplicate low mesh, move vertices only |
| A raised part is missing in the bake | Extrusion smaller than the gap: the face below is baked instead, no error | Raise extrusion |
| Ghost of a neighbour part | Extrusion too large | Lower it, explode parts |
| Seam lines at distance | Margin too small | R13 |
| Shading crosses on low-poly | Triangulation or tangent mismatch [S39, snippet only] | R11 |
| Washed or too dark data map | Colour space | R04 |
| Stepped bump | 8-bit or Linear | 16-bit + Cubic [S2] |
| No file after baking with `save_mode="EXTERNAL"` | operator says FINISHED, writes into the image only (4.5.10, tested) | `img.save()` as in the script |
| Artwork mirrored | Face normals or island flipped | Check normals, mirror island [unsourced] |

## 8. Versions, engines, sources
- 5.0: one UV selection shared by all maps [S30b]; new align/arrange islands tools [S30b].
- 5.3 (10 Nov 2026, newest [S34]): better bakes on small/thin triangles and near margins [S33]; faster UDIM paint undo [S33b].
- 5.2: texture cache, `tx` files, `blender --command maketx` [S32].
- Engines: see our research notes (not in the kit) E1 (MikkTSpace), E4 (px/mm budget).
- Manual covered: UV Editor, Image Editor (view, paint, mask modes [S12b]). Open: see gaps.md.

**Examples**: carton (dieline UV, emission check); beverage label (cylinder formula); phone screen (art as emission under coat); web model of a chair (high-to-low normal + AO).

## Sources
- [S1] https://docs.blender.org/manual/en/4.5/render/cycles/baking.html
- [S2] https://docs.blender.org/manual/en/4.5/render/materials/components/displacement.html
- [S8] https://docs.blender.org/manual/en/4.5/render/shader_nodes/textures/image.html
- [S9] https://docs.blender.org/manual/en/4.5/modeling/meshes/uv/workflows/udims.html
- [S10] https://docs.blender.org/manual/en/4.5/modeling/meshes/editing/uv.html
- [S11] https://docs.blender.org/manual/en/4.5/modeling/meshes/uv/unwrapping/seams.html
- [S12] https://docs.blender.org/manual/en/4.5/sculpt_paint/texture_paint/introduction.html ; https://docs.blender.org/manual/en/4.5/editors/image/introduction.html
- [S12b] https://docs.blender.org/manual/en/4.5/sculpt_paint/texture_paint/introduction.html ; https://docs.blender.org/manual/en/4.5/editors/image/introduction.html
- [S22] https://raw.githubusercontent.com/blender/blender/v4.5.0/source/blender/editors/object/object_bake_api.cc
- [S23] https://raw.githubusercontent.com/blender/blender/v4.5.0/source/blender/makesdna/DNA_scene_defaults.h
- [S24] https://docs.blender.org/api/4.5/bpy.types.BakeSettings.html
- [S25] https://docs.blender.org/api/4.5/bpy.ops.object.html
- [S30b] https://developer.blender.org/docs/release_notes/5.0/cycles/ ; https://developer.blender.org/docs/release_notes/5.0/modeling/ (18 Nov 2025)
- [S32] https://developer.blender.org/docs/release_notes/5.2/cycles/ and rendering/ (14 Jul 2026)
- [S33b] https://developer.blender.org/docs/release_notes/5.3/cycles/ ; https://developer.blender.org/docs/release_notes/5.3/sculpt/ (10 Nov 2026)
- [S33] https://developer.blender.org/docs/release_notes/5.3/cycles/ ; https://developer.blender.org/docs/release_notes/5.3/sculpt/ (10 Nov 2026)
- [S34] https://developer.blender.org/docs/release_notes/
- [S39] Adobe Substance troubleshooting page: search snippet only (403). Not used as proof
- [S41] https://docs.blender.org/manual/en/4.5/render/shader_nodes/input/texture_coordinate.html

