# 17 Camera
[S#] = the list at the end. P-date = studio project log. Scripts: run in 4.5.10. Versions: 4.5 LTS; newest is 5.3, LTS 5.2 [S46].

## 1 What for, and when not
Set viewpoint, framing, sharpness and frame shape. For a picture that must join a photograph, solve the camera from the photo (ch 18). Flat artwork (dielines, label proofs): use Orthographic, not a long lens [S4].

## 2 How it works
- **Distance sets perspective.** Focal length and sensor only crop it [S9].
- **Cycles is a thin lens.** Aperture radius = lens_mm / 1000 / (2 x fstop), in scene units; the scene unit scale is not used [S1][S2].
- **No diffraction** exists in a ray tracer: a small aperture is free and gives any depth [unsourced].
- **Shift** moves the frame over the same projection: verticals stay parallel; rotating makes them converge [S4][S5]. Shift is measured in the fitted (longer) side [S3].
- **Real macro:** effective f-number N(1+m/P); m = size on sensor / real size, P = pupil magnification [S6][S7].

## 3 Steps
By hand: set scene units -> set sensor and Sensor Fit -> place camera at the chosen distance -> choose focal length until the product fills the target share -> aim; finish framing with Shift -> Depth of Field on, focus object = an empty on the plane that must be sharp -> f-stop converted for units -> turn on passepartout and guides [S4] -> mask pass (ch 18) -> low-res preview.

```python
# run in 4.5.10
import bpy, mathutils
sc = bpy.context.scene
cam = bpy.data.cameras.new("cam"); ob = bpy.data.objects.new("cam", cam)
sc.collection.objects.link(ob); sc.camera = ob
cam.sensor_fit = 'HORIZONTAL'; cam.sensor_width = 36.0
cam.lens = 100.0
M_PER_UNIT = sc.unit_settings.scale_length      # 0.001 if 1 unit = 1 mm
# caution: many mm scenes leave scale_length at 1.0; then set 0.001 by hand
def place(target, distance, az, el):
    d = mathutils.Vector((0,-1,0))
    d.rotate(mathutils.Euler((-el,0,az),'XYZ'))
    ob.location = target + d*distance
    ob.rotation_euler = (-d).to_track_quat('-Z','Y').to_euler()
def dof(focus_obj, real_N):
    cam.dof.use_dof = True
    cam.dof.focus_object = focus_obj
    cam.dof.aperture_fstop = real_N * M_PER_UNIT
```
Fill share by script:
```python
# run in 4.5.10
from bpy_extras.object_utils import world_to_camera_view as w2c
def fill(objs):
    bpy.context.view_layer.update()
    pts = [w2c(sc, sc.camera, o.matrix_world @ v.co) for o in objs for v in o.data.vertices]
    return (max(p.x for p in pts)-min(p.x for p in pts),
            max(p.y for p in pts)-min(p.y for p in pts))
```

## 4 Settings
| Setting | Value | Why / cost | Stops working |
|---|---|---|---|
| Aperture F-Stop | real N_eff x metres per unit (mm scene: x0.001) | else everything is sharp (b, S1 + P-12-17) | EEVEE not checked |
| Focus | object/empty, not typed distance [S4] | survives camera moves | |
| Sensor Fit | Horizontal or Vertical, never Auto when you compute crops or shift [S4] | Auto uses the longer side: turning 800 x 600 to 600 x 800 moves the product from 47 to 63 % of the width (tested) | |
| Sensor | 36 mm wide unless matching a camera | | matching: use the real camera's [S43] |
| Focal length | 80-105 mm (36 mm sensor) as a studio start for tabletop [unsourced habit]; small-screen use: longer [S10, one study] | longer = camera further, fewer visible sides | interiors, rooms: 24-50 [unsourced] |
| Shift | for reframing and keeping verticals upright | off-axis stretch at large values [unsourced] | cannot reveal a hidden side |
| Fill | shop listing main image: 75-90 % of the frame [S42] | platform rule, check the platform | art pictures |
| Safe areas | on for video; action and title margins; Center-Cut for other aspects; Blender defaults follow EBU [S4] | | social apps have own overlays: take from the app |
| Guides | thirds, center, diagonal, golden, harmony [S4] | framing aids only, no quality gate | |
| Orthographic | dielines, technical views; shift equals a camera move [S4] | no perspective cue | product hero shots |
| Panoramic / Custom (OSL) | environment plates, lens effects; Cycles only [S4] | | 5.0 changed OSL camera aperture coordinates [S45] |
| Blades | 0 round; 6-9 only when out-of-focus highlights show [unsourced] | | |

### Depth of field and macro (real cameras; also the target look)
- Stacking step: 0.0022 N^2 (m+1)^2 / m^2 mm, many use 0.7 of it [S7]. 1:1 at f/8: 0.56 mm; 2:1: 0.32 mm.
- Working stacks use about f/8-f/11 per frame to avoid diffraction [S11][S12]; a bottle single frame at f/16 [S12].
- In Cycles do not stack: close the aperture until the part that must be sharp is sharp. Photo-realism needs some falloff: keep real N_eff in a believable range (f/8-f/32 effective) [unsourced].
- Matching a real macro lens: lens = f(1+m) for the framing, f-stop = N_eff (tested: blur within 5 % of a real lens; with the real lens and f-stop typed in it is 15 % or more too small).

### Camera families for a product set
One rig file holds named cameras (front, 3/4, top, detail) with the same sensor, focal length and height rule, so sizes and perspective agree across bottle, shoe and phone. Detail pictures are windows of these (ch 18 E1), not new cameras [unsourced practice; window maths S3].

## 5 Rules
| Rule | Proof |
|---|---|
| Set distance first; focal length frames | a: S9, S10 (matched focal object by dollying); tested: 35 against 85 mm from one spot, same shape |
| Reframe an approved view by shift and sensor only | a: S4, S5; tested; P-12-23 (moved camera changed reflections) |
| Convert f-stop by metres per unit | b: S1/S2, tested |
| Detail at full size = window from the same camera, f-stop and lens kept | b: S3, tested: within noise of the full frame, a longer lens is 10 % off |
| Effective f-number N(1+m/P) for real macro numbers | a: S6, S7; tested within 5 % |
HUNCH: longer lens for pictures seen small (one study [S10]).

## 6 Lessons
| Wrong | Evidence | Fix |
|---|---|---|
| Every "f/16" macro was sharp front to back | mm scene, P-12-17 | x0.001; test a point 10 mm off focus must blur |
| Reframing by moving the camera put a grey patch on a clear cover and flattened highlights | P-12-23 | lens shift from the same point |
| Frame height computed from the full sensor side for a 4:5 crop: 17 % error | P-12-14 | take sensor crop from aspect first |
| Camera yaw range let the camera go under the object; empty render passed a geometry check | P-12-17 | bound elevation; mask pass |
| A 2x enlarged crop looked smeared | P-12-24 | render the window at its own size |

## 7 Faults
| You see | Cause | Fix |
|---|---|---|
| No blur at any f-stop | unit scale ignored | C02 |
| Everything blurred to mush | metre maths in a metre scene left at x0.001 | factor = metres per unit |
| Verticals lean | camera tilted | level camera, shift Y |
| Framing jumps when resolution changes | Sensor Fit Auto | fix the fit axis |
| Product looks stretched near a frame edge | large shift or very short lens | move back, longer lens |
| Focus on the wrong face | focus distance to object origin | focus on an empty on the face |
| Surface-mounted text soft at one end | plane tilted to focus plane | turn product or close aperture |

## 8 Engines, sources, 5.x
E1 window camera, E7 macro numbers: our research notes (not in the kit). Cycles aperture code is the same on main [S2] as in 4.5 [S1]. 5.0: scene compositor is `scene.compositing_node_group` and many passes renamed [S33/S45], so scripts around the camera that touch passes need a version switch. 5.3: "Fix to Camera" now also carries focal length and shift [S45].

## Sources
- [S1] https://raw.githubusercontent.com/blender/blender/blender-v4.5-release/intern/cycles/blender/camera.cpp
- [S2] https://raw.githubusercontent.com/blender/blender/main/intern/cycles/blender/camera.cpp
- [S3] https://raw.githubusercontent.com/blender/blender/blender-v4.5-release/source/blender/blenkernel/intern/camera.cc
- [S4] https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/render/cameras.rst
- [S5] https://docs.unity.com/en-us/engine/6000.3/manual/cameras/physical/lens-shift.md
- [S6] https://en.wikipedia.org/wiki/F-number
- [S7] https://zerenesystems.com/cms/stacker/docs/tables/macromicrodof
- [S9] https://en.wikipedia.org/wiki/Perspective_distortion
- [S10] http://www.emilyacooper.org/pubs/2012CooperPiazza_JOV.pdf
- [S11] https://www.venuslens.net/watch-jewelry-macro-photography/
- [S12] https://fstoppers.com/post-production/why-should-perform-focus-stacking-your-next-product-photoshoot-633351
- [S33] https://developer.blender.org/docs/release_notes/5.0/python_api/ and /rendering/
- [S42] https://support.google.com/merchants/answer/6324350
- [S43] manual 4.5, motion tracking: https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/movie_clip/tracking/clip/introduction.rst , https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/movie_clip/tracking/clip/toolbar/solve.rst , https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/movie_clip/tracking/clip/toolbar/track.rst
- [S45] https://developer.blender.org/docs/release_notes/5.2/ and /5.3/ (cycles, motion_tracking, animation_rigging, python_api)
- [S46] Release dates 5.2 LTS (July 2026), 5.3 (Nov 2026) from blender.org search results; developer index refused

