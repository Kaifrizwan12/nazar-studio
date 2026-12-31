# Chapter 16: Light
Blender 4.5 LTS, Cycles. Sources at the end, rules L## in our research notes (not in the kit). [derived] = our own geometry, worked out here. Real-time light probes: chapter 20. Noise, clamping, denoising: chapter 19.

## 1. What for, when not
A part that looks wrong under a neutral rig has a shape or material fault: fix that first (chapters 10 to 14). A product going into a photo takes its light from the photo: chapter 18.

## 2. How it works
- Matt surfaces show how much light arrives. Polished surfaces show a picture of the lamp and of the dark room. So light metal, glass and lacquer by placing SHAPES to be mirrored, and matt parts by placing AMOUNT.
- Lamp size against distance sets softness. Shadow edge width = gap x lamp width / lamp distance [P9, P7]. Lamp 200 mm wide at 1 m: gap 2 mm gives 0.4 mm, gap 10 mm gives 2 mm (tested to 0.1 %).
- With Normalize on, a bigger lamp keeps its total power, so its reflection gets dimmer [S6]: double both sides, a quarter as bright in the mirror (tested 0.250). A lamp moved twice as far keeps its brightness in polish (1.000) and drops on rough metal (0.53 at roughness 0.6).
- Falloff: a small lamp fades with distance squared. Near side against far side = (1 + length / distance)^2: a 200 mm product, side lamp at 1 m, 1.44x; at 2 m, 1.21x [derived]. Further away = more even.
- A polished flat face shows a lamp only at the mirror direction. Card size that fills the face: face x (camera distance + card distance) / camera distance. A 100 mm face, camera at 1 m, card at 0.5 m: 150 mm card (formula tested: a card 13 % too small fills 88 %). Curved faces need longer cards.

**Lamp types** [S6, S7]
| Type | Use | Know |
|---|---|---|
| Area (rectangle, disk) | softbox, strip, window, tube: the normal product lamp | Spread small = gridded softbox. Portal option: helps interiors lit through windows, not open sets |
| Spot | beam, pool on the ground, snoot | Blend softens the cone edge only; Radius softens the shadow |
| Point | bulb, candle, hard glint | Radius is the bulb's real size |
| Sun | daylight | position does nothing, only rotation; Angle softens the shadow |
| Glowing mesh | curved cards, card with a drawn gradient | must be in a light group; can be linked in Cycles only [S1] |
| World | sky, room picture, base fill | one group for the whole world [B3]; world fog switches world light and sun off [S8] |

Watts are light output, not the number on the bulb: 800 lm LED 2.1 W, 1500 lm flood 4 W, 2500 lm tube 4.5 W, candle 0.05 W; sun 1000 clear, 500 cloudy, 200 overcast (W/m2) [S6].

## 3. Steps
**By hand**
1. True scale. Neutral grey world, low; one large soft card; middle-grey ground. Judge shape and material here.
2. Name the jobs: left edge, right edge, front face, ground, sparkle. One lamp per job, each in its own light group [F1, F2, P1]. Start with one lamp [F4]; add only for a named job.
3. Polished part: place its card by the mirror direction (script). Then place a black card beside it: the dark next to the light makes the edge.
4. Link only what must not spill: Object properties > Shading > Light Linking. Drop the parts in; the tick includes, unticking excludes; only excludes in the list = everything else is lit [S1].
5. Clear cover in front of the part? Link the cover too (L02).
6. Contact shade, then the thrown shadow.
7. Render small, read the group shares at the weak spot, change only that lamp (L19).
8. Compare every part with the last approved picture (L04). Only then mood: temperature, contrast, coloured ground.

