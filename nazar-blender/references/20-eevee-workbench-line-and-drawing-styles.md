# 20 EEVEE, Workbench, line and drawing styles
[Sn] = the list at the end. 4.5 LTS; 5.x differences at the end. Scripts not run.

## 1 What it is for
| Picture | Use | Not |
|---|---|---|
| Final product still, clear or polished parts | Cycles (ch. 19) | EEVEE |
| Fast look and motion previews, rough opaque products (furniture, shoe upper, carton) | EEVEE | |
| Form check, part colours, clay | Workbench, or Cycles clay with no GPU | EEVEE |
| Line drawing inside a render (manual page, pack side) | Freestyle | |
| Editable or vector lines, hidden lines, exploded view | Grease Pencil Line Art | Freestyle |
| Flat or toon illustration | EEVEE Shader to RGB | Cycles |

## 2 How it works
- **EEVEE** rasterises: it finds what the camera sees, then estimates light with maps, probes and screen tracing [S1]. It is not a path tracer and Cycles stays more accurate. GPU only (OpenGL 4.3 or newer) [S1][S12].
- **Workbench** draws with its own studio light, MatCap or flat colour; scene lights and node materials are not used [S14].
- **Freestyle** builds a map of mesh edges at render time and strokes them; the strokes are rendered by the scene's engine [S13][S16].
- **Line Art** is a Grease Pencil modifier that computes visible and hidden edges from the camera and writes strokes [S17]. The strokes are drawn by the GPU, even in a Cycles render [S10].
- **Grease Pencil** is an object made of points joined into strokes, held in layers, with its own materials [S18].

## 3 Steps
### EEVEE from a Cycles scene
1. Duplicate the scene; switch engine. 2. Turn on Raytracing (Screen-Trace) [S3]. 3. Give every clear or thin part a Thickness (object units; Slab for flat panes, Sphere for round bodies) [S4]. 4. Glass: material Render Method Dithered with Raytraced Transmission; Blended cannot ray trace [S1][S4]. 5. Add a volume probe round the product and bake; add a plane probe for a mirror floor [S4]. 6. Compare beside the Cycles render before using it for anything.
### Clay view
With a GPU: Workbench, Single colour, Studio light in World Space, Cavity World, Shadow on [S14]. Without: Cycles with `view_layer.material_override` = a 0.5 grey rough material [S50].
### Freestyle drawing
1. Render > Freestyle on. 2. View Layer > Freestyle: set Crease Angle; one Line Set per line weight (silhouette and border thick, crease thin) [S16]. 3. "As Render Pass" to composite over white [S16]. 4. Thickness mode Relative if more than one output size [S16].
### Line Art and SVG
1. Add > Grease Pencil > Scene, Collection or Object Line Art [S18]. 2. Edge types: Contour, Crease, Intersections, Material Borders, Edge Marks [S17]. 3. Hidden lines: a second modifier with Occlusion level 1, plus the Dash modifier (dashed outline, never filled) [S17][S18]. 4. Export SVG or PDF from the interface [S20].
### Grease Pencil by hand
Add Blank or Stroke; Draw mode needs a keyframe; Edit and Sculpt adjust points; Multiframe edits several keys at once; layers mask layers; visual effects (Blur, Glow, Pixelate, Rim, Shadow, Swirl, Wave, Flip, Colorize) act on the whole object and are meant mainly for preview, the compositor is more precise [S18].

