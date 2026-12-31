# 02 Blender by script
Blender 4.5 LTS. [Sn] = the list at the end. Patterns are run in 4.5.10.

## 1 What it is for
Repeatable builds, batches and renders. Use the interface for one-off shaping you will not repeat.

## 2 How it works
| Way in | Use | Trap |
|---|---|---|
| `bpy.data` | Read, create, delete, link | Changes are evaluated lazily [S10] |
| `bmesh` | Edit mesh topology | Free it; references die on change [S8] |
| `foreach_get/set` | Bulk numbers | Flat array, basic types only [S14] |
| `bpy.ops` | Import, export, render, bake, save | Needs right context; returns a set; vague poll error [S9] |
| Depsgraph | Result after modifiers, constraints, drivers [S13] | Original data does not have it |

## 3 Steps: batch run
```bash
# run. order matters [S2, S3]: --python-exit-code after -P does nothing (tested)
blender -b --factory-startup -Y --offline-mode --python-exit-code 1 scene.blend -P build.py -- --job bottle.json
```
`scene.blend` before `-P`, or the file load replaces what the script did [S2]. `-f`/`-a` last [S2].

```python
# run. skeleton. https://docs.blender.org/api/4.5/
import bpy, sys, os, time, json
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []          # [S5]
if bpy.app.version[:2] != (4, 5): raise RuntimeError(bpy.app.version_string)
start = time.time()
def done(path):
    if not (os.path.exists(path) and os.path.getmtime(path) >= start - 2):
        raise RuntimeError("not written by this run: " + path)
```
**Mesh without operators**
```python
# run. /bpy.types.Mesh.html
import numpy as np
me = bpy.data.meshes.new("plate")
me.from_pydata(verts, [], faces); me.update()
ob = bpy.data.objects.new("plate", me); bpy.context.scene.collection.objects.link(ob)
co = np.empty(len(me.vertices) * 3, np.float32)
pos = me.attributes["position"].data              # 200 times faster than me.vertices (tested)
pos.foreach_get("vector", co); co[2::3] *= 0.5
pos.foreach_set("vector", co); me.update()
```
**Evaluated result** [S13]
```python
# run. /bpy.types.Depsgraph.html
dg = bpy.context.evaluated_depsgraph_get()
ev = ob.evaluated_get(dg); n = len(ev.data.vertices)
```
**Operator with context** (`temp_override`, /bpy.types.Context.html; old dict form removed in 4.0 [S12])
```python
# run
with bpy.context.temp_override(active_object=ob, selected_editable_objects=[ob]):
    if 'FINISHED' not in bpy.ops.object.shade_smooth(): raise RuntimeError("shade_smooth")
```
**Node tree** 
```python
# run. /bpy.types.NodeTree.html, /bpy.types.NodeTreeInterface.html
mat = bpy.data.materials.new("steel"); mat.use_nodes = True     # deprecated in 5.0 [S19]
nt = mat.node_tree
bsdf = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')   # not by name [S26]
tex = nt.nodes.new('ShaderNodeTexNoise')
nt.links.new(tex.outputs['Fac'], bsdf.inputs['Roughness'])
assert bsdf.inputs['Roughness'].is_linked
grp = bpy.data.node_groups.new("wear", 'ShaderNodeTree')
s = grp.interface.new_socket(name="Amount", in_out='INPUT', socket_type='NodeSocketFloat')   # [S44]
key = s.identifier     # wire by identifier, not label
```
`socket['name']` picks the first of duplicate names (Mix, Math nodes): index by identifier there [unsourced].

## 4 Settings (command line)
| Flag | Effect | Limit |
|---|---|---|
| `-b` | No interface; audio off [S3] | UI-bound operators fail |
| `--factory-startup` | Factory startup file and factory preferences; preferences not saved on exit [S34, S52] | Set device, samples, add-ons yourself; auto-run is off, so drivers that use `bpy` or methods need `-y`; without it they give 0 with exit code 0 and one log line "restricted access" (tested) [S51] |
| `--python-exit-code N` | Exit N on Python error, 0 disables [S3] | Command-line scripts only |
| `-Y` / `-y` | Block / allow auto-run [S1] | Overrides preference |
| `--offline-mode` | No internet for Blender [S33] | Add-ons can ignore it |
| `--addons a,b` | Enable add-ons [S3] | No spaces |
| `-t N` | Threads, 0 = all [S34] | - |
| `-c <command>` | Command that eats the rest, implies `-b` [S3] | e.g. `extension validate` [S35] |
| `--` | Rest goes to `sys.argv` [S3] | - |
| `BLENDER_USER_RESOURCES`, `BLENDER_USER_SCRIPTS`, `BLENDER_USER_EXTENSIONS` | Point user data at a clean or project folder [S34] | A clean folder is the strongest isolation |

