# Chapter 24: rigging (bones, skinning, lattice, hinges, lids, straps, pouches)
Blender 4.5 LTS. Use a rig when a part is posed more than once or animated; a single bend may be a modifier.

## 1. Pick the method
| Product part | Method | Not |
|---|---|---|
| Lid, door, flap, clasp, wheel | object (or empty) with origin on the hinge axis; lock other axes | shape key (M14), blended weights (M13) |
| Chain of rigid links | each link parented to a bone or along a curve | skinning |
| Strap, belt, cable, ribbon | bones chain or Bendy Bones, or Curve modifier | cloth sim for a still |
| Pouch, bag, shoe upper squeeze | lattice, shape keys, or proxy + Surface Deform | hand-posing dense mesh |
| Character hand holding product | armature, automatic weights, then clean | |

## 2. How it works
Armature modifier moves each vertex by the weighted blend of its bones. Linear blending of rotations collapses volume at twists ("candy wrapper") [S28]; Preserve Volume blends with dual quaternions [S17]. Lattice: a non-rendering cage of points that deforms what is inside [S18].

## Armature parts to know
| Item | Note |
|---|---|
| Rest pose vs pose | weights are computed against rest; edit bones only in rest [unsourced] |
| Object parented to bone | follows, never deforms [S17] |
| Armature modifier order | above cloth and Collision; after it nothing may re-deform the collider [S13] |
| IK | pose the last bone, chain follows; give a pole target to stop flips [unsourced] |
| Simple hand | three bones per finger, IK off, curl by one driver per finger [unsourced] |
| Pouch | lattice for fill bulge; shape key for one crease; cloth pressure for a still, then apply [S8, S18] |

Examples: furniture (drawer: lock all but one axis, limit range), shoe (lattice bend at the ball of the foot), phone fold (two objects, one empty at the hinge line, driver giving the second half).

## 3. Steps
1. Apply scale on mesh and armature before binding [unsourced]. 2. Bones along real joints; X-axis bend consistent. 3. Rigid parts: parent to bone. Soft parts: Ctrl-P, With Automatic Weights, or Empty Groups then paint [S17]. 4. Pose to the extremes; check thickness and intersections. 5. Name controls; lock unused channels.

