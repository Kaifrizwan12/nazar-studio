# 04 · Mesh modelling and modifiers
Manual sections answered: Meshes, Modifiers. Unit choice: chapter 03. Curves and letters: 05. Node patterns: 06. CAD import: 08.

## 1 What it is for
| Need | Use |
|---|---|
| Exact sizes, many variants | Python mesh from the numbers file, or a modifier stack |
| Turned part (bottle, knob, wheel) | profile + Screw modifier at 360°, Screw 0, Merge on [S31] |
| Soft moulded form (shoe, handle, cushion) | few quads + Subdivision Surface |
| Machined or folded part | outline + Solidify + cuts + weighted bevel |
| Hundreds of equal parts | one mesh, linked or instanced (M25) |
| Every edge exact to a drawing, or blends CAD already has | import CAD (08) |
| Scan or broken mesh | Remesh, then rebuild what is close to the camera |

## 2 How it works
- **A solid is closed:** every edge has exactly two faces, wound in opposite directions along it. Only then do volume, booleans and light inside a material mean anything [S07, S16, S36].
- **Modifiers run top to bottom** [S31]. The order is the design.
- **Normals decide the look.** Sharp or smooth is stored per edge. The old Auto Smooth switch went in 4.1; Smooth by Angle is now an operator or a modifier [S09, S10].
- **Shading hides facets inside the body, never on the outline.** The outline needs real facets (M14).
- **A corner is a small mirror.** A bevel gives it a place to catch light; one segment gives a flat chamfer, several give a round.

## 3 Steps
**Order of the stack:** Mirror → Solidify → Boolean (all cuts) → Bevel by weight → Weighted Normal or Smooth by Angle → Array. Subdivision parts: Mirror → Subdivision → Solidify. Mirror comes before Subdivision, or the seam opens [S31]. [The rest of the order: practice, not one source]

**By hand**
1. Outline from true numbers; round corners as arcs of one centre (M16).
2. Test the outline for self-crossing (M17). Extrude, or Solidify with Even Thickness. Use Complex mode only for branching sheets: it always gives a closed result but is much slower [S30].
3. Apply scale (M15).
4. Make cutters closed, and longer than the part: they must stick out at both ends so no planes coincide.
5. Cut. Put all cutters for one part in a collection, or union them first. Check volume (M06).
6. Set `bevel_weight_edge` per edge: 1.0 on main edges, less on fine ones [S71]. Bevel: Limit Weight, 3 to 4 segments, Harden Normals on, Clamp Overlap on while designing.
7. Facet test at 100 %, grey material, one hard lamp, camera at the final angle. Then materials.

**Subdivision parts** [S67]: quads nearly everywhere; about 6 spans for an accurate circle, 4 for background; cap round ends with a quad grid, not a triangle fan (fans go wavy); no vertex with many edges on a curved mirror surface; crease for a hard edge is cheaper than extra loops, but a real product edge still needs a small round.

