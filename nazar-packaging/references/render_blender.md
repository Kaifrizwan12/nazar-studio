# Rendering packs and products in Blender (Cycles): what made them read as real

Learned on a real job: a range of black-gloss and white cartons, hinge-lid packs, tins, tubes, and the products inside them, all
rendered in Blender as concept mockups. Every rule here fixed a render the owner rejected. Engines: `engine/render_math.py`
(rest pose, re-render list; plain Python, in CI) and `engine/blender/` (`surftex.py`, `helpers.py`; run inside Blender).

## 1. Board, not plastic
- Board is a hollow shell: Solidify ~0.3 mm, with the rim material set to the board core and the inner faces printed as the inside. Split lids on the true cut. Give each face its own maps: colour, foil to metallic, height to bump, gloss to coat weight.
- **A painted sheen gradient on flat art reads as AI slop.** Use real geometry and materials instead.
- Realism checklist, from the version the owner approved:
  - a fold radius of about 0.4 mm;
  - a hinge that is a soft crease, not a cut (the gap tapers to 0 at the back);
  - a modest die-cut gap, with the lid a hair proud;
  - crease stretch-greying, and flap seams that show the core;
  - about 0.2 mm of panel pillowing, and a slightly imperfect lid;
  - foil emboss about 0.1 mm deep with a crisp edge;
  - shallow depth of field as the small-object cue.
- Stacking luxury codes reads as forced premium. Subtract.
- Surface grain: procedural grain alone reads as plastic. Multiply a real texture photo into the base colour with `engine/blender/surftex.py` (env `SURFTEX="mat=tex.jpg:colourK:bumpK:tile_m"`, object-space box mapping, normalised to the texture's mean so the print keeps its brightness). Use one the client approved in writing if it is AI. Under a raking key, black board needs bumpK ≈ 0.45 and white ≈ 0.25.

## 2. Gloss black, foil, soft-touch
- Gloss black mirrors whatever is in its mirror path. Put a black flag there, or it mirrors the lit floor and looks silver. One thin, far strip light gives a single crisp line on the gloss.
- Foil on the same plane needs a soft panel above the gloss's mirror angle. The rougher foil catches it; the coat doesn't.
- Soft-touch matte needs low specular (IOR level ~0.2) and no sheen, or black reads grey.
- Keep look and exposure on separate lines in a scene script. A bad look name throws and silently skips the exposure.

## 3. Products (filters, paper, cut ends, leaf)
- Research the product, not only the pack: the `product-anatomy` kind in nazar-research, with at least 20 close-ups. A product modelled from memory reads as fake.
- **Masks from normals use OBJECT space.** Use `helpers.end_mask()`: a Vector Transform from world to object, then a threshold. In world space, a lying or rotated object's whole top side passes "normal.z > 0.9", and the end texture smears along the body.
- **Keep region tweaks masked.** Sheen, coat and subsurface for one region go through `helpers.region_mix()`. Global BSDF inputs leak onto protected areas, such as a tip colour the client already approved.
- **Thin rims with bevel weights.** A cut end needs a hairline rim; a tip keeps its rounded edge. Use per-edge bevel weights (`bevel_weight_edge`, Bevel modifier `limit_method="WEIGHT"`). Limit them to the outer rim circles, with a low weight at the cut end.
- **Acetate filter end:** a Voronoi distance-to-edge texture at a very fine scale (~18000), cap bump about 0.18 × cap and base about 0.10. A coarse cellular bump reads as a microphone grille.
- **A cut end (shredded leaf, fibre, foam) needs an end-on texture.** Use a cross-section photo or texture: packed, shadowed, with its own paper ring. Align that ring to the mesh edge, check feature scale (mm per shred) against the real object, and add a radial rim darkening. Light it with a small raking light aimed at the end (nazar-shoot `rigs.lowkey(foot=...)`). Prompts are in `../nazar-prompts/references/product_texture_prompts.md`.
- **Don't tile a texture that isn't seamless.** It shows a band at every repeat. Stretch one tile over the whole section when its grain runs along that axis.
- Remove decorative artefacts an image model adds to textures (zig-zag "chain lines", watermarks, borders) before mapping them.

## 4. Range rule worth offering early
Carry each SKU's pack colour onto the product itself: a band or ring at a join, edged in the house metal (metal, colour, metal). Before re-rendering anything, check where it shows. An open pack may hide that part of the product, so those shots need no re-render.

## 5. Pose and physics
- Nothing floats and nothing intersects. For an object resting across another, use `python engine/render_math.py rest --r1 --r2 --len --dist --yaw`. It solves the tilt so the gap between the axes is exactly r1 + r2, and it says if the object would tip: the centre of mass must lie between the foot and the contact.
- A lying pack with its warning on a side panel can't show the stamp face up and the warning upright at once. Rotating it 180° shows the other side. Decide which face carries the shot before posing it; don't fix orientation by yaw.
- Parented objects (a lid on a hinge empty) must be skipped when re-centring the scene, or they get offset twice.
- Text inside a flip-top lid is seen from inside, and the lid opens upside down. Draw that art flipped top to bottom in outside-UV space.

## 6. Script hygiene (the silent failures)
- `mesh.materials.clear()` zeroes every polygon's material_index. Re-mark per-face slots after re-adding materials (`helpers.remark_faces()`), and check the result with the dump below.
- Give every scene script a `DEBUGOBJ=1` mode that calls `helpers.debug_dump()` and exits: each mesh with its parent, slots, face indices and world bbox. A "stray object" in a defocused render was the pack's own side panel, and the dump settled it in 10 s.
- After editing a long one-line statement, check that the link or call is still there. A trailing comment can swallow it, and the texture silently drops to a flat colour. Use `helpers.assert_linked(mat, "Base Color")`, or do a 10-second low-sample render.
- Env bundles in bash must be arrays: `C=(A=1 "P=$path")`, then `env "${C[@]}" blender ...`. A path with a space splits a string, and the render silently gets nothing.

## 7. Re-render only what changed
After an artwork change, `python engine/render_math.py rerender shots.json --changed back,left` lists the shots whose camera actually sees the changed faces. Shots on no page are marked optional.

## 8. Colour that was approved elsewhere
To match a shade the client approved in another render, measure it in both (`../nazar-study/engine/match.py compare`: mean RGB, B/R ratio). Fix it with light colour and exposure, never by changing the approved material. Re-measure after every light change: a warm key or a cool rim shifts a cream by about 0.05 B/R.