**By script** (run in 4.5.10). API: [Light](https://docs.blender.org/api/4.5/bpy.types.Light.html), [AreaLight](https://docs.blender.org/api/4.5/bpy.types.AreaLight.html), [ObjectLightLinking](https://docs.blender.org/api/4.5/bpy.types.ObjectLightLinking.html), [ViewLayer](https://docs.blender.org/api/4.5/bpy.types.ViewLayer.html)
```python
import bpy, math
from mathutils import Vector
sc = bpy.context.scene; vl = bpy.context.view_layer

def mirror_point(face, normal, cam, dist):          # where a card must stand
    n = Vector(normal).normalized(); v = (Vector(cam) - Vector(face)).normalized()
    return Vector(face) + (2 * n.dot(v) * n - v) * dist

def card(name, loc, target, sx, sy, watts, parts=None, kelvin=None, spread=180):
    if '.' in name: raise ValueError('no dot in a light group name')
    d = bpy.data.lights.new(name, 'AREA'); d.shape = 'RECTANGLE'
    d.size, d.size_y, d.energy, d.spread = sx, sy, watts, math.radians(spread)
    if kelvin: d.use_temperature = True; d.temperature = kelvin
    o = bpy.data.objects.new(name, d); sc.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    if name not in vl.lightgroups: vl.lightgroups.add(name=name)
    o.lightgroup = name
    if parts is not None:
        if not parts: raise ValueError(name + ': linked to nothing would light everything')
        c = bpy.data.collections.new(name + '_recv')
        for p in parts: c.objects.link(p)            # add the clear cover here too
        o.light_linking.receiver_collection = c
    return o

def glows(o):
    if o.type == 'LIGHT': return True
    for s in o.material_slots:
        m = s.material
        for n in (m.node_tree.nodes if m and m.use_nodes else ()):   # does not look inside node groups
            if n.type == 'EMISSION': return True
            i = n.inputs.get('Emission Strength') if n.type == 'BSDF_PRINCIPLED' else None
            if i and (i.is_linked or i.default_value > 0): return True
    return False

def rig_check():
    names, bad = {g.name for g in vl.lightgroups}, []
    for o in sc.objects:
        for k in ('receiver_collection', 'blocker_collection'):
            c = getattr(o.light_linking, k)
            if c and not c.all_objects: bad.append(f'{o.name}: empty {k}')
        if glows(o) and o.lightgroup not in names: bad.append(f'{o.name}: no light group')
    if sc.world and sc.world.lightgroup not in names: bad.append('world: no light group')
    if bad: raise RuntimeError('; '.join(bad))
```
Exclude one part: `c.collection_objects[c.objects.find('Lid')].light_linking.link_state = 'EXCLUDE'` (by number: a name does not work there). Run `rig_check()` before every render.

**Sky:** Sky Texture node, 4.5 Nishita; very bright, so lower the exposure [S18]. Sun Size is in degrees. In 5.x Nishita is called Single Scattering (legacy) and Multiple Scattering is new.
**Room picture (HDRI):** Environment Texture node, not Image Texture [S8]. Clipping test: lower the exposure far; a sun that turns flat grey is clipped and lights wrongly [F7]. For polished products: weak fill only, plus real cards (own work: a plain grey world gave 0.63 of the 0.78 brightness on polish).

**Recipes**
| Product | Light | Dark | Proof |
|---|---|---|---|
| Matt box, book, shoe box | one large soft card from the side, high; weak fill | seam at every foot | L17 |
| Polished metal: tap, tool, ring | long strip per main face at its mirror direction; large soft card for the rest | black card beside each strip | own work (three trials: brightness .46 to .86) |
| Clear glass on white | lit panel behind (L24), as wide as the picture: at 3 times the width the dark edge is half gone, at 10 times gone | black beside the panel, out of frame | F5, F8; tested |
| Clear glass on black | narrow cards at both sides, slightly behind | black behind | F5; tested: edge 0.90 on 0 |
| Label on a bottle | own front lamp, linked to the label | keep it off the glass | F1 (own exposure for the label side) |
| Phone, lacquer, piano black | one big gradient card mirrored in the face; sharp card edge = gloss [F6] | black for the rest | F2, F6 |
| Cut stones, sequins, faceted glass | small bright sources; bare bulbs give the fastest change from light to dark [F3] | much black between them | F3 |
| Leather, rubber, textured plastic close up | sheen from side strips; front lamp for colour only | | own work |
| Cloth, sofa, bread | one low side lamp to show texture, big soft fill | | F11 (hunch H10) |

**Grounds**
- White: its own lamp and group. Aim for 230 to 240 of 255 after the view transform; brighter wraps round the product and eats its edge [F10]. Others go 2 to 3 stops over the product light [F9]: hunch H14.
- Dark: add edge light on both sides; show contact by a faint mirror or a lit pool (hunch H12).
- Coloured: its bounce tints white and polished parts; reduce the ground's saturation or cut the bounce with a card. Our cap for bounce colour on metal: 0.15 (own work, one object: hunch).
- Try light, middle and dark at small size first; middle grey dulled both bright metal and a dark face (own work, one case: hunch).

**Contact shade** (L17): dark and narrow along the whole visible contact line, then soft and wider, then the thrown shadow. People judged contact at chance with neither shadow nor bounce; either helps, both is best [P6]. Ours: 1 to 2 mm dark at box feet (own work); about 1 mm tight plus 4 mm soft all round a worn product (own work). It lies only on what carries the product, never on a far wall (own work).

## 4. Settings
| Setting | Value | Why | Cost, limit |
|---|---|---|---|
| Normalize | on | resize without changing total light [S6] | highlight dims as it grows |
| Radius / size | the real lamp's size | softness and highlight shape are then right | 0 = hard shadow, risk of sparks |
| Spread | 180, then 40 to 90 for less spill [unsourced] | grid effect [S7] | narrow lamps are sampled weakly, more noise [B12, open] |
| Temperature | 6500 = white; 800 to 20000 [S16] | mixed warm and cool | balance in the camera view, not per lamp |
| Cast Shadow | on | off = light passes through things [S7] | off looks fake at contact |
| Max receivers | 63 different linked sets plus the default, per scene [C1] | beyond it: console message only, object falls back to the default set | share collections between lamps |
| Light groups | 255 at most (read in the source, not tested) [C5] | one group per object, not per material [B3] | 12 bytes per pixel: 147 MB each at 3500 x 3500 [C5] |
| Lamp ray visibility | leave on | switching off glossy or diffuse gives different results by sampling method [B9, open] | link by object instead |

## 5. Rules
**Tested in Blender 4.5.10:** L01, L02, L03, L05, L08, L13, L14, L15, L18, L21, L24. Not tested: L04 (look at every part after a lamp change); L17 (mm of the contact line); L19 (the 20 % share); L20 (one lamp, one job); L22 (one recipe per material); L23 (nothing between lamp and part).

 Before a render: L01, L05, L08, L13 (`rig_check`). While placing: L02, L14, L15, L17, L18, L20, L23, L24. After a change: L03, L04, L19. Between views: L21, L22.

## 6. Lessons
| What went wrong | Evidence | Do |
|---|---|---|
| Dark sheets, metal mirrors a black void | own work | neutral bright rig first, mood last (B04) |
| Same metal bright in front, black at the back | 132 against 47 (own work) | one recipe per material for all views |
| Unrelated part 40 % to 67 % brighter after a lamp change | own work | not caused by lamp count itself (T2); compare all parts, then look for L03's causes |
| New lamp turned a neighbour black | it stood between part and room (own work) | render that lamp alone |
| Widened lamp did nothing | outside the glowing shell (own work) | assert it is inside |
| Switch had no effect | matched no lamp name (own work) | print the count, stop at 0 |
| Turned product, shadow falls the wrong way | own work | turn maps with it, ground lamp back |
| Part looked drawn on top | hung without a load path (own work); an end in the air (own work) | what reaches over an edge lies on something and casts shade there; a hung thing shows front, turn, behind |

## 7. Faults
| See | Cause | Fix |
|---|---|---|
| Everything lit by a linked lamp | empty receiver collection (own work) | L01 |
| Part under glass black | cover is the receiver | L02; or a flat thin cover: hide it from shadow and glossy rays and switch refractive caustics off |
| Group pass black | dot in the name; or no member | L08, L05 |
| World group wrong | Blender 4.5.0 | use 4.5.1 or later [B5] |
| Group stale after an edit | persistent data on [B5, one file] | switch off, render again |
| Groups do not add up | something ungrouped, or compared with the denoised picture | L05 |
| Metal grey and flat | world too bright, no dark cards | lower world, add black |
| Metal black | nothing at the mirror direction | `mirror_point` |
| Product floats | shade only on one side, or soft only | L17 |
| Halo beside the product | contact shade fell on a far wall | keep it on the carrier |
| Linked render very slow | shadow linking on complex meshes [B8]; not reproduced: 7 to 17 % with 200,000 faces and 12 lamps | time it; light linking alone cost nothing |
| No daylight at all | world volume | put fog in a box [S8] |

## 8. Engines, sources, versions
our research notes (not in the kit): E3 relight and remainder check, E5 shadow edge, E8 `rig_check`. Own tools with tests: `exrgroups`, `lightgroups`, `footshadow`.
Versions: manual pages of 4.5 and 5.2 compared, only these differ: 5.1 all lights have nodes, `use_nodes` is not needed [B14]; 5.2 world has a Cast Shadows option [S15]; 5.0 new sky model [S18]. 4.0 first with light linking [S13], 3.2 first with light groups [S12].

## Sources
- [S1] Light Linking, manual 4.5. https://docs.blender.org/manual/en/4.5/render/lights/light_linking.html . "Sampling for light linking is most efficient with the light tree enabled"
- [S6] Light Objects, manual 4.5. https://docs.blender.org/manual/en/4.5/render/lights/light_object.html . Sections "Common Settings", "Power of Lights"
- [S7] Light Settings (Cycles), manual 4.5. https://docs.blender.org/manual/en/4.5/render/cycles/light_settings.html . "smaller values create sharper light simulating a gridded softbox"
- [S8] World Environment, manual 4.5. https://docs.blender.org/manual/en/4.5/render/lights/world.html ; Cycles World Settings https://docs.blender.org/manual/en/4.5/render/cycles/world_settings.html
- [S12] Release notes 3.2, Cycles. https://developer.blender.org/docs/release_notes/3.2/cycles/ . Sections "Light Groups", "Shadow Caustics"
- [S13] Release notes 3.4 and 4.0, Cycles (path guiding, light linking). https://developer.blender.org/docs/release_notes/3.4/cycles/ ; https://developer.blender.org/docs/release_notes/4.0/cycles/
- [S15] Release notes 5.0, 5.1, 5.2, 5.3 (Cycles, rendering, EEVEE). https://developer.blender.org/docs/release_notes/5.3/cycles/ (change the number). Tag v5.3.1 is the newest 5.x tag in the Blender repository on 2026-12-26.
- [S16] Python API 4.5: Light, AreaLight, ObjectLightLinking, CollectionLightLinking, ViewLayer, World, bpy.ops.scene. https://docs.blender.org/api/4.5/bpy.types.ObjectLightLinking.html and siblings
- [S18] Sky Texture Node, manual 4.5, 5.0, 5.3 compared. https://docs.blender.org/manual/en/4.5/render/shader_nodes/textures/sky.html , https://docs.blender.org/manual/en/5.0/render/shader_nodes/textures/sky.html . 5.0 page: "Single and Multiple Scattering skies are very bright by default"
- [B3] #78008 https://projects.blender.org/blender/blender/issues/78008 (Brecht Van Lommel, 2022-04-28): "Lights are only in one light group by design, they are meant to sum up exactly"
- [B5] #142953 https://projects.blender.org/blender/blender/issues/142953 , #143941 https://projects.blender.org/blender/blender/issues/143941 : world light group wrong in 4.5.0, fixed in 4.5.1. #117586 https://projects.blender.org/blender/blender/issues/117586 : persistent data sent the world to a wrong group, fixed in 2024. #146377 https://projects.blender.org/blender/blender/issues/146377 : groups not updating with persistent data, reproduced from one file
- [B8] #146230 https://projects.blender.org/blender/blender/issues/146230 : shadow linking took one scene from 8 minutes to 15 hours; "a known issue with shadow linking when interacting with complex meshes"
- [B9] #103977 https://projects.blender.org/blender/blender/issues/103977 (Sebastian Herholz, open, confirmed 2026-02): ray visibility switches on lamps give different results by sampling method
- [B12] #141576 https://projects.blender.org/blender/blender/issues/141576 (open): narrow area lamps get too little weight in the light tree. #158837 https://projects.blender.org/blender/blender/issues/158837 , #147592 https://projects.blender.org/blender/blender/issues/147592 (open): flicker with the light tree
- [B14] #161062 https://projects.blender.org/blender/blender/issues/161062 : "Use nodes" was removed from lights in 5.1
- [C1] https://github.com/blender/blender/blob/blender-v4.5-release/source/blender/depsgraph/intern/depsgraph_light_linking.cc and `.hh`, 4.5 (GPL). `EmitterSetMembership::get_mask`; "Maximum number of light linking sets (%d) exceeded"; MAX_ID = 63
- [C5] https://github.com/blender/blender/blob/blender-v4.5-release/intern/cycles/kernel/integrator/shadow_state_template.h: light group kept as `uint8_t`; https://github.com/blender/blender/blob/blender-v4.5-release/intern/cycles/scene/pass.cpp: 3 floats per pixel
- [F1] Dustin Dolby (Workphlo), wine bottle, PictureCorrect. https://www.picturecorrect.com/?p=68010 . One exposure per light, joined in Photoshop
- [F2] Peter Belanger, 2013, MacRumors. https://macrumors.com/2013/05/08/apple-photographer-details-the-process-of-capturing-product-photos . "I think of my lights as layers that I can adjust individually"
- [F3] Urs Recher, broncolor guide. https://broncolor.swiss/news/the-ultimate-guide-to-photograph-luxury-watches . "Bare bulbs create the fastest possible gradations"
- [F4] Karl Taylor, one light, one shot. https://visualeducation.com/class/luxury-watch-photography-with-one-light/ . "captured in one shot"
- [F5] Glenn Rand, white-line and black-line, Sekonic. https://sekonic.com/classroom/whiteline-and-blackline-lighting/ . "If the lit panel is too wide, it will create white lines"
- [F6] Alex Cooke, Fstoppers, 2026-11-01. https://fstoppers.com/education/why-silver-card-fixed-reflection-white-paper-couldnt-905324 . "that crisp edge reads as gloss"
- [F7] Greg Zaal, What is Clipping?, Poly Haven, 2018-12-06. https://blog.polyhaven.com/what-is-clipping/ . "will not produce accurate lighting or reflections"
- [F8] Garry Belinsky, Adorama ALC, updated 2022-11-08. https://www.adorama.com/alc/tips-to-improve-your-glass-photography/ . Lit panel behind: "outlined with an elegant, black edge"; says black grounds need other methods
- [F9] John McIntire, Digital Photography School, undated, portraits. https://digital-photography-school.com/7-steps-to-perfect-white-portrait-backgrounds-in-the-studio/ . "at least two or three stops brighter than your subject"
- [F10] Pete Coco, Fstoppers, 2022-01-21. https://fstoppers.com/lighting/how-create-pure-white-background-camera-592977 . White ground "between 230 and 240"; too bright "ends up flaring and enveloping your subject"
- [F11] Ignacio Palacios, PictureCorrect, undated. https://picturecorrect.com/side-lighting-in-photography . "Texture only appears when there is light and shadow to define it."
- [P1] Haeberli, Synthetic Lighting for Photography, January 1992. http://www.graficaobscura.com/synth/index.html (read through a summary tool)
- [P6] Madison, Kersten, Thompson, Shirley, Smits, subtle illumination cues, Utah UUCS-99-001, 1999, 22 people. https://users.cs.utah.edu/docs/techreports/1999/pdf/UUCS-99-001.pdf . "performance for determining object contact was at chance" (no shadow, no bounce)
- [P7] Kersten, cast shadows chapter, 2016. https://kerstenlab.psych.umn.edu/fulltext/Kersten2016.pdf . "the size of the penumbra increases"
- [P9] Fernando, Percentage-Closer Soft Shadows, NVIDIA 2005. https://developer.download.nvidia.com/shaderlibrary/docs/shadow_PCSS.pdf . "becoming sharper as objects contact each other"

