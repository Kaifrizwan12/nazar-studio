# Chapter 25: physics
Blender 4.5 LTS. Sim when the shape comes from many contacts (folds, piles, liquid). Use a formula when the answer is one pose or one path.

## 1. Formula or sim
| Need | Do |
|---|---|
| One thing lying still | stable pose: hull face under the mass centre [S36] |
| Thing flying, frozen | z = z0 + v t - g t^2/2; spin constant [unsourced] |
| Hanging cord, chain | catenary y = a cosh(x/a) [S38] |
| Stiff strip over an edge | bending-strip solve (beam theory) [S38] |
| Pile, scatter of pieces | rigid body |
| Fabric, pillow, soft pack | cloth (pillow: pressure) [S8] |
| Jelly, wobble | soft body; for fabric cloth is better [S12] |
| Liquid, smoke | Mantaflow domain + flow + effector [S13] |
| Powder, crumbs, hair | particles; hair ignores colliders [S13 collision page] |
| Stains, wet marks, footprints | dynamic paint [S15] |

## 2. Before any sim
Apply scale [S1]. Normals outward [S13]. Nothing starts intersecting [S8]. Save the .blend (else caches live in memory or fail) [S2, S8]. Frame range set in the cache, positive frames [S4]. Play Every Frame for fluid Replay [S13].

## 3. Small objects (mm): what breaks, the fix
| Solver | Breaks | Fix |
|---|---|---|
| Rigid | 40 mm default margin: gaps or odd hull [S3, S5] | M02, M04 |
| Rigid | tunneling [S20] | M03; thicker hidden proxy; primitives (M05) |
| Rigid | manual: small objects unstable, ideal 20 cm [S1] | scale up k, gravity x k (M04) |
| Rigid | slow parts fall asleep | M21 |
| Cloth | rests 31 mm off by default, floor 1.8 mm | M06 |
| Cloth | 0.3 kg per vertex | M07 |
| Soft body | only vertices collide by default; plane falls through a cube [S12] | subdivide soft mesh more than collider; Error Limit about half edge length [S12] |
| Fluid | walls thinner than a voxel leak | M08. Size is real: gravity is converted by domain size [S14], so model true size |
| Particles | pass through at speed | Adaptive subframes [S15] |

