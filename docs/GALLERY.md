# Gallery: the work behind the kits

[Back to the README](../README.md)

## A pack system, end to end

![BAGH: five frosted fruit pouches as one family, the Behance cover made by the skill](../assets/demo-pack-cover.jpg)

**BAGH** is a dried-fruit brand built by Nazar with these kits, from brief to press files. It's a real client job; the name is a stand-in until the client locks theirs.

- **29 packs, 10 structures, 5 lines.** 100 g frosted pouches, 30 g singles, chips bags, a kitchen range, occasion kits, a gift box, a multipack, a mailer and a counter display. They share one family code: a giant fruit name, one tint per fruit, three inks.
- **One master file per pack.** Every pack is one SVG in mm with named ink layers. Code builds both branches from it, so the print file and the mockup can never drift apart.

![One master SVG becomes a press PDF with a page per ink, then a frosted-film render and a lit scene](../assets/demo-pack.jpg)

- **The press branch.** `press_pdf.py` writes 39 concept press PDFs: the composite, one page per ink plate, the cut and crease lines in magenta, and true trim and bleed boxes. It also writes a colour spec and a readiness report that splits what is blocked on the printer from what is ours to fix.
- **The picture branch.** `film.py` draws the frosted film from seven physical cues: sharp where the fruit touches the film, milky where there's air, the tint filtering the fruit, coloured shadows. No AI draws the pack, ever. AI is allowed to make only empty backgrounds, and those are stamped.
- **One QA gate.** Change one thing, and every line rebuilds and gets re-checked: text by OCR, layout gaps, image overlap, words that would name another product, bleed and scale. The client deck (27 pages) and the 26 Behance panels come from the same pages, with a fit-or-fail text guard.

![29 packs, one family: every BAGH pouch, chips bag, kit and box](../assets/demo-pack-family.jpg)

![Every side of a BAGH pack: front, back, side, base from below and 3/4 on one sheet](../assets/demo-views.jpg)

![Six Behance pages made by nazar-story, six different devices: a hero with its colour edge, a fanned hand of backs, a tilted bag bleeding off the page, front-and-back couples, a standing 3/4 trio, the studio contact page](../assets/demo-story.jpg)

**A case study that never repeats itself** (built with `nazar-story`). Every pack's front and back is in the deck, and each page uses its own device: a hero with its colour edge, five tint columns, a fanned hand of backs, a front-over-back specimen grid, one bag tilted and bleeding off the page, front-and-back couples, a standing 3/4 trio, a dark backs page. One flats page lists all ten dielines with grams and flat size in mm. The Behance cut closes with a studio contact page. Overlaps (couples, fans, tossed bags) are composed into one image first, so the deck's no-overlap guard still holds. Nothing is pasted in with its own background: studio views are re-set onto the page colour, print flats lie on the page like ink, structure pages show the box beside the sheet it folds from, and the family page is cutouts on the page, never a contact sheet. A picked photo goes where it carries the story, not at the end.

<table><tr>
<td width="34%"><img src="../assets/demo-flavour-cycle.webp" width="100%" alt="Cinematic flavour-cycle film: eleven BAGH packs, each pushing in slowly under a light sweep, handed over by a crisp light-edge wipe, ending on the BAGH card"></td>
<td><b>Flavour-cycle films</b> (built with <code>nazar-shoot</code>). One script turns the pack renders into films: one 16:9 film per line for Behance, and phone-size 4:5 films for the client. They're cinematic, not slideshow cuts: each pack holds for 1.2 s with an eased push-in and a slight sway, the name type behind it drifts in soft focus, and a light sweep crosses the film. Packs hand over with a crisp diagonal wipe that has a light edge, and a feathered blend is banned because it doubles the type. A tight contact shadow keeps the seal teeth and notches sharp. The engine works for any product range, with presets for Reels, Stories, TikTok, Shorts, LinkedIn, X and Behance, and a built-in flash-safety check (WCAG 2.3.1). Before any video renders, four stills (start, mid-shot, mid-wipe, next) are shown for a yes. Rules: <a href="../nazar-shoot/references/motion.md"><code>motion.md</code></a>.</td>
</tr></table>

