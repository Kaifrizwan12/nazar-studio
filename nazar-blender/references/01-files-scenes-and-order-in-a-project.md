# 01 Files, scenes and order in a project
Blender 4.5 LTS. [Sn] = the list at the end. Script patterns are run in 4.5.10. UI-only topics (window, keymap, editors) matter only where a script or a hand-off depends on them.

## 1 What it is for
Keep every product, material and shot findable, reusable and re-renderable on another machine. Not for: version history of binaries (use dated file names or large-file storage [unsourced]).

## 2 How it works
| Thing | Meaning | What bites |
|---|---|---|
| Data-block | Mesh, material, object, node group, scene... Unique name per type per file [S27] | Names over 63 bytes are cut; clashes get `.001` [S27] |
| Users | Blocks with zero users are not written on save [S27] | Unused library material vanishes: protect (shield, `use_fake_user`) |
| Object vs data | Object places; data holds shape; many objects may share one mesh [S27] | Editing shared mesh changes all; "make single user" first |
| Collection | Group for organising, instancing and linking [S27] | Unit of reuse for a whole product |
| Scene / view layer | Scene holds what is shown; view layers choose what renders and into which passes [S46] | Hidden in viewport is not hidden in render |
| Link | Live read-only reference to another file [S28] | Even transforms are locked unless instanced or overridden |
| Append | Independent copy [S28] | No later updates |
| Library override | Editable layer on linked data that follows the source [S29] | No Edit Mode; linked keyframes not editable; resync may drop overrides |
| Asset | A marked data-block in a registered folder; catalogs in `blender_assets.cats.txt` [S31] | Blender does not copy it into the library for you; an asset has one catalog |

Choose: **append** for a one-off; **link collection + instance** for a prop used unchanged in many shots; **link + override** when a shot must change materials or pose; **asset library** when a person picks things by eye.
Linking limits: no circular links; scene settings such as the rigid body world are not brought along; a compressed library is loaded whole [S28].

## 3 Steps, empty file to hand-off
By hand: File > New; set units; make collections `PRODUCT`, `SET`, `LIGHT`, `CAM`; save inside the project before linking (relative paths need a saved file [S30]); File > Link with Relative Path on [S28]; before hand-off run File > External Data > report missing files [unsourced], or the script below.

Folder shape that works for one product or many (our proposal, not a sourced standard):
`project/ assets/<product>.blend  lib/materials.blend  textures/  scripts/  shots/<id>.blend  out/`
One numbers file holds sizes; builders read it.

```python
# run in 4.5.10. https://docs.blender.org/api/4.5/bpy.types.BlendDataLibraries.html
import bpy
with bpy.data.libraries.load(lib_path, link=True, relative=True) as (src, dst):   # args [S47]
    missing = {"BOTTLE"} - set(src.collections)
    if missing: raise RuntimeError(f"not in library: {missing}")
    dst.collections = ["BOTTLE"]
col = dst.collections[0]                      # keep the reference, not the name
inst = bpy.data.objects.new("bottle_A", None)
inst.instance_type, inst.instance_collection = 'COLLECTION', col
bpy.context.scene.collection.objects.link(inst)
```
```python
# run in 4.5.10. hand-off check (Blender itself says nothing about a missing picture)
import bpy, os
bad = []
for block in list(bpy.data.libraries) + [i for i in bpy.data.images if i.source in {'FILE','SEQUENCE'} and not i.packed_file]:
    p = block.filepath
    if not p.startswith('//') or not os.path.exists(bpy.path.abspath(p, library=getattr(block, 'library', None))):
        bad.append((block.name, p))
if bad: raise RuntimeError(bad)
```
UDIM and sequence paths hold tokens and need their own check.

## 4 Settings
| Setting | Value | Why | Cost / limit |
|---|---|---|---|
| Relative paths | on (default) [S30] | Folder can move | Needs a saved file; not across drives [unsourced] |
| Remap Relative on Save As | on [S30] | Keeps links when the file moves | - |
| Compress | off for libraries, on for archive [S28, S30] | Zstandard | Compressed libraries load whole |
| Pack Resources | only for a single-file hand-off [S30] | Self-contained | Bigger; video cannot be packed |
| Pack Linked Libraries | only to send one file [S30] | Same | - |
| Auto Save | on [S30] | Recovery | Does not save changes made in Edit, Sculpt, Texture Paint modes [S30] |
| Path templates `{blend_name}`, `{resolution_x}` | render output and File Output node only [S48] | Self-naming outputs | Template error stops animation render |