**Handlers, timers.** Run code on load, frame, render, or later in the UI [S10]; their errors are not covered by the exit-code flag (tested for a frame handler: exit 0, job goes on), so write a failure flag file yourself.

**Extensions.** `blender_manifest.toml` needs `id`, `version`, `name`, `tagline`, `type`, `maintainer`, `license` (SPDX), `schema_version`, `blender_version_min` >= 4.2.0; `[permissions]` for files, network, clipboard, camera, microphone with a short reason [S35]. Use relative imports, never a literal `__package__`; write user data to `bpy.utils.extension_path_user(__package__, create=True)`; bundle dependencies as wheels; check `bpy.app.online_access` before any connection [S35]. Build and validate with `-c extension build|validate` [S35].

**Studio deployment.** `BLENDER_SYSTEM_SCRIPTS` / `_EXTENSIONS` carry shared add-ons, startup scripts and app templates; Blender ships its own Python and ignores system packages unless `--python-use-system-env` [S33].

**Helper library.** One module owns version checks and every renamed name; scripts import it (H5, opinion). Small functions that take data as arguments, not context.

**Tests.** Blender's own flags: `--background --factory-startup --debug-memory --debug-exit-on-error --python-exit-code 1` [S4]; `unittest` with argv cut at `--` [S5]. Or `pytest-blender` [S45]. Test numbers (size, count, link, bounds) first; images by threshold (F18) [S6].

**Agent control (MCP).** It runs model-written Python inside your Blender. Community server: localhost:9876, no authentication or encryption, `exec`, safe mode optional, asset and AI services, opt-in telemetry [S38]; set `DISABLE_TELEMETRY=true`, `BLENDER_MCP_SAFE_MODE=1`. Blender's own server: smaller, GPL-3, its guard blocks only quit, factory reset and `sys.exit`, and says it is not a sandbox [S40]. Safe set-up: separate account or VM with no keys or client files; never a remote bind (tunnel if needed) [S38]; work on a copy; have the agent write a script file and run it with the batch line above, so it can be read, diffed and re-run.

## 5 Rules
**Tested in Blender 4.5.10:** F1, F2, F3, F5, F6, F7, F9, F13, F14, F18. Not tested: F4 (agent bridge risk).


## 6 Lessons [S43]
| Went wrong | Fix |
|---|---|
| Build hit a syntax error, Blender exited 0, old report was read | F1 + F2 |
| A dead process's lock file made six queued jobs "finish" in seconds | Check the lock's process is alive; stop at first missing output; confirm the first job runs |
| Edit failed, render after it ran anyway | Chain edit and render with `&&`; save settings beside each render |
| Comment pasted into a one-line shader call cut the line | F10 |
| Tool given px/mm where it wanted a factor: 9 GB, no change | Reject arguments outside a sane range |
| Sampling shared one random stream, changing one part moved another's result | Seed per part |

Product examples: batch label colourways on a can; turntable stills of a shoe; size-checked assembly of a lamp from parts.

## 7 Faults
| You see | Cause | Fix |
|---|---|---|
| `poll() failed, context is incorrect` | Operator needs other context [S9] | Data call or `temp_override` |
| Exit 0, nothing made | No exit-code flag, flag after `-P`, error in a handler or driver, or cancelled operator | F1, F2, check return set |
| Old values read back | Not yet evaluated [S10] | `view_layer.update()` |
| Modifier result missing | Read original data | `evaluated_get` |
| Random crash after adding items or `mode_set` | Dead reference [S8] | Re-fetch by index or name |
| `KeyError: "Principled BSDF"` | Translated or renamed node [S26] | By type |
| Script output overwritten by file | File argument after `-P` [S2] | Reorder |
| `ReferenceError` / wrong object after import | Name lookup | Diff `set(bpy.data.objects)` before and after [unsourced] |
| UI frozen during loop | Script blocks redraw [S10] | Modal operator or timers |