**By script (run in 4.5.10)** · API: https://docs.blender.org/api/4.5/bmesh.types.html , https://docs.blender.org/api/4.5/mathutils.bvhtree.html
```python
import bpy, bmesh, math
from mathutils.bvhtree import BVHTree

def facets(radius_px, err_px=0.1):
    return max(12, math.ceil(math.pi / math.acos(1 - err_px / radius_px)))

def cut(ob, cutter, solver='MANIFOLD'):          # 'EXACT' for open or crossing meshes
    m = ob.modifiers.new('cut', 'BOOLEAN')
    m.operation, m.object, m.solver = 'DIFFERENCE', cutter, solver
    cutter.hide_render = True

def finish(ob, r, segs=4):                        # weights already on the mesh
    b = ob.modifiers.new('edge', 'BEVEL')
    b.width, b.segments, b.limit_method = r, segs, 'WEIGHT'
    b.harden_normals = True                       # turns 90 degrees in segs steps

def report(ob, min_edge=1e-6):
    dg = bpy.context.evaluated_depsgraph_get()
    bm = bmesh.new()
    bm.from_object(ob, dg)                        # after modifiers, own axes
    r = {
        'open_edges': sum(not e.is_manifold for e in bm.edges),
        'bad_winding': sum(e.is_manifold and not e.is_contiguous for e in bm.edges),
        'loose': sum(not v.link_faces for v in bm.verts),
        'tiny_edges': sum(e.calc_length() < min_edge for e in bm.edges),
        'zero_faces': sum(f.calc_area() < min_edge ** 2 for f in bm.faces),
        'folds': sum(len(e.link_faces) == 2 and
                     e.link_faces[0].normal.dot(e.link_faces[1].normal) < -0.9
                     for e in bm.edges),
        'volume': bm.calc_volume(signed=True),
    }
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bm.faces.ensure_lookup_table()
    t = BVHTree.FromBMesh(bm)
    r['crossings'] = len(t.overlap(t))            # neighbours sharing 2 points are skipped
    bm.free()
    return r
```
Pass = all counts 0 and volume above 0. Notes: test each closed body alone, because two bodies of opposite sign can cancel; crossings are candidates, look at them (touching a neighbour at one point can count) [S34]; a sharp blade edge also reads as a fold.
Smooth shading by script: `me.shade_smooth()` then `me.set_sharp_from_angle(angle=math.radians(30))` [S33].

## 4 Settings
| Setting | Value | Why, cost, limit |
|---|---|---|
| Boolean solver | **Manifold**, else **Exact**; not Fast | Manifold is usually fastest; with an open mesh it hands the part back uncut and a script gets no error [S08, tested]: compare volumes. With a cutter that ends flush Exact and Manifold were right, Fast left holes. Exact handles shared planes and overlaps. Fast has no support for overlaps |
| Exact: Self Intersection | on if a part crosses itself | slower [S07] |
| Exact: Hole Tolerant | only after Exact failed on an open mesh | slower [S07] |
| Script name | `'FAST'` in 4.5; the option is called Float from 5.0 [S18] | check the enum before use |
| Smooth angle | 30° default [S35]; above 360/N and 90/n (M09) | 12 facets or 3 segments sit exactly on the limit |
| Bevel width | at most half the local thickness (M13) | Clamp Overlap silently makes it smaller (0.7 typed on a 1 mm plate gives 0.5), and without it the mesh folds: measure the flat that is left |
| Weighted Normal | Face Area, Keep Sharp on | wide faces stay flat [S12, S44] |
| Facets, round body | r in px: 100 → 71, 500 → 158, 1,000 → 223, 2,000 → 315 | t = 0.1 px [S42]; t = 0.1 leaves the worst outline pixel 16 % off, 0.25 28 %, 0.5 48 % (measured) |
| Subdivision | view 1, render 2 to 3 | each level is 4 x the faces; never higher in view than in render [S31] |
| Weld, merge | at most 1/10 of the smallest detail [ours] | too large eats thin parts |
| Remesh Voxel | voxel at most 1/3 of the thinnest wall (tested: 1/3 keeps 97 % of the volume, 1/2 93 %, 3/4 79 %, above the wall nothing is left) | new closed quad mesh; hard edges go soft; ignores modifiers in the Data panel version [S71] |
| Solidify Offset | -1 grows inward, 0 both sides | keep the drawn face where the drawing has it |

**Other modifiers, one line each** [S31, S71]: *Array* with an Empty as offset makes circles; join first and last copies. *Curve* bends along a global axis: straight strip first, same origin as the curve. *Shrinkwrap* lays labels on a body: Above Surface plus a small offset (M01), with enough faces. *Displace* needs dense mesh. *Multiresolution* is for sculpting. *Data Transfer* copies clean normals from an uncut body to a cut one. *Decimate* for far copies only. *Triangulate* last, only to freeze export. *Edge Split* is kept for old files: do not use. *Wireframe* and *Skin* are sketch tools. Physics modifiers: chapter 25.

## 5 Rules
**Tested in Blender 4.5.10:** M01, M05, M06, M07, M08, M09, M10, M11, M12, M13, M14, M15, M16, M17, M25. Not tested: M18 (pattern past the edge).

