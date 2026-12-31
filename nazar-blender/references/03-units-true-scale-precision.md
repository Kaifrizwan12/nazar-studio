# 03 · Units, true scale, precision
Manual sections answered: Transform, Empties. Versions: 4.5 LTS; the lens and ray lines are the same in 5.0, 5.1, 5.2 and main [S24]. 5.2 LTS is the newest release whose notes were read.

## 1 What it is for
Decide the unit once, before the first part. Lens blur, lamp power, fog, soft materials and physics all read raw scene units, and nothing warns you.
**Unit Scale (Scene > Units) changes only the numbers shown on screen** [S05]. It never repairs a wrong scale.

| Choose | When |
|---|---|
| **Metres, true size** (0.04 = 40 mm) | Default for new work: bottles, shoes, phones, furniture, rooms. Real f-stops, real watts, physics in range |
| **1 unit = 1 mm** | An existing mm project, or CAD data that arrives in mm. It is not more exact than metres (tested). Needs the table in part 4 |
| Never | Two unit systems in one scene, or an object scaled to 0.001 to "fix" an import |

## 2 How it works
- **Lens blur** (tested to 1 %)**.** Cycles sizes the opening as lens x 0.001 / (2 x f-stop) and uses the result as scene units [S01]. In metres that is right: 100 mm at f/8 gives 0.00625 m. At 1 unit = 1 mm the opening becomes 0.00625 mm, 1,000 times too small, and everything is sharp.
- **Lamps.** Point, spot and area lamps are in watts [S21], spread over the lamp's area in units squared [S20]. Size x 1,000 means power x 1,000,000 for the same picture. Sun, sky picture and emission surfaces do not change.
- **Inside materials.** Fog and absorption density count per unit: density halves when the size doubles [S27]. The Principled scatter scale starts at 0.05 units [S23]: 50 mm in metres, 0.05 mm in a mm scene.
- **Number accuracy is relative.** Blender stores 32-bit floats. Steps: about 1/1,048,576 unit up to 10 units, 1/131,072 up to 100, 1/16,384 up to 1,000 [S06]. A 40 mm part is equally exact as 0.04 or 40. "Millimetres are more accurate" is false.
- **Tiny gaps in metres are safe.** Cycles moves some ray starts by a fixed 1/65,536 unit near the origin [S02, S03], which would be 0.015 mm in metres. Measured, it does no harm: a card 0.0005 to 0.05 mm above a plate gives the same shadow in metres and in mm, and clear sheets of 0.002 to 0.15 mm pass 92.2 % of the light in both.

- **What does need room is two faces on one plane:** give them a step of 1e-5 of the size (0.0002 mm on a 20 mm part) in either unit.

## 3 Steps
**By hand**
1. Units: Metric, length in millimetres for display, Unit Scale 1.0 (metres) or 0.001 (display of a mm scene).
2. Import one part; measure one known size with the Measure tool, snapping on (hold Ctrl) [S32].
3. Origin where the part turns or stands: hinge axis, wheel centre, foot of the bottle. Snapping, rotation and Array with an object all use it [S32].
4. Apply rotation and scale. Applying location moves the origin to the world origin [S29]: do not apply it to parts that must turn.
5. Group moving assemblies under an Empty: it has no surface and is never rendered [S32]. One Empty per axis, named for the part. Empties also hold reference pictures: set Depth Front and low opacity to trace.
6. Camera near clip: the data default is 0.1 unit [S22]. In metres, a macro camera nearer than 100 mm cuts the product away (tested: a plate at 80 mm vanishes): set 0.001. In mm, the far clip of 1,000 is only 1 m: raise it.
7. Move the product to the world origin before a close-up; never build at site or CAD coordinates.