## 8 Engines and sources
 Known-answer tests T1 to T3.
**5.x:** bundled Python 3.13 from 5.1 [S20]; `bpy` wheel 5.3.1 needs Python 3.13 [S42]; node, action, render-pass and property names change, chapter 30.

## Sources
- [S1] Manual, scripting security, https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/advanced/scripting/security.rst
- [S2] Manual, command line render, https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/advanced/command_line/render.rst
- [S3] Argument code, https://raw.githubusercontent.com/blender/blender/blender-v4.5-release/source/creator/creator_args.cc
- [S4] Test config, https://raw.githubusercontent.com/blender/blender/blender-v4.5-release/tests/CMakeLists.txt
- [S5] API test file, https://raw.githubusercontent.com/blender/blender/blender-v4.5-release/tests/python/bl_pyapi_prop_array.py
- [S6] Render report, https://raw.githubusercontent.com/blender/blender/blender-v4.5-release/tests/python/modules/render_report.py
- [S8] Crash gotchas, https://raw.githubusercontent.com/blender/blender/blender-v4.5-release/doc/python_api/rst/info_gotchas_crashes.rst
- [S9] Operator gotchas, https://raw.githubusercontent.com/blender/blender/blender-v4.5-release/doc/python_api/rst/info_gotchas_operators.rst
- [S10] Internal data gotchas, https://raw.githubusercontent.com/blender/blender/blender-v4.5-release/doc/python_api/rst/info_gotchas_internal_data_and_python_objects.rst
- [S12] 4.0 Python notes, https://projects.blender.org/blender/blender-developer-docs/raw/branch/main/docs/release_notes/4.0/python_api.md
- [S13] Depsgraph example, https://raw.githubusercontent.com/blender/blender/blender-v4.5-release/doc/python_api/examples/bpy.types.Depsgraph.1.py
- [S14] foreach_get example, https://raw.githubusercontent.com/blender/blender/blender-v4.5-release/doc/python_api/examples/bpy.types.bpy_prop_collection.foreach_get.py
- [S19] Blender 5.0 Python notes, https://projects.blender.org/blender/blender-developer-docs/raw/branch/main/docs/release_notes/5.0/python_api.md
- [S20] Blender 5.1 Python notes, https://projects.blender.org/blender/blender-developer-docs/raw/branch/main/docs/release_notes/5.1/python_api.md
- [S26] Bug, translated node names (3.4), https://projects.blender.org/blender/blender/issues/104145
- [S33] Manual, deployment, https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/advanced/deploying_blender.rst
- [S34] Manual, arguments and environment, https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/advanced/command_line/arguments.rst
- [S35] Manual, extensions, https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/advanced/extensions/getting_started.rst , https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/advanced/extensions/addons.rst , https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/advanced/extensions/python_wheels.rst
- [S38] ahujasid/blender-mcp README and addon.py (main, commit not recorded), https://github.com/ahujasid/blender-mcp
- [S40] Blender Lab MCP, GPL-3, https://projects.blender.org/lab/blender_mcp (its readme and weak_sandbox file)
- [S42] PyPI bpy, https://pypi.org/project/bpy/
- [S43] Own notes or measurement, no public link
- [S44] Node interface code, https://raw.githubusercontent.com/blender/blender/blender-v4.5-release/source/blender/makesrna/intern/rna_node_tree_interface.cc
- [S45] pytest-blender README, BSD-3, https://github.com/mondeja/pytest-blender
- [S51] Factory preferences and RNA, https://raw.githubusercontent.com/blender/blender/blender-v4.5-release/release/datafiles/userdef/userdef_default.c ; https://raw.githubusercontent.com/blender/blender/blender-v4.5-release/source/blender/makesrna/intern/rna_userdef.cc
- [S52] Startup code, https://raw.githubusercontent.com/blender/blender/blender-v4.5-release/source/blender/windowmanager/intern/wm_init_exit.cc ; https://raw.githubusercontent.com/blender/blender/blender-v4.5-release/source/creator/creator_args.cc

