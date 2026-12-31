# 30 Versions and staying current
[Sn] = the list at the end. State on 26 Dec 2026: newest release 5.3.1; LTS 5.2.6 and 4.5.18 [S42, S49]. We build on 4.5 LTS.

## 1 What it is for
Know what a version jump breaks before it breaks a job.

## 2 How it works
LTS gets bug fixes for two years; use one LTS per project [S33]. Opening older files usually works; newer files in older Blender can lose data or, across a major version, fail; the previous cycle's last LTS is the converter [S30]. Scripts have no such guarantee: names are removed with each major [S19].

## 3 What changed, 4.2 to 5.3 (scripts)
| Ver | Old | New | Src |
|---|---|---|---|
| 4.2 | engine `BLENDER_EEVEE` | `BLENDER_EEVEE_NEXT` | S15 |
| 4.2 | `material.blend_method` | `surface_render_method` | S15 |
| 4.2 | `use_screen_refraction` | `use_raytrace_refraction` | S15 |
| 4.2 | `scene.cycles.motion_blur_position` | `scene.render.motion_blur_position` | S15 |
| 4.2 | `light.cycles.cast_shadow` | `light.use_shadow` | S15 |
| 4.2 | geometry-node modifier inputs take any type | fixed types | S15 |
| 4.3 | many legacy EEVEE properties (bloom, SSR, contact shadow, `shadow_method`) | removed | S16 |
| 4.3 | Grease Pencil API | rewritten | S16 |
| 4.3 | reroute type setter | `socket_idname` | S16 |
| 4.4 | `Sequence` types | `Strip` types | S17 |
| 4.4 | assigning an action animates | may need `action_slot` | S17 |
| 4.5 | `new_effect(seq1, seq2)` | `input1, input2` | S18 |
| 4.5 | `GPUShader(...)` | `gpu.shader.create_from_info()` | S18 |
| 4.5 | bump/displacement distance default | changed; set it explicitly | S18 |
| 5.0 | `BLENDER_EEVEE_NEXT` | `BLENDER_EEVEE` | S19 |
| 5.0 | `obj['cycles']` style access to add-on properties | removed; attribute access | S19 |
| 5.0 | `action.fcurves`, `.groups`, `.id_root` | channelbag and slot API | S19 |
| 5.0 | `scene.node_tree` (compositor) | `scene.compositing_node_group` | S19 |
| 5.0 | File Output `base_path`, `file_slots` | `directory`, `file_name`, `file_output_items` | S19 |
| 5.0 | passes `DiffCol`, `IndexMA`, `Z` | `Diffuse Color`, `Material Index`, `Depth` | S19 |
| 5.0 | compositor `CompositorNodeGamma` and similar | shader node types | S19 |
| 5.0 | Sky inputs `turbidity`, `ground_albedo`, `sun_direction` | removed | S19 |
| 5.0 | Boolean solver `FAST` | `FLOAT` | S19 |
| 5.0 | `ImageFormatSettings.file_format` alone | set `media_type` first | S19 |
| 5.0 | `bpy.data.grease_pencils` = annotations | `bpy.data.annotations`; GPv3 takes the old name | S19 |
| 5.0 | Vector buffers float64 | float32 (numpy code) | S19 |
| 5.0 | USD `export_textures`, `visible_objects_only` | `export_textures_mode`; removed | S19 |
| 5.0 | `material/world/scene.use_nodes` | deprecated, gone in 6.0 | S19 |
| 5.0 | `bl_*` helper modules, `rna_xml` | private | S19 |
| 5.1 | Python 3.11 [unsourced] | 3.13 | S20 |
| 5.1 | VSE `frame_start`, `frame_final_duration`, ... | `content_start`, `duration`, ... (old gone in 6.0) | S20 |
| 5.1 | brush `use_airbrush` etc. | `stroke_method` enum | S20 |
| 5.2 | geometry-node modifier values as custom properties | `modifier.properties.inputs/outputs` | S21 |
| 5.2 | Compare, Random Value socket identifiers | new identifiers | S21 |
| 5.2 | `active_asset_library` index matches list | shifted by two | S21 |
| 5.3 | `bpy.data.all_ids` order | changed, do not rely | S22 |
The 4.0 jump (before this range, still common in old scripts): Principled sockets renamed (`Transmission` to `Transmission Weight`, `Specular` to `Specular IOR Level`, `Emission` to `Emission Color`), dict context override removed, node-group sockets moved to `tree.interface` [S12].
The table lists what product scripts are likely to touch, not every change.

## 4 Settings: how to move up
1. Keep the old install; releases can sit side by side [S33].
2. Open copies only; never overwrite the 4.5 originals [S30].
3. Run test scenes: exit code, object and link counts, sizes, image difference (F1, F18).
4. Grep scripts for the Old column.
5. Read `release_notes/<v>/python_api` for every version in between.
6. Change the version check in one place; record version with every output (F12).

```python
# run in 4.5.10. https://docs.blender.org/api/4.5/bpy.app.html
import bpy
V = bpy.app.version
EEVEE = 'BLENDER_EEVEE_NEXT' if (4, 2) <= V[:2] < (5, 0) else 'BLENDER_EEVEE'
def sock(node, *names):
    for n in names:
        if n in node.inputs: return node.inputs[n]
    raise KeyError((node.type, names, bpy.app.version_string))
```
Gate on version or `hasattr`, and raise on unknown: a silent skip gives a wrong picture.

## 5 Rules
**Tested in Blender 4.5.10:** F9. Not tested: F8 (names across versions); F12 (one version per project).


## 6 Lessons
None of our own from a version jump yet. Nearest: an archived script failed because shared data moved on [S43]; keep the script, its inputs and the version string together.

## 7 Faults
| You see | Cause | Fix |
|---|---|---|
| `AttributeError ... no attribute` after upgrade | Renamed or removed | Table above |
| `KeyError` on socket or pass | Renamed | `sock()` helper |
| Engine enum error | EEVEE id | gate |
| Old Blender will not open file | Major jump | Convert through the LTS [S30] |
| Look changed, no error | Changed default (bump distance) | Set every value you rely on |

## 8 Keeping the skill fresh
Each LTS or major: run our research notes (not in the kit), diff release notes, date each version-tied rule. Source of truth for notes: `projects.blender.org/blender/blender-developer-docs`, folder `docs/release_notes/` (the rendered site refused automated reading). API change log: docs.blender.org/api/current/change_log.html (not opened).

## Sources
- [S12] 4.0 Python notes, https://projects.blender.org/blender/blender-developer-docs/raw/branch/main/docs/release_notes/4.0/python_api.md
- [S19] Blender 5.0 Python notes, https://projects.blender.org/blender/blender-developer-docs/raw/branch/main/docs/release_notes/5.0/python_api.md
- [S30] Manual, open/save, packed, compatibility, https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/files/blend/open_save.rst , https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/files/blend/packed_data.rst , https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/files/blend/compatibility.rst
- [S33] Manual, deployment, https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/advanced/deploying_blender.rst
- [S42] PyPI bpy, https://pypi.org/project/bpy/
- [S43] Own notes or measurement, no public link
- [S49] BlenderNation, 19 Dec 2026 (search result only), https://www.blendernation.com/2026/12/19/blender-5-2-6-lts-and-4-5-18-lts-released/

