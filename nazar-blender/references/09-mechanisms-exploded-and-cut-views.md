# 09 · Mechanisms, exploded and cut views
No manual section: own chapter. Mesh gates come from chapter 04. Film timing and drivers: 23. Line drawings: 20.

## 1 What it is for
Anything with parts that hold, turn, click or close: hinge, pump, zip, buckle, gear train, folding box, tripod.

| Picture | Shows | Use instead when |
|---|---|---|
| Exploded | which parts, in what order they go together | the point is how it works: use a cut view |
| Cut view | how parts sit inside, what touches what | the shell is thin and the parts are few: use a clear shell |
| Loose parts laid out | richness, count, finish | order matters: use exploded |
| State series | open, half, closed | one state tells it all |

## 2 How it works: logic before look
A viewer who knows the product sees a missing screw before the light. So a **logic pass comes first and stops the job** (M19). An engineering standard asks the same: every component fully constrained, nothing left loose in the final state, mechanism in the correct state, home position saved, no unintended gaps or overlaps [S49].

**Seven questions, answered with numbers**
1. **Count:** visible parts = parts list? Same count on every page?
2. **Held:** what stops each part in all six directions? Every wheel has an axle, every axle two seats, every lid a hinge and a stop.
3. **Contact:** parts that should touch do; least distance of every other pair is above 0 and above the M01 step.
4. **Force path:** follow the push from hand or motor to the last part. Any break is a fault.
5. **Freedom:** F = 3(n - 1) - 2l - h, for flat mechanisms: n links with the frame, l hinges or slides, h rolling or cam contacts [S51]. F must equal the number of drives. F = 0 cannot move; F = 2 with one drive flops. Leave out idle rollers.
6. **States:** rest, running and setting (or closed, half, open). Run question 3 in each and at 20 steps between.
7. **Fixings:** every screw, clip, pin present; a slot has a floor; nothing outside the closed shell.

## 3 Steps
**Order:** numbers file → plain blocks → seven questions → real shapes → questions again → finish → light.

**Gears** (M24): d = m z; outside m(z + 2); root m(z - 2.5); base d cos 20°; centre distance m(z1 + z2)/2 [S59, S60]. Pitch circles touch, tooth tips do not. With a tooth of gear 1 pointing at gear 2, turn gear 2 by 180° - 180°/z2 so that a gap meets it; then angle 2 = start - angle 1 x z1/z2. Clock and watch wheels use other tooth curves.

**Threads:** triangle height H = 0.866 x pitch; an outside thread is 0.541 x pitch deep [S58]. Build with Screw or a helix. Model real threads only if the thread is seen; the usual CAD libraries leave them out [S52]. Take head, nut, washer and hole sizes from the ISO tables, never by eye (E5): M2 cap head is 3.98 wide, 2 high; PET bottle neck PCO 1881 is 27.40 wide, pitch 2.70 mm.

**Springs** [unsourced, plain geometry]: path radius = outer radius less half the wire; closed length = turns x wire. A spring drawn shorter than that is impossible. Flat ends sit on a seat.

**Fits and gaps**
| Case | Real value | In the model |
|---|---|---|
| Running fit H7/g6, 3 to 6 mm | 0.004 to 0.024 mm clearance [S56] | under one pixel on almost any picture: keep the real gap if it is above the M01 step, else use the step |
| Hole for a screw | M1: 1.2 mm normal, M2: from the table (E5) | visible ring of shadow: model it |
| Sizes without a stated tolerance, medium class | 0.1 mm up to 6 mm [S57] | do not argue over less |
| Broken edge, 0.5 to 3 mm | 0.2 mm either way [S57] | small differences between parts are real |

**Bent strip** (strap, foil, spring band): surface strain = thickness / (2 x radius of the middle layer) [S68]. A 2.4 mm strap round a 5 mm inside radius: 2.4 / 12.4 = 19 %. Compare with what the material takes; if too much, use a larger radius, a thinner strip at the bend, or a hinge.

**Exploded view** (M21, M22)
1. Pick one main axis, the one it is assembled along. A second axis only where parts truly leave that way.
2. Order: peel off, again and again, the free part that needs the shortest move to clear its neighbours. Sub-assemblies move as one block first, then open [S52].
3. Distance: smallest that shows every part of interest; closeness helps the eye put it back together [S52].
4. Split a container through its middle, in the direction that needs the least opening [S52].
5. Trace lines only where a part moved far or off-axis: through the centre of the contact faces [S53].
6. Each part travels with its own fixings, or the fixings get their own place on the axis.
7. Finish and light only after no two parts overlap in the camera view, unless meant.