**By script (run in 4.5.10)** · API: https://docs.blender.org/api/4.5/bpy.types.Mesh.html
```python
import bpy
from mathutils import Matrix

MM = 0.001            # scene in metres; use 1.0 when 1 unit = 1 mm
UNIT_M = 1.0          # metres per scene unit; use 0.001 for a mm scene

def set_lens(cam, focal_mm, fstop, focus_units):
    cam.data.lens = focal_mm
    d = cam.data.dof
    d.use_dof = True
    d.aperture_fstop = fstop * UNIT_M      # f/8 becomes 0.008 in a mm scene
    d.focus_distance = focus_units         # scene units
    cam.data.clip_start = 0.001 / UNIT_M   # 1 mm

def set_lamp(lamp, watts):
    lamp.data.energy = watts if lamp.data.type == 'SUN' else watts / UNIT_M ** 2

def bake_scale(ob):
    """Scale into the mesh, no operator, works without a window."""
    me = ob.data
    if me.users > 1:
        me = ob.data = me.copy()
    s = ob.scale.copy()
    me.transform(Matrix.Diagonal((*s, 1.0)))
    if s.x * s.y * s.z < 0:
        me.flip_normals()
    ob.scale = (1, 1, 1)

def gate(obs, size_mm, tol=0.001):
    """size_mm: {name: (x, y, z)} from the numbers file."""
    bad = []
    for ob in obs:
        if any(abs(v - 1) > 1e-6 for v in ob.scale):
            bad.append((ob.name, 'scale', tuple(ob.scale)))
        want = size_mm.get(ob.name)
        if want:
            got = [v / MM for v in ob.dimensions]
            if any(abs(g - w) > max(0.01, tol * w) for g, w in zip(got, want)):
                bad.append((ob.name, 'size', got, want))
    return bad            # stop the job when not empty
```
`ob.dimensions` is the box along the part's own axes: compare parts in their built pose.

## 4 Settings when 1 unit = 1 mm
| Setting | Value | Why |
|---|---|---|
| F-stop | real x 0.001 (f/8 = 0.008) | S01. The slider stops at 0.1: type it or script it |
| Focus distance | mm | scene units |
| Point, spot, area power | real watts x 1,000,000 | S20 |
| Sun, sky, emission strength | unchanged | no area in the sum |
| Volume density | metre value / 1,000 | S27 |
| Principled scatter Scale | depth in mm, e.g. 0.5 | S23 |
| Merge, bevel, displacement distances | in mm | raw units |
| Camera clip | 1 to 5,000 | S22 |
| Rigid bodies | simulate a metre copy | next line |

**Physics:** the manual calls small objects unstable and asks for at least 20 cm; Unit Scale is ignored [S28, S05]. For small goods, simulate a copy 10 times larger, bake, and copy the poses back. Falling then looks slower, which does not matter for a still. [unsourced: the factor 10]

## 5 Rules
**Tested in Blender 4.5.10:** M01, M02, M03, M04, M15. Not tested: M20 (one numbers file).

M01 (step between end planes), M02 (f-stop), M03 (unit change), M04 (float accuracy), M15 (apply scale), M20 (one numbers file): see our research notes (not in the kit).
Extra: write the unit into the numbers file and into every export. USD reads a missing unit as centimetres (0.01) and says the person assembling must correct it [S62].

## 6 Lessons from real work
| What went wrong | Evidence | What fixed it |
|---|---|---|
| Every "f/16" close-up was sharp from front to back; looks were approved that could not exist | scene in mm, real f-stops typed in; Unit Scale changed nothing (P02) | f-stop x 0.001 |
| A picture used an older, simpler version of a part: right name, wrong shape | loose-parts picture (P02) | compare sizes with the locked export before use |
| An old box script pushed parts through a door | the shared size file had moved on (P02) | keep a script together with the sizes of its day |
| Two ends on one plane speckled at size 1 and size 40 | own test  | step of 1e-5 of the size |

## 7 Faults
| You see | Cause | Fix |
|---|---|---|
| No blur at any f-stop | mm scene, real f-stop | x 0.001 |
| Everything a blur | f-stop corrected in a metre scene | use the real number |
| Black picture after import | lamp watts from metres in a mm scene | x 1,000,000 |
| Glass or liquid nearly black, or colourless | density not converted | /1,000 or x 1,000 |
| Product sliced open near the camera | near clip | 0.001 m |
| Wall thicker on one side | non-uniform scale under Solidify [S30] | bake scale |
| Import 1,000 or 25.4 times off | CAD mm or inch read as metres | scale once, bake, run the gate |
| Shimmer, stepped surfaces far out | product far from the origin | move it to 0,0,0 |
| Wax or skin glows through, or looks like paint | scatter depth in the wrong unit | set real depth |

**Three products:** perfume bottle, 110 mm: metres, no corrections. Ring with 0.02 mm setting gaps: metres too, gaps at their true size. Armchair, 900 mm: metres; mm would mean lamps in tens of millions of watts.

## 8 Engines and sources
E1 mesh gate, E3 facets from pixels. Tests run: the unit table holds to 0.0003 %; the feared ray start fault does not show. Sources S01 to S06, S20 to S32, S62.