Script, hinge without bones (not run; https://docs.blender.org/api/4.5/bpy.types.Object.html):
```python
import bpy, math
from mathutils import Matrix, Vector
def hinge(lid, point, axis='X'):
    piv = bpy.data.objects.new('hinge', None); bpy.context.collection.objects.link(piv)
    piv.location = point; bpy.context.view_layer.update()
    lid.parent = piv; lid.matrix_parent_inverse = piv.matrix_world.inverted()
    piv.lock_location = (True,)*3; return piv      # key piv.rotation_euler only
```
Lattice (not run): add lattice data, set points_u/v/w, fit its object to the product in Object Mode, add a LATTICE modifier. Scaling the lattice in Edit Mode deforms; in Object Mode it only refits [S18].

## 4. Settings
| Setting | Value | Why | Stops |
|---|---|---|---|
| Preserve Volume | on for twist and large bends | [S17, S28] | flips near 180 degrees [S17] |
| B-Bone segments | 8-32 for straps [unsourced] | smooth bend [S17] | only deforms; most constraints see a stick [S17] |
| IK solver | Standard | default for most [S17] | iTaSC for multi-constraint [S17] |
| Lattice interpolation | B-Spline soft, Linear exact | [S18] | |
| Curve modifier | mesh origin on curve origin, deform axis along length | works in global space [S19] | stretches with curve; check length [unsourced] |
| Surface Deform | bind to a clean proxy | cloth or rig on proxy drives detail [S19] | rebind after topology change |

## 5. Rules
M13 rigid parts not blended. M14 no shape-key hinges. M15 Preserve Volume. M16 bone heat needs bones inside a closed volume: the paper gives no heat to a vertex whose line to the bone leaves the volume [S27]. M17 bent strip: strain t/(2R) [S38].
Strip check, any product: belt 4 mm at 20 mm radius = 10 %; card 0.4 mm at 5 mm = 4 %; strap 2.4 mm at 5 mm = 24 %. What passes depends on material; above what a reference shows, open the radius or model the crease.
Strip length must stay constant through a pose: measure the centreline each frame [unsourced, inextensibility].

## 6. Lessons
| Wrong | Evidence | Fix |
|---|---|---|
| Fold radius chosen by eye | 17 of 17 straps at 24 % strain, noticed late by the owner (own work) | numbers first: radius, length, stretch |
| Twisted strip turned about its centre line: even, kite-like | our log, 23 Dec | outline beside a reference first; sideways swing happens where the strip stands on edge |
| Draped strip hung in mid-air | our log, 17 Dec | every drape names its support |

## 7. Faults
| See | Cause | Fix |
|---|---|---|
| Joint pinches to nothing | linear blend | Preserve Volume, or a twist bone |
| "Bone heat weighting: failed" [unsourced message text] | bone outside, doubles, shells | merge, proxy, envelope or hand weights [S17] |
| Weights overwritten | automatic bind replaces same-named groups [S17] | Empty Groups option |
| Part slides off its hinge | pivot not on axis | move pivot, not the mesh |
| Lattice does nothing as expected | scale applied or edited in Edit Mode | [S18] |

## 8. Engines, versions
Papers: E5 bone heat, E6 dual quaternion. 5.0: bone visibility and selection per pose bone; 5.3: Rigify B-Bone segment count [S26].
Test a rig: pose to both extremes; measure volume, strip length, minimum wall gap with bmesh.
Sources at the end.

## Sources
- [S8] Manual 4.5, cloth: introduction, collisions, physical properties, shape, cache, https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/physics/cloth/index.rst
- [S13] Manual 4.5, fluid: introduction, domain settings, cache, flow, effector, diffusion; collision, https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/physics/fluid/index.rst , https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/physics/collision.rst
- [S17] Manual 4.5: armature parenting, skinning, armature modifier, bendy bones, IK, https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/animation/armatures/index.rst , https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/modeling/modifiers/deform/armature.rst
- [S18] Manual 4.5: lattice, shape keys, https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/animation/lattice.rst , https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/animation/shape_keys/introduction.rst
- [S19] Manual 4.5: child of, shrinkwrap, damped track constraints; surface deform, curve modifiers, https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/animation/constraints/index.rst , https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/modeling/modifiers/deform/index.rst
- [S26] 5.0, 5.1, 5.3 animation notes; 5.3 index (10 Nov 2026), https://projects.blender.org/blender/blender-developer-docs/raw/branch/main/docs/release_notes/5.0/animation_rigging.md , https://projects.blender.org/blender/blender-developer-docs/raw/branch/main/docs/release_notes/5.1/animation_rigging.md , https://projects.blender.org/blender/blender-developer-docs/raw/branch/main/docs/release_notes/5.3/animation_rigging.md , https://projects.blender.org/blender/blender-developer-docs/raw/branch/main/docs/release_notes/5.3/index.md
- [S27] Baran, Popovic, Automatic Rigging and Animation of 3D Characters, SIGGRAPH 2007, https://people.csail.mit.edu/ibaran/papers/2007-SIGGRAPH-Pinocchio.pdf
- [S28] Kavan, Collins, Zara, O'Sullivan, Skinning with Dual Quaternions, I3D 2007, https://users.cs.utah.edu/~ladislav/kavan07skinning/kavan07skinning.pdf
- [S38] Wikipedia: Euler-Bernoulli beam theory; Catenary (CC BY-SA), https://en.wikipedia.org/wiki/Euler%E2%80%93Bernoulli_beam_theory , https://en.wikipedia.org/wiki/Catenary