**Cut view** (M23): cut the housing, leave shafts, screws, ribs, wheels whole [S54, S69, S70]. Half or quarter cut, plane through the main axis. The cut face gets its own flat material, one colour per part, so the eye reads thickness. Close the cut: a boolean on closed bodies does this; a camera clip does not.

**By script (run in 4.5.10)** · API: https://docs.blender.org/api/4.5/mathutils.bvhtree.html
```python
import bpy
from mathutils import Matrix
from mathutils.bvhtree import BVHTree

def tree(ob, dg):                                  # world position, real state
    ev = ob.evaluated_get(dg); me = ev.to_mesh()
    mw = ob.matrix_world
    t = BVHTree.FromPolygons([mw @ v.co for v in me.vertices],
                             [p.vertices[:] for p in me.polygons])
    ev.to_mesh_clear()
    return t

def clashes(obs, allowed=()):                      # allowed: set of frozenset names
    dg = bpy.context.evaluated_depsgraph_get()
    T = {o.name: tree(o, dg) for o in obs}
    n = sorted(T)
    return [(a, b) for i, a in enumerate(n) for b in n[i + 1:]
            if frozenset((a, b)) not in allowed and T[a].overlap(T[b])]

def sweep(obs, set_state, steps=20, allowed=()):
    bad = {}
    for k in range(steps + 1):
        set_state(k / steps); bpy.context.view_layer.update()
        c = clashes(obs, allowed)
        if c: bad[k / steps] = c
    return bad                                     # {} = passes in every state

def explode(boxes, gap):
    """boxes: [(name, low, high)] along the axis, bottom to top, in assembly order.
    Returns the smallest upward moves so that nothing overlaps."""
    moves, top = {}, None
    for name, lo, hi in boxes:
        m = 0.0 if top is None else max(0.0, top + gap - lo)
        moves[name] = m; top = hi + m
    return moves
```
`overlap` finds crossing faces only: a small part wholly inside a big one gives no hit. Test that with the winding number (E2). Known answer for `explode`: boxes (0,2), (1,3), (2,4), gap 1 gives moves 0, 2, 4.

## 4 Settings
| Setting | Value | Why, limit |
|---|---|---|
| Steps in a state sweep | 20, then 100 near a click or tooth contact | faults hide between end states |
| Camera for exploded view | long lens or orthographic | parallel axes stay parallel; blur works differently in orthographic (chapter 03) |
| Ghost or "was here" shape | dashed outline, never a filled shape | filled ghosts were read as real parts (P02) |
| Copies of screws | linked mesh, slots turned at random | M25; equal slots look like a computer picture [unsourced] |
| Parts list | JSON: name, count, size, holds, held by | feeds count, held and clash tests |

## 5 Rules
**Tested in Blender 4.5.10:** M01, M05, M06, M07, M17, M24. Not tested: M19 (parts count first); M20 (one numbers file); M21 (order of an exploded view); M22 (trace lines through the contact faces); M23 (fasteners left whole in a cut).

M19 to M24, with M01, M05 to M07, M17, M20 as gates: our research notes (not in the kit).

## 6 Lessons from real work (P02)
| What went wrong | Evidence | What fixed it |
|---|---|---|
| Three look reviews passed a loose-parts picture with half of one part set missing | owner saw it at one glance | count against the data first |
| A sweep passed, yet the setting state and the screws had never been in it | two separate checks left parts out | list states and parts before the sweep |
| Shape passed, spring and strength failed | geometry check only | add force and strain to the pass |
| Fixing one gap broke the next, again and again | packed layout, fixes one by one | solve all linked limits together, keep a margin |
| Exploded view failed three times on finish | the real fault: parts of one layer lay across each other | split along the axis first |
| Cutaway looked like slabs | the plane had cut the machine too | cut shell only |
| Straps folded at an impossible radius in 17 of 17 pictures | 2.4 mm leather at 5 mm radius | strain sum before the pose |
| Small parts laid over larger ones | placed by nearest corner point | filled outlines and a distance map, longest part first |