```python
# not run. https://docs.blender.org/api/4.5/
import bpy
sc, vl = bpy.context.scene, bpy.context.view_layer
V = bpy.app.version
def engine(name):
    if name == 'EEVEE':
        name = 'BLENDER_EEVEE_NEXT' if (4, 2) <= V[:2] < (5, 0) else 'BLENDER_EEVEE'
    sc.render.engine = name
def clay_workbench():
    engine('BLENDER_WORKBENCH')
    s = sc.display.shading
    s.light, s.color_type, s.single_color = 'STUDIO', 'SINGLE', (0.5, 0.5, 0.5)
    s.show_cavity, s.cavity_type, s.show_shadows = True, 'WORLD', True
def clay_cycles():
    m = bpy.data.materials.new('clay'); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (0.18, 0.18, 0.18, 1)
    b.inputs['Roughness'].default_value = 0.7
    engine('CYCLES'); vl.material_override = m
def freestyle(crease_deg=134):
    import math
    sc.render.use_freestyle = vl.use_freestyle = True
    sc.render.line_thickness_mode = 'RELATIVE'
    fs = vl.freestyle_settings
    fs.crease_angle = math.radians(crease_deg)
    ls = fs.linesets[0] if fs.linesets else fs.linesets.new('outline')
    ls.select_silhouette = ls.select_border = ls.select_crease = True
```

## 4 Settings
| Setting | Value | Why | Cost / limit |
|---|---|---|---|
| EEVEE Render Samples | raise until edges and soft shadows stop changing | temporal anti-aliasing, sample based [S3] | time |
| Raytracing Method | Screen-Trace | else probes only [S3] | only sees the frame |
| Fast GI Threshold | 1 traces every surface | rough surfaces otherwise use the approximation [S3] | slower |
| Shadow rays, steps | up if noisy or hard | [S3] | time |
| Overscan | on if reflections die at the frame edge | [S1] | memory |
| DOF Jitter Camera | on for true bokeh | sample based, more accurate than blur [S3] | samples = 3(r^2+r)+1 |
| Motion blur Steps | more for spinning parts | each step re-evaluates the scene [S3] | time |
| Workbench AA | 8-32 for thin parts | [S14] | small |
| Line Art Use Cache | on with several modifiers in one stack | else each repeats occlusion [S17] | fewer options |

## 5 Rules
R05, R09, R10, R11, R12, R13, R14, R17. Also from our own project: ghost or reference parts in a drawing are dashed outlines, never filled, and 3D parts are judged in 3D [S52].

## 6 Lessons
- A reference outline drawn filled read as a real part; a flat sketch of parts passing under other parts read as a clipping fault; flat 2D drawings of 3D hardware never read as real [S52]. Fix: dashed ghost, judge the form on the 3D model (clay).
- Nothing yet from EEVEE use of our own.

## 7 Faults
| You see | Cause | Fix |
|---|---|---|
| "Cannot initialize the GPU" | no supported GPU context [S10] | Cycles; update driver |
| Reflections vanish near the frame edge | screen space [S1] | overscan; probe |
| Object behind another missing from reflection | one depth layer [S1] | probe, or Cycles |
| Light leaks through a thin wall | shadow map limit [S1] | give thickness; lower shadow Resolution Limit |
| Glass shows only the world | Blended, or Raytraced Transmission off [S4] | Dithered + on |
| Liquid inside a bottle invisible | one refraction only [S1] | Cycles |
| Anisotropic metal, Toon, Sheen, Bevel node differ | unsupported or crude in EEVEE [S2] | Cycles, or bevel in geometry |
| Volume casts no shadow on solids, absent in reflections | limits [S1] | Cycles |
| Spot Size does not soften the cone; area Spread ignored | [S1] | other lamp setup |
| Lines missing where parts cross | Freestyle [S16] | Line Art Intersections |
| Lines look thinner at a larger size | Absolute thickness [S16] | Relative |
| GP export fails from a script with `-b` | operator polls for a window [S20], not tested | export in the interface; T2 |
| Gems or panes pop in animation | blended sorting is per object [S4] | Dithered |

Only 14 geometry-node attributes, 8 custom object properties per material, 128 sphere probes, 16 plane probes; perspective and orthographic cameras only in 4.5 [S1].