**Made generic for any product:**

![Composers on the BAGH packs: a fanned hand of five pouches, a chips bag front-over-back couple on mango, a mulberry pouch bleeding off the page, a seeded flat-lay scatter, every shadow from one light](../assets/demo-composers.jpg)

- **`composers`** (nazar-story) builds a whole product group as one picture: fan, couple, row, stack, cascade, bleed hero, grid, scatter and edge extension. Every shadow falls from one light, with a tight contact line that keeps notches and seal teeth. A true-scale row refuses to run without real millimetres, because packs that look bigger than they are break consumer law in the EU, US, UK and India. It works the same for bottles, cans, jars, tubes, books and devices, and it warns when a deck uses the same device twice.
- **`flavour_cycle`** (nazar-shoot) makes the films above for any range. It has 12 platform presets, cinematic or snap cuts, loops that end on the first frame, cuts on the beat and a WCAG flash-safety check.
- **`handover`** (nazar-pitch) builds the client, portfolio, printer and social folders from one manifest. Names are safe on any OS, every file gets a checksum, and a stale render is caught before it ships. It writes a handover note listing the licences and any AI use. Old files are moved aside, never deleted. A dry run says exactly which portfolio panels to re-upload: on BAGH it matched the delivered client folder, 56 of 56 files.

**Every side, no 3D.** `nazar-packaging/engine/views.py` builds one sheet per structure (front, back, side, base from below, 3/4) from the pack renders and print art. It knows a doypack has no side panel, a pillow bag's fin is on the back and a box pouch base has no diagonal folds. `nazar-dieline/engine/base_fold.py` draws the doypack base: the gusset folds in, then out. Rules: [`views.md`](../nazar-packaging/references/views.md).

## Plan the shot before the prompt

A generator averages; a photographer decides. `nazar-shoot` plans every product shot in numbers before a word of prompt is written, then keeps the pack's print ours whichever route makes the scene.