## 7 Faults
| You see | Cause | Fix |
|---|---|---|
| Gear teeth cross or miss | centre distance or phase | formulas above |
| Wheel floats | no axle or seat | question 2 |
| Wheels turn the same way | sign of the ratio | outside gears reverse each time |
| Screw sunk in or hovering | head height by eye | table, then contact test |
| Exploded view reads as a pile | several directions, unequal order | one axis, peel order |
| Trace line misses the hole | drawn from part centre | contact centre |
| Cut face hollow | open mesh or camera clip | close the body, use a boolean |
| Lid passes through the wall on opening | hinge axis inside the wall | move the axis, run the sweep |

**Three products:** *pump bottle:* spring, ball, tube, collar on one axis; cut only bottle and housing; states up and down. *Folding chair:* four links, four hinges, F = 1; sweep open to closed. *Wireless earphone case:* lid hinge, magnet, buds; count twice, sweep the lid, explode in two sub-assemblies.

## 8 Engines and sources
E2, E4, E5, E7, E8, E11, E14 in our research notes (not in the kit). Sources S49 to S70. Patent note on automatic exploded views: see E4.

## Sources
- [S49] NASA Marshall, MSFC-STD-3528 Rev. E, CAD Standard, 10 Jan 2017. https://standards.nasa.gov/sites/default/files/standards/MSFC/E/0/msfc-std-3528.pdf . 13.5.6: "Components shall be correctly located with no unintended gaps or interferences."
- [S51] Carnegie Mellon, Introduction to Mechanisms, ch. 4. https://www.cs.cmu.edu/~rapidproto/mechanisms/chpt4.html . 4.4.1 Gruebler's Equation (formula is a picture; symbols and examples read as text).
- [S52] W. Li, M. Agrawala, B. Curless, D. Salesin, Automated Generation of Interactive 3D Exploded View Diagrams, SIGGRAPH 2008. https://grail.cs.washington.edu/projects/exview3D/exview3D-SIG08.pdf . "parts are exploded only along these canonical axes"
- [S53] M. Agrawala and others, Designing Effective Step-By-Step Assembly Instructions, SIGGRAPH 2003. https://graphics.stanford.edu/papers/assembly_instructions/assembly.pdf . Guidelines run through "the center of the bounding box for these contact faces".
- [S54] IS 10714-44:2006, same text as ISO 128-44:2001, clause 4. https://law.resource.org/pub/in/bis/S01/is.10714.44.2006.pdf . "ribs, fasteners, shafts, spokes of wheels and the like are not cut in longitudinal sections"
- [S56] B. O'Neill, Wevolver, H7 tolerance explained, 28 Aug 2026, citing ISO 286-2:2010. https://www.wevolver.com/article/h7-tolerance-explained-iso-286-hole-tolerance-charts . 3 to 6 mm: H7 +12/0, g6 -4/-12.
- [S57] IS 2102-1:1993, same text as ISO 2768-1:1989. https://law.resource.org/pub/in/bis/S01/is.2102.1.1993.pdf . Tables 1 and 2: medium class 0.1 mm up to 6 mm; broken edges 0.5 to 3 mm: 0.2 mm.
- [S58] IS 4218-1:2001, ISO metric thread profile. https://law.resource.org/pub/in/bis/S01/is.4218.1.2001.pdf . H = 0.866025 P; 5/8 H = 0.541266 P.
- [S59] Autodesk Inventor 2025 help, Basic Geometric Calculations for Spur Gears. https://help.autodesk.com/cloudhelp/2025/ENU/Inventor-Help/files/GUID-AC237C37-5150-4A61-9A11-C6E3DF4DE38D.htm . Pitch, base, outside, root diameter.
- [S60] cq_gears `spur_gear.py`, Apache-2.0. https://github.com/meadiode/cq_gears . ka = 1.0, kd = 1.25, pressure angle 20.
- [S68] B. McGinty, continuummechanics.org, Beam Bending. https://continuummechanics.org/beambending.html . Strain grows with distance from the neutral axis divided by the radius of curvature.
- [S69] BUET, ME160 Lecture 6, sectional views. https://shuvo.buet.ac.bd/ME160/Lecture%206.pdf . "shafts, keys & splines, nuts, bolts & rivets - such parts are not sectioned"
- [S70] METU, MECH 114, Sections. https://users.metu.edu.tr/sonmez/MECH%20114/sections.pdf . List of solid parts left whole: shafts, pins, rivets, keys, bolts, nuts, washers, spokes.