M01, M05 to M18, M25 in our research notes (not in the kit). First three to check on any fault: shared planes, closed bodies, facet angle.

## 6 Lessons from real work (P02 unless noted)
| What went wrong | Evidence | What fixed it |
|---|---|---|
| Dark triangle and bright bar were tuned as light problems | three inward triangles at a lug tip, a flat run on the shoulder | list face normals under the mark first (M08) |
| Cut stones showed black wedges | corner cut 0.03 mm, inset 0.05 mm: rings turned inside out | corner cut longer than the inset (M17) |
| A cut kept the cutter, or did nothing | shells left open by a material split | join shells, then volume check (M06, M07) |
| Thin levers looked molten | edge radius wider than the part is thick | radius per part, at most half (M13) |
| Inner corner poked through the outer one | same radius on both outlines of a box lip | shared centre (M16) |
| Ribs bent sideways at a rounded corner | whole rows were squeezed to fit | trim at the outline (M18) |
| Slots split screw heads into two halves | slot cut through the full height | every slot has a floor, or a hole you can see through |
| One letter thinner than the rest | the engraver fell back to the plain outline without saying so | a fallback must fail aloud; measure every stem |
| Dotted line in fine grooves | mesh grid crossed the grooves at an angle | run edge loops along the groove |

## 7 Faults
| You see | Cause | Fix |
|---|---|---|
| Black specks where parts meet | shared plane | step or join (M01) |
| Flat stripes on a round body | angle below the facet step | more facets, or a larger angle (M09) |
| Cloudy grey on flat faces near a bevel | averaged normals | Harden or Weighted Normal (M11) |
| Steps on the outline only | too few facets | M14 |
| The boolean does nothing, no error in the script | open mesh with Manifold | close it or use Exact |
| Cut works at one position, fails at another | coplanar walls | lengthen or shift the cutter |
| Bevel stops short or is thinner than set | Clamp Overlap, tiny edges left by cuts | dissolve tiny edges, then bevel |
| Pinched star at a corner | many edges into one vertex | quad cap; grid fill |
| Dark, dirty wax or milk | inner faces or holes in the body [S16] | one closed skin |
| Dark line where light turns to shade on curves | too few facets | more facets; raise Shadow Terminator Geometry Offset |
| Bad shading on CAD import | long thin triangles [S15] | bring the CAD normals along (08) |

**Three products:** *soap bottle:* profile, Screw 360° with N from M14, Solidify inward, neck thread from the bottle table (E5). *Phone:* rounded outline, camera holes by one union cutter, weighted bevel at 4 segments, M16 for every nested radius. *Chair:* tube as a curve, seat as Subdivision with creases, one screw mesh linked 24 times.

## 8 Engines and sources
E1 to E3, E6, E9, E10 in our research notes (not in the kit); tests T3 to T6 are run. Blender 5.x: Exact over 35 % faster with many attributes in 5.1 [S19]. Sources S07 to S19, S30 to S48, S67, S71.

