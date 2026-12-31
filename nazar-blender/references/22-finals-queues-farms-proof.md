# Chapter 22: finals, queues, farms, proof
Blender 4.5 LTS.

## 1. What for, when not
Any render nobody will watch: finals, night lines, sequences, parts joined later. A single quick picture needs only R01/R02.

## 2. How it works
A final is a job: inputs (blend, scripts, textures, switches, Blender version) -> output. It is trusted only if (a) this run wrote it, (b) the run reported no error, (c) its settings file can remake it. Blender itself gives none of the three.

## 3. Steps
1. Freeze recipe: settings file + hashes. 2. Dry run: every input exists. 3. Memory test (final size, all passes, 1 sample). 4. Time test (two sample counts). 5. Queue: one job at a time. 6. Gate each output against the approved picture. 7. Log, move to finals.

By hand: Output properties (folder, format, Overwrite, Placeholders), then Render Animation; command line `blender -b scene.blend --python-exit-code 1 -P job.py -- args` (order matters: options run left to right [S9]).

Job wrapper (run; `bpy.app` https://docs.blender.org/api/4.5/bpy.app.html, `bpy.ops.render` https://docs.blender.org/api/4.5/bpy.ops.render.html):
```python
# outside Blender
import os, re, subprocess, time, shutil
BAD = re.compile(r'Traceback|^Error|out of memory|No space left|restricted access|expression failed', re.M | re.I)
def run(cmd, out, log, min_free=2e9):
    if shutil.disk_usage(os.path.dirname(out) or '.').free < min_free: return 'disk'
    if os.path.exists(out): os.replace(out, out + '.old')
    t0 = time.time()
    with open(log, 'w') as f: rc = subprocess.run(cmd, stdout=f, stderr=subprocess.STDOUT).returncode
    if rc != 0: return 'exit %d' % rc
    if BAD.search(open(log, errors='replace').read()): return 'log'
    if not os.path.exists(out) or os.path.getmtime(out) < t0 - 2: return 'missing'
    return 'ok'          # then open the image and compare
```
Tune BAD on a clean log first (some warnings contain "Error").
Settings file, inside Blender (run in 4.5.10):
```python
import bpy, json, sys, os
def dump(path, extra):
    sc = bpy.context.scene
    grab = lambda o: {p.identifier: getattr(o, p.identifier) for p in o.bl_rna.properties
                      if p.type in {'BOOLEAN','INT','FLOAT','STRING','ENUM'} and not getattr(p,'is_array',False) and p.identifier != 'rna_type'}
    d = dict(blender=bpy.app.version_string, blend=bpy.data.filepath, argv=sys.argv,
             env={k: v for k, v in os.environ.items() if k.startswith('JOB_')},
             render=grab(sc.render), cycles=grab(sc.cycles), view=grab(sc.view_settings), extra=extra)
    json.dump(d, open(path + '.tmp', 'w'), indent=1, default=str); os.replace(path + '.tmp', path)
```
Give every switch of your scripts one prefix (JOB_) so none is lost; reject unknown ones. It does not capture lamp or material edits: hash the blend and scripts too.

Split samples and merge (run in 4.5.10: equal to one render within 1.5e-5; manual [S7]):
```python
c.use_sample_subset = True; c.samples = 2048          # same total on every part
c.sample_offset = 0; c.sample_subset_length = 1024    # part 2: offset 1024
c.use_denoising = False                               # save multilayer EXR, full float
# later:
bpy.ops.cycles.merge_images(input_filepath1=a, input_filepath2=b, output_filepath=o)
assert os.path.exists(o)                              # a failed merge raises RuntimeError (tested)
```
Why split: stop for the night, add samples to a finished noisy picture, or share between machines.

## 4. Settings
| Setting | Value | Why | Stops |
|---|---|---|---|
| Master output | 16-bit PNG or EXR, not JPEG [unsourced] | repair later | disk space |
| Overwrite | off for resume of sequences [S54] | makes only missing frames | a cut-off or empty frame is kept as it is (tested): before a restart move away every frame that is much smaller than the rest or will not open |
| Placeholders | on only when several machines share a folder | claims frames | crashed machine leaves a placeholder |
| Persistent data | on for sequences | less re-sync [S8] | RAM |
| Seed | fixed for stills; recorded always | remake | films: see 23 |
| File times | compare to job start | freshness | clock change, copied files |

## 5. Rules
**Tested in Blender 4.5.10:** R01, R02, R03, R04, R07, R11, R13. Not tested: R06 (settings file); R14 (lock file); R15 (disk check).

R01 exit code. R02 own-run output. R03 estimate. R04 memory test. R06 settings file. R07 freeze sampling. R13 no os.kill(pid,0) on Windows (it gives no error for a dead process either; tested). R14 lock with live-process check. R15 disk check. R11 sample subset.
Queue policy (project practice, two pictures or more): one job at a time (own work); retry a crash once; set a failed quality gate aside and go on; stop on a common fault (locked file changed, disk low, several failures in a row) [unsourced beyond our use].
Proof ladder, cheapest first: exists -> this run wrote it -> log clean -> opens at right size -> matches approved within a largest-local-difference limit (not only the average) -> remakes from settings file.
How others do it: Flamenco success = exit status [S45]; OpenCue adds log rules [S46]; ninja reruns when the command changed [S43]; ccache keys results by input hash [S44].

Examples: (pack range) one queue over 12 SKUs, each with its artwork hash; (phone) screen content changed -> hash changes -> only that job reruns; (jewellery) 6000 px still split in two 1024-sample parts over two nights.

## 6. Lessons
| Wrong | Evidence | Fix |
|---|---|---|
| Script error, exit 0, old numbers read as new | (own work) | delete output first; exit-code flag |
| Memory death, yesterday's picture passed all checks | (own work) | result counts only if this run wrote it |
| Disk full, one job vanished with exit 0 | (own work) | disk check per job; missing = fail |
| Extra switches not saved, layers could not be remade | (own work) | one settings file with all switches |
| Dead lock: six jobs "finished" in seconds | (own work) | check the pid is alive; stop at first missing output |
| Editing a script the queue was using broke the run | own work | edit a copy, swap between jobs |

## 7. Faults
| See | Cause | Fix |
|---|---|---|
| exit 0, no new file | error in a frame handler or driver (exit code stays 0, tested), swallowed exception, disk | R01, R02 |
| `.lock` left, nothing runs | killed queue | R14 |
| Queue dies with the terminal | child of the shell | run it as its own background job |
| Join mixes two looks | recipe changed since approval | keep the approved settings; compare a small proof first |
| Laptop slept overnight | power settings | keep-awake call while the queue runs |

## Farms and rented cards (prices seen 26 Dec 2026; recheck)
| Where | Price | Source |
|---|---|---|
| GarageFarm CPU | $0.024 / 0.036 / 0.072 per GHz-h (low / mid / high) | [S47] |
| RebusFarm | CPU 1.41 cent per GHz-h; GPU 0.53 cent per OctaneBench-h | [S48] |
| RunPod RTX 4090 | $0.89 per h | [S49] |
Cost = node hours x node GHz x rate; example from GarageFarm: 1 h on 10 nodes of 55 GHz = $13.20 [S47]. No honest per-picture figure without a benchmark frame on their machine. Before sending: ask whether your own Python runs (free farms may refuse, H07), who can read the files, when they are deleted, NDA. Not confirmed from any page read. Pack textures and test one frame first. A rented bare machine runs your scripts, but you upload, secure and stop it yourself.

## 8. Engines, sources
E1 merge, E3 log rules, E4 command hash. 5.x: EXR multi-part by default [S15] and merge.cpp reads one part (H01): test before merging. Log format changed in 5.0: retune log rules [S11]. 5.0 needs `image_settings.media_type` before `file_format` [S11].

## Manual: Render Output, section by section
| Panel | What matters for a final |
|---|---|
| Output | path (`//` = beside the blend, `####` = frame number), File Extensions, Cache Result (keeps a multilayer EXR of passes), Overwrite, Placeholders [S54] |
| Format | resolution, fps, format, colour depth; set in the settings file [S55] |
| Frame Range | start, end, step; render every Nth frame first as a preview, then Step 1 with Overwrite off [S54] |
| Post Processing | Compositing and Sequencer switches decide what is written: a leftover sequencer strip replaces your render; dither fights banding [S56] |
| Metadata | can write date, render time, frame, peak memory, host, camera into the file; only some formats. Free proof record; host name leaks, so strip before sending [S56] |
| Color Management (output) | Follow Scene or Override: an override changes the saved look without touching the scene [S54] |
| Encoding | chapter 26 |
| Stereoscopy | two cameras, two renders: double time and memory [unsourced for cost] [S56] |

## Sources
- [S7] Manual 4.5, Cycles sampling, https://docs.blender.org/manual/en/4.5/render/cycles/render_settings/sampling.html
- [S8] Manual 4.5, Cycles performance, https://docs.blender.org/manual/en/4.5/render/cycles/render_settings/performance.html
- [S9] Manual 4.5, command line arguments, https://docs.blender.org/manual/en/4.5/advanced/command_line/arguments.html
- [S11] 5.0 Python API notes, https://developer.blender.org/docs/release_notes/5.0/python_api/
- [S15] 5.0 Pipeline & I/O notes, https://developer.blender.org/docs/release_notes/5.0/pipeline_io/
- [S43] ninja manual, Apache-2.0, https://ninja-build.org/manual.html
- [S44] ccache manual, GPL-3 (idea only), https://github.com/ccache/ccache/blob/master/doc/manual.adoc
- [S45] Flamenco: commands doc, simple_blender_render.js, LICENSE GPL-3, https://flamenco.blender.org/usage/jobs-tasks-commands/commands/
- [S46] OpenCue rqd running_frame.rs, Apache-2.0, https://github.com/AcademySoftwareFoundation/OpenCue/blob/master/rust/crates/rqd/src/frame/running_frame.rs
- [S47] GarageFarm price page, https://garagefarm.net/pricing
- [S48] RebusFarm price page, https://rebusfarm.net/buy/products
- [S49] RunPod price page, https://www.runpod.io/pricing
- [S54] Manual 4.5, output properties and rendering animations, https://docs.blender.org/manual/en/4.5/render/output/properties/output.html , https://docs.blender.org/manual/en/4.5/render/output/animation.html
- [S55] Blender Python API 4.5 (RenderSettings, FModifierCycles, Keyframe, bpy.app, Lightgroups), https://docs.blender.org/api/4.5/
- [S56] Manual 4.5, metadata, post processing, stereoscopy, https://docs.blender.org/manual/en/4.5/render/output/properties/metadata.html , https://docs.blender.org/manual/en/4.5/render/output/properties/post_processing.html , https://docs.blender.org/manual/en/4.5/render/output/properties/stereoscopy/index.html