![A shot plan: top and side view of camera, product and three lights, the key's shadow direction, and the lights that would mirror into the lens drawn in red](../assets/demo-shotplan.png)

- **`shotplan.py`** turns a camera, light and finish spec into the field of view, depth of field, signed keystone, each light's hardness and penumbra, shadow direction and length, falloff and key-to-fill in stops, colour-temperature clashes in mired, the glare each light throws on a satin, gloss or foil face (the "family of angles"), and the floor's reflection strength (Fresnel). It warns, suggests the nearest clean light position, writes the diagram above, the plate prompt and the composite arguments.
- **`proxy.py`** is the stand-in route: the model lights a blank, unprinted pack of the same shape inside the scene, and our exact render takes its place with the stand-in's shading and highlights. The model's real shadows and reflections stay; our print is never regenerated.

![The proxy route on a synthetic test: left, a plate with a white stand-in lit from the left and its cast shadow; right, our printed pack in its place, carrying the same light, the shadow untouched](../assets/demo-proxy.jpg)

<table><tr>
<td width="42%"><img src="../assets/demo-proxy-hand.jpg" alt="Hands tearing open a mango pouch against a sunlit orange wall"></td>
<td><b>On real work: hand-held.</b> The model drew two hands tearing a blank green stand-in; <code>proxy.py --key green --occlude --clip --quad</code> put the exact mango pouch in. The fingers stay in front, the tear and the slice are the model's, the creases and the sun are carried onto our print, and the green spill on the skin is cleaned. The plate is stamped as AI.<br><br>
What it took, and what the kit now checks:
<ul>
<li><b>Green key, not white</b>, on warm plates: shaded white and shaded skin are the same colour.</li>
<li><b>Fruit stays in front:</b> banana and leaf green carry red, the stand-in carries blue (self-tested).</li>
<li><b>No dark rims</b> from the art's transparent pixels when the print is softened or bent over creases (self-tested).</li>
<li><b>Six realism gates</b> before anything ships: beside a real photo at 100%, one or two packs, the whole moment, a gesture the hand would make with no camera, flat art only where the pack is flat, every edge zoomed. A five-shot set taught them: only this shot and the drying line passed.</li>
</ul></td>
</tr></table>

<table><tr>
<td><b>On real work: the drying line.</b> Five pouches hung from a line on wooden pegs, the way fruit is dried. The plate is the model's: an empty wall, a rope and pegs, stamped as AI. Each pouch is our exact render, seated by <code>composite.py</code>. Each one hangs at its own angle from its peg, and the shadow on the wall comes from the same sun as the peg shadows already in the plate. That match is what passed the realism gates. It closes the case study as the thank-you page.</td>
<td width="42%"><img src="../assets/demo-drying-line.jpg" alt="Five fruit pouches hanging from a rope on wooden pegs against a sunlit wall"></td>
</tr></table>

- **`nazar-research`** goes first on every job. One `research/` folder per project grows as kits join: `dataset.py plan --kit packaging,logo` lays out the angles and targets, `harvest <page>` pulls a product, retailer, award or archive page's images (checked as real images, de-duplicated, logged with source and rights), `sheets` makes contact sheets, and `codes.md` sorts what the shelf shows into fading, dominant (the cliché) and emerging codes. The `nazar-researcher` subagent runs it in the background and hands back a one-page summary, counts and gaps. How to research was researched first: the plan-reflect loop behind deep-research agents (Stanford STORM), snowballing (Wohlin), saturation (Guest et al.), lateral reading (Caulfield's SIFT), semiotic codes and Romaniuk's fame × uniqueness test.
- **`nazar-study`** is the research step with a camera person's eye: `look.py` measures 6-20 references from the masters into a target look (`set`), and `compare` lists how far our image sits outside it, biggest gap first, with the fix. The kit carries the still-life lineage (Cotán to Penn and Leutwyler), cinematographers' light (Deakins, Subrata Mitra, Willis), open-access archives and the vision-science and forensics papers behind the rules.

## Renders that read as real

A week of 3D product renders on a real job taught the kits what makes a macro shot believable, and what silently breaks one. Each fix is now an engine with a self-test, or a rule with the evidence.

![Four engines on synthetic input: a stick resting across another, solved so it touches and checked so it won't tip; a low-key light rig in top view with fills linked to the product only; an approved shade against a new render, measured, with the fix; one chapter of a case-study scroll in order, with the colour jump at each joint](../assets/demo-render-kit.jpg)

- **`render_math`** (nazar-packaging) poses one object resting on another. It solves the tilt so they touch, with no floating and no overlap, and says when the pose would tip. After an artwork change it lists only the shots that actually see the changed face.
- **`rigs`** (nazar-shoot) is the low-key still life as data: a warm key raking low, a cool rim, and fills that light the product only, so the floor stays black. Fill scales with how white the product is. It also focuses on a world point and checks that every hero detail sits inside the depth of field: at 85 mm, f/16 and 20 cm, the sharp zone is about 3 mm.
- **`match`** (nazar-study) answers "does it match the one the client approved?" with numbers: warmth (B/R), brightness, and the exposure change in stops. "Chic and low-key" is a number too: the reference measured mean 24/255 with 72% of its pixels near-black.
- **`scroll`** (nazar-story) makes a long Behance case study read as one piece. It cuts one ground per chapter, sets the chapter opener in the hero render's own headroom, orders renders by edge tone with flats last, builds the family grid from whole renders, measures every page joint, and writes 100% crops for the reviewer. On the job it caught a bright page we had just inserted into a dark chapter.
- **Blender helpers** (nazar-packaging): object-space end masks (a world-space mask smeared a cut-end texture along a lying product), masked material tweaks, a check that every texture link is still there, a scene dump, and real surface texture for board. The rules are in [`render_blender.md`](../nazar-packaging/references/render_blender.md) and [`render_ops.md`](../nazar-shoot/references/render_ops.md): preview every shot, review, get the OK, then run one final queue, one job at a time.