## Sources
- [S07] Blender 4.5 manual, Boolean Modifier. https://docs.blender.org/manual/en/4.5/modeling/modifiers/generate/booleans.html . "Only Manifold meshes are guaranteed to give proper results."
- [S08] Blender 4.5 release notes, Modeling. https://developer.blender.org/docs/release_notes/4.5/modeling/ . "It only works when all the arguments are manifold".
- [S09] Blender 4.1 release notes, Modeling, "Auto Smooth". https://developer.blender.org/docs/release_notes/4.1/modeling/ . "The modifier node group asset sets sharpness by the angle between faces."
- [S10] Blender 4.5 manual, Smooth By Angle. https://docs.blender.org/manual/en/4.5/modeling/modifiers/normals/smooth_by_angle.html . "Maximum angle between face normals that will be considered as smooth."
- [S12] Blender 4.5 manual, Weighted Normal. https://docs.blender.org/manual/en/4.5/modeling/modifiers/modify/weighted_normal.html . "A larger area means that the normal from that face will get a higher weight".
- [S15] Blender 4.5 manual, Mesh structure, normals. https://docs.blender.org/manual/en/4.5/modeling/meshes/structure.html . CAD tessellation: "Auto-computed normals on such geometry often gives bad artifacts".
- [S16] Blender 4.5 manual, Subsurface Scattering. https://docs.blender.org/manual/en/4.5/render/shader_nodes/shader/sss.html . "Overlapping faces and holes in the mesh can cause problems."
- [S18] Blender 5.0 release notes: Modeling (solver "Fast" renamed "Float") and Cycles (volumes, SSS). https://developer.blender.org/docs/release_notes/5.0/modeling/ , https://developer.blender.org/docs/release_notes/5.0/cycles/
- [S19] Blender 5.1 release notes, Modeling. https://developer.blender.org/docs/release_notes/5.1/modeling/ . Exact solver ">35%" faster with many attributes.
- [S30] Blender 4.5 manual, Solidify. https://docs.blender.org/manual/en/4.5/modeling/modifiers/generate/solidify.html . "If the object has a non-uniform scale, the thickness will vary on different sides of the object."
- [S31] Blender 4.5 manual, modifiers: Introduction, Subdivision Surface, Remesh, Weld, Shrinkwrap, Screw, Mirror, Array, Curve. https://docs.blender.org/manual/en/4.5/modeling/modifiers/index.html
- [S33] Blender 4.5 Python API: bmesh.types, bmesh.ops, mathutils.bvhtree, Mesh, BevelModifier, BooleanModifier, bpy.ops.object. https://docs.blender.org/api/4.5/bmesh.types.html . `is_contiguous`: "manifold, between two faces with the same winding".
- [S34] BVHTree overlap source, 4.5 LTS (GPL, read only). https://github.com/blender/blender/blob/blender-v4.5-release/source/blender/python/mathutils/mathutils_bvhtree.cc . Tested against itself, pairs sharing two or more points are skipped.
- [S35] Operator defaults, 4.5 LTS (GPL, read only), https://github.com/blender/blender/blob/blender-v4.5-release/source/blender/editors/object/object_edit.cc : smooth-by-angle default 30 degrees.
- [S36] trimesh, MIT, main at 87548dfe (21 Dec 2026). https://github.com/mikedh/trimesh/blob/main/trimesh/base.py . base.py: "If the current mesh isn't watertight this is garbage" (volume); graph.py `is_watertight`; repair.py `fix_inversion`; triangles.py `mass_properties`, `nondegenerate`.
- [S42] Flutter Impeller `tessellator.cc` / `.h`, BSD-3. https://github.com/flutter/engine/blob/main/impeller/tessellator/tessellator.cc . "N = ceil(kPi / 4 / acos(1 - k))" per quarter circle; kCircleTolerance = 0.1 pixel.
- [S44] Polycount wiki, Face weighted normals (CC BY-SA), modified 25 Apr 2026. http://wiki.polycount.com/wiki/Face_weighted_normals . "forces the shading to be blended across the smaller bevel faces"
- [S67] OpenSubdiv, Modeling Tips (release branch). https://github.com/PixarAnimationStudios/OpenSubdiv/blob/release/documentation/mod_notes.rst . "Avoid High Valence vertices"; "Sharpness values above 5 should rarely be needed"; 6 spans for an accurate circle.
- [S71] Blender 4.5 manual: Edge Data (crease, bevel weight), Primitives, Remeshing, Decimate, Displace, Multiresolution, Data Transfer, Edge Split. https://docs.blender.org/manual/en/4.5/modeling/meshes/editing/edge/edge_data.html , https://docs.blender.org/manual/en/4.5/modeling/meshes/primitives.html , https://docs.blender.org/manual/en/4.5/modeling/meshes/retopology.html , https://docs.blender.org/manual/en/4.5/modeling/modifiers/generate/edge_split.html . Edge Split: "kept mostly for historical/compatibility reasons".