## 4. Steps and script
Rigid (not run; https://docs.blender.org/api/4.5/bpy.types.RigidBodyWorld.html):
```python
import bpy
sc = bpy.context.scene
w = sc.rigidbody_world; w.substeps_per_frame = 60; w.solver_iterations = 20
for o in w.collection.objects:
    r = o.rigid_body; r.use_margin = True
    r.collision_margin = 0.1 * min(o.dimensions)
    r.use_deactivation = False
w.point_cache.frame_start, w.point_cache.frame_end = 1, 120
bpy.ops.ptcache.free_bake_all(); bpy.ops.ptcache.bake_all(bake=True)
```
To keys (not run): select bodies, `bpy.ops.rigidbody.bake_to_keyframes(frame_start=1, frame_end=120)` [S40]. Still from cloth: go frame by frame from the start, then apply the modifier on the chosen frame [S8].
Fluid: domain = tight box; Flow (Inflow / Geometry / Outflow) [S13]; Effector for the vessel; cache type All or Modular, set the folder; bake; Resumable costs disk [S13].

## 5. Settings
| Setting | Default | Use | Cost / limit |
|---|---|---|---|
| Rigid substeps | 10 [S5] | M03 formula | over 1000: redesign [S1] |
| Solver iterations | 10 [S5] | raise for stacks, constraints [S1] | time |
| Split impulse | off [unsourced] | objects blasting apart | stacks less stable [S2] |
| Cloth quality steps | 5 [unsourced] | raise first (M12) | time |
| Cloth collision quality / distance | 2 / 15 mm [S9] | self collision on for close-ups [S8] | |
| Collider outer thickness | 20 mm [S11] | lower for close contact | min 1 mm [S10] |
| Impulse clamping | 0 = off [S9] | tight folds exploding [S8] | |
| Sewing force | 0 = unbounded | set a limit [S8] | |
| Pressure | off | pillows, pouches; needs closed mesh [S8] | |
| Fluid resolution | - | voxel = longest side / divisions [S13] | memory grows about cubically [unsourced] |
| CFL / timesteps | - | lower CFL, raise max for fast flow [S13] | time |
| Viscosity | kinematic m2/s; water 1.0e-6 [S13] | | |
| Particle seed, wind seed | random per object for force fields [S11] | record it | |

## 6. Repeatability and delivery
Baked cache replays the same [S4]. Re-baking is not promised: thread order and compilers change float results [S21, S22]; rigid with deforming colliders wanted `-t 1` [S22]. Save: .blend, `blendcache_<name>` (tick Disk Cache) or fluid cache folder, Blender version, seeds, script. For another machine or version send keys or meshes (M10, M11). Fluid has its own cache; others share the general one [S13, S4]. Cloth: same subdivision for viewport and render [S8]. Cache step above 1 changes results [S4].

## 7. Lessons
| Wrong | Evidence | Fix |
|---|---|---|
| Part of an object hanging over nothing passed the eye | our lay-down review (own work) | gate: every end has support and a contact shadow |
| Pose tuned by eye, not solved | our drape and two-cylinder solvers replaced it (own work) | solve, then render |

## 8. Faults
| See | Cause | Fix |
|---|---|---|
| Frame renders in start pose | not baked (M01) | bake |
| Float above floor | margin / thickness | M02, M06 |
| Passes through | substeps, mesh shape | M03, M05 |
| Explodes on frame 2 | starts intersecting; constraint enabled mid-sim [S1, S8] | separate; clamp |
| Passive animated object ignored | Animated box off [S1] | tick it |
| Collider uses wrong shape | Collision modifier above deformers | put it last [S13] |
| Rigid ignores deforming mesh | known issue [S22] | Mesh shape, Deforming on, `-t 1` |
| Stale result | cache not cleared (force field edits) [S15] | delete bake |

## 9. Versions, engines
5.0: ZSTD caches only; old LZO/LZMA unreadable; smoke vorticity changes with time step [S24]. 5.2: experimental node hair and cloth on a new XPBD solver; not the 4.5 cloth, expect change [S25]. 5.3: no physics notes page found. Engines E1, E2, E7.
Examples: bottle (liquid fill: true size, thick proxy); shoe (laces: curve, not sim, for stills); furniture (cushion: cloth pressure, then apply); jewellery (chain: catenary or scaled rigid links).
Sources at the end.

## Sources
- [S1] Manual 4.5, rigid body tips, https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/physics/rigid_body/tips.rst
- [S2] Manual 4.5, rigid body world, https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/physics/rigid_body/world.rst
- [S3] Manual 4.5, rigid collisions, https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/physics/rigid_body/properties/collisions.rst
- [S4] Manual 4.5, baking, https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/physics/baking.rst
- [S5] rigidbody.cc v4.5.0, https://raw.githubusercontent.com/blender/blender/v4.5.0/source/blender/blenkernel/intern/rigidbody.cc
- [S8] Manual 4.5, cloth: introduction, collisions, physical properties, shape, cache, https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/physics/cloth/index.rst
- [S9] DNA_modifier_defaults.h v4.5.0, https://raw.githubusercontent.com/blender/blender/v4.5.0/source/blender/makesdna/DNA_modifier_defaults.h
- [S10] rna_cloth.cc, rna_object_force.cc v4.5.0, https://raw.githubusercontent.com/blender/blender/v4.5.0/source/blender/makesrna/intern/rna_cloth.cc , https://raw.githubusercontent.com/blender/blender/v4.5.0/source/blender/makesrna/intern/rna_object_force.cc
- [S11] collision.cc, object.cc, MOD_collision.cc v4.5.0, https://raw.githubusercontent.com/blender/blender/v4.5.0/source/blender/blenkernel/intern/collision.cc
- [S12] Manual 4.5, soft body: introduction, collision, forces, solver, https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/physics/soft_body/index.rst
- [S13] Manual 4.5, fluid: introduction, domain settings, cache, flow, effector, diffusion; collision, https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/physics/fluid/index.rst , https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/physics/collision.rst
- [S14] fluid_script.h, MANTA_main.cpp, fluid.cc v4.5.0 (Apache/GPL, read only), https://github.com/blender/blender/tree/v4.5.0/intern/mantaflow/intern
- [S15] Manual 4.5, particles: introduction, emission, cache; forces, https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/physics/particles/index.rst
- [S20] Erin Catto, Continuous Collision, GDC 2013, https://box2d.org/files/ErinCatto_ContinuousCollision_GDC2013.pdf
- [S21] Glenn Fiedler, Floating Point Determinism, 24 Feb 2010, https://gafferongames.com/post/floating_point_determinism/
- [S22] Blender issue 91183, developer comment (lichtwerk, 2021), https://projects.blender.org/blender/blender/issues/91183
- [S24] 5.0 physics notes, https://projects.blender.org/blender/blender-developer-docs/raw/branch/main/docs/release_notes/5.0/physics.md
- [S25] 5.2 LTS physics notes (14 Jul 2026), https://projects.blender.org/blender/blender-developer-docs/raw/branch/main/docs/release_notes/5.2/physics.md
- [S36] trimesh, poses.py, commit 87548dfe, MIT, https://github.com/mikedh/trimesh/blob/main/trimesh/poses.py
- [S38] Wikipedia: Euler-Bernoulli beam theory; Catenary (CC BY-SA), https://en.wikipedia.org/wiki/Euler%E2%80%93Bernoulli_beam_theory , https://en.wikipedia.org/wiki/Catenary
- [S40] bl_operators/rigidbody.py v4.5.0, https://raw.githubusercontent.com/blender/blender/v4.5.0/scripts/startup/bl_operators/rigidbody.py