Limits: positions reliable roughly within 5,000 units either side; data names, identifiers 63 bytes; file path 1023 [S32].

## 5 Rules
**Tested in Blender 4.5.10:** F2, F15, F16, F17. Not tested: F11 (size check before a part is used).

F2 F11 F15 F16 F17 in our research notes (not in the kit). Short form: keep references, protect unused library data, relative paths plus a missing-file check, compare sizes before using a part, a step counts only its own output.

## 6 Lessons from real work [S43]
| Went wrong | Fix |
|---|---|
| A picture of loose parts took an older, simpler part from the master assembly | Load from the locked export; compare size |
| An old script rendered parts through a door after the shared size file moved on | Archive a script with the sizes of its day; test that closed parts stay inside the shell |
| Stale count typed into a light script | Read counts from the master file |

Examples by product: bottle (label texture relative, cap a shared collection); chair (linked wood material library, override for colourway); phone (screen image per shot through a local material slot, body linked).

## 7 Faults
| You see | Cause | Fix |
|---|---|---|
| Pink surfaces | Image path broken [unsourced] | Find missing files; make relative |
| Empty placeholders where parts were | Library moved or renamed | Outliner > Relocate [S28] |
| Material gone after reopen | No users | Fake user [S27] |
| `Cube.001` picked up instead of yours | Looked up by name | Keep reference [S10] |
| Linked object will not move | Linked data is locked | Instance or override [S28] |
| Override lost edits | Library hierarchy changed, resync | Check the warning, undo before saving [S29] |
| File warns it is from a newer version | Forward compatibility | Do not overwrite; data may be lost [S30] |
| Local and linked object share a name | Allowed [S27] | `bpy.data.objects["x", None]` local, `["x", "//lib.blend"]` linked [S10] |

## 8 Engines and sources
`bpy.data.libraries.load`, `bpy.data.file_path_foreach` [S21 for new options], Blender Asset Tracer for dependencies outside Blender (GPL, use as program) [S31]. Known-answer test: T5, T6.
**5.x:** 5.0 changes custom-property storage (chapter 30); 5.2 exposes linked library paths inside `libraries.load()` [S21]; 5.3 adds `asset_libraries.new()` with remote libraries [S22]. 4.5 cannot be assumed to open 5.x files: from a major jump the previous cycle's last LTS stays the converter [S30].

## Sources
- [S10] Internal data gotchas, https://raw.githubusercontent.com/blender/blender/blender-v4.5-release/doc/python_api/rst/info_gotchas_internal_data_and_python_objects.rst
- [S21] Blender 5.2 Python notes, https://projects.blender.org/blender/blender-developer-docs/raw/branch/main/docs/release_notes/5.2/python_api.md
- [S22] Blender 5.3 Python notes, https://projects.blender.org/blender/blender-developer-docs/raw/branch/main/docs/release_notes/5.3/python_api.md
- [S27] Manual, data-blocks, https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/files/data_blocks.rst
- [S28] Manual, link and append, https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/files/linked_libraries/link_append.rst
- [S29] Manual, overrides, https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/files/linked_libraries/library_overrides.rst
- [S30] Manual, open/save, packed, compatibility, https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/files/blend/open_save.rst , https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/files/blend/packed_data.rst , https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/files/blend/compatibility.rst
- [S31] Manual, asset libraries, catalogs, https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/files/asset_libraries/introduction.rst , https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/files/asset_libraries/catalogs.rst
- [S32] Manual, limits, https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/advanced/limits.rst
- [S43] Own notes or measurement, no public link
- [S46] Manual, view layers, https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/scene_layout/view_layers/introduction.rst
- [S47] libraries.load code, https://raw.githubusercontent.com/blender/blender/blender-v4.5-release/source/blender/python/intern/bpy_library_load.cc
- [S48] Manual, file paths, https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/files/file_paths.rst