## 8 Engines, sources, versions
Engines: our research notes (not in the kit) E3 (edges from depth and normals), E4 (XDoG ink look), E5 (cool to warm technical shade). Sources at the end.
| Version | Change |
|---|---|
| 4.3 | Grease Pencil rewritten, old API gone; some features removed [S19] |
| 4.5 | GP render pass and supersampled anti-aliasing; frame duration disabled from 4.5.16 [S19]; Vulkan optional [S5] |
| 5.0 | engine id `BLENDER_EEVEE`; View Layer overrides in EEVEE; GP motion blur; SVG export of curve types [S6][S19] |
| 5.1 | Raycast node (screen space in EEVEE), line and X-ray effects in shaders [S7] |
| 5.2 | screen-space tracing and Fast GI rebuilt; some scenes darker; Far Thickness gone [S8] |
| 5.3 | Vulkan default on Windows and Linux; panoramic cameras; Material Lighting nodes [S9] |
Never change version inside one product set; the same scene can look different.

## Sources
- [S1] EEVEE limitations, https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/render/eevee/limitations/limitations.rst
- [S2] EEVEE node support, https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/render/eevee/limitations/nodes_support.rst
- [S3] EEVEE sampling, raytracing, DOF, motion blur, https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/render/eevee/render_settings/sampling.rst , https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/render/eevee/render_settings/raytracing.rst , https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/render/eevee/render_settings/depth_of_field.rst , https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/render/eevee/render_settings/motion_blur.rst
- [S4] EEVEE materials, light probes, https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/render/eevee/material_settings.rst ; https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/render/eevee/light_probes/volume.rst
- [S5] 4.5 EEVEE notes, https://projects.blender.org/blender/blender-developer-docs/raw/branch/main/docs/release_notes/4.5/eevee.md
- [S6] 5.0 EEVEE notes, https://projects.blender.org/blender/blender-developer-docs/raw/branch/main/docs/release_notes/5.0/eevee.md
- [S7] 5.1 EEVEE notes, https://projects.blender.org/blender/blender-developer-docs/raw/branch/main/docs/release_notes/5.1/eevee.md
- [S8] 5.2 EEVEE notes, https://projects.blender.org/blender/blender-developer-docs/raw/branch/main/docs/release_notes/5.2/eevee.md
- [S9] 5.3 EEVEE notes, https://projects.blender.org/blender/blender-developer-docs/raw/branch/main/docs/release_notes/5.3/eevee.md
- [S10] engine.cc, https://raw.githubusercontent.com/blender/blender/blender-v4.5-release/source/blender/render/intern/engine.cc
- [S12] gl_backend.cc, https://raw.githubusercontent.com/blender/blender/blender-v4.5-release/source/blender/gpu/opengl/gl_backend.cc
- [S13] Freestyle stroke renderer, https://raw.githubusercontent.com/blender/blender/blender-v4.5-release/source/blender/freestyle/intern/blender_interface/BlenderStrokeRenderer.cpp
- [S14] Workbench pages, https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/render/workbench/lighting.rst , https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/render/workbench/color.rst , https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/render/workbench/options.rst , https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/render/workbench/sampling.rst
- [S16] Freestyle pages, https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/render/freestyle/introduction.rst , https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/render/freestyle/render.rst ; https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/render/freestyle/view_layer/freestyle.rst
- [S17] Line Art modifier, https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/grease_pencil/modifiers/generate/line_art.rst
- [S18] Grease Pencil pages, https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/grease_pencil/introduction.rst , https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/grease_pencil/structure.rst , https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/grease_pencil/primitives.rst , https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/grease_pencil/multiframe.rst ; https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/grease_pencil/visual_effects/introduction.rst
- [S19] GP notes 4.3-5.3, https://projects.blender.org/blender/blender-developer-docs/raw/branch/main/docs/release_notes/<version>/grease_pencil.md
- [S20] GP export operator, https://raw.githubusercontent.com/blender/blender/blender-v4.5-release/source/blender/editors/io/io_grease_pencil.cc
- [S50] Python API 4.5 (names checked on the pages), https://docs.blender.org/api/4.5/
- [S52] Own notes or measurement, no public link