## Sources
- [S01] Cycles camera export, Blender 4.5 LTS branch, Apache-2.0. https://github.com/blender/blender/blob/blender-v4.5-release/intern/cycles/blender/camera.cpp . Line 241: aperture size = lens x 0.001 / (2 x f-stop). No unit scale in the aperture code.
- [S02] Cycles ray offset, 4.5 LTS, Apache-2.0. https://github.com/blender/blender/blob/blender-v4.5-release/intern/cycles/kernel/bvh/util.h . Function `ray_offset`: "origin = 1.0f / 32.0f", "float_scale = 1.0f / 65536.0f"; `intersection_skip_self` compares primitive and object only.
- [S03] Cycles surface shading, 4.5 LTS, Apache-2.0. https://github.com/blender/blender/blob/blender-v4.5-release/intern/cycles/kernel/integrator/shade_surface.h . `integrate_surface_ray_offset`: "precision issues can still cause neighboring triangles to be hit".
- [S05] Blender 4.5 manual, Scene properties, Units (CC-BY-SA 4.0). https://docs.blender.org/manual/en/4.5/scene_layout/scene/properties.html . "This only influences the values displayed in the user interface and not how things behave internally."
- [S06] Blender 4.5 manual, Working Limits. https://docs.blender.org/manual/en/4.5/advanced/limits.html . Table: at 10 units 1/1,048,576; at 100 units 1/131,072; at 1,000 units 1/16,384.
- [S20] Cycles lamp export and lamp area, 4.5 LTS, Apache-2.0. https://github.com/blender/blender/blob/blender-v4.5-release/intern/cycles/blender/light.cpp and https://github.com/blender/blender/blob/blender-v4.5-release/intern/cycles/scene/light.cpp . Strength = colour x energy x 2^exposure; `invarea = 1 / area`, area in scene units squared.
- [S21] Blender 4.5 manual, Light objects, "Power of Lights". https://docs.blender.org/manual/en/4.5/render/lights/light_object.html . "The power of point lights, spot lights, and area lights is specified in Watts."
- [S22] Camera defaults, 4.5 LTS (GPL, read only). https://github.com/blender/blender/blob/blender-v4.5-release/source/blender/makesdna/DNA_camera_defaults.h . clip start 0.1, clip end 1000.
- [S23] Principled BSDF node source, 4.5 LTS (GPL, read only). https://github.com/blender/blender/blob/blender-v4.5-release/source/blender/nodes/shader/nodes/node_shader_bsdf_principled.cc . "Subsurface Scale" default 0.05.
- [S24] Same Cycles lines in the 5.0, 5.1, 5.2 branches and main, https://github.com/blender/blender/blob/main/intern/cycles/blender/camera.cpp : aperture `lens * 1e-3f`, ray offset 1/32 and 1/65536 unchanged. Seen 26 Dec 2026.
- [S27] J. Ahn and others, Alpha Invariance, arXiv 2404.02155 (2024), abstract read. https://arxiv.org/abs/2404.02155 . "the densities double when scene size is halved, and vice versa".
- [S28] Blender 4.5 manual, Rigid Body, Tips. https://docs.blender.org/manual/en/4.5/physics/rigid_body/tips.html . "Ideally, objects should be at least 20 cm in diameter."
- [S29] Blender 4.5 manual, Apply. https://docs.blender.org/manual/en/4.5/scene_layout/object/editing/apply.html . "modifiers and constraints may depend on object transformation"
- [S30] Blender 4.5 manual, Solidify. https://docs.blender.org/manual/en/4.5/modeling/modifiers/generate/solidify.html . "If the object has a non-uniform scale, the thickness will vary on different sides of the object."
- [S32] Blender 4.5 manual: Mesh clean-up, Mesh Analysis, Origin, Snapping, Measure, Empties. https://docs.blender.org/manual/en/4.5/modeling/meshes/editing/mesh/cleanup.html , https://docs.blender.org/manual/en/4.5/modeling/meshes/mesh_analysis.html , https://docs.blender.org/manual/en/4.5/scene_layout/object/origin.html , https://docs.blender.org/manual/en/4.5/editors/3dview/controls/snapping.html , https://docs.blender.org/manual/en/4.5/editors/3dview/toolbar/measure.html , https://docs.blender.org/manual/en/4.5/modeling/empties.html
- [S62] OpenUSD API, Encoding Stage Linear Units. https://openusd.org/dev/api/group___usd_geom_linear_units__group.html . "it is the assembler's responsibility to apply suitable correctives"; missing value reads as 0.01.

