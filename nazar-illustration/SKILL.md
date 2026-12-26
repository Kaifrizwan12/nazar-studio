---
name: nazar-illustration
description: Nazar Studio's illustration kit. Use when Claude should draw (spot and editorial illustrations, simple characters, icons, pack illustrations, patterns, pen-and-ink or riso looks, math and generative art), and for series that grow (daily or 365 drawing projects, visual journals, collection walls), with code that behaves like a human hand, via engine/ink.py (pressure strokes, real corners, hatching, stipple, offset print flats, print grain). Concept first, a one-thing-at-a-time look-and-fix loop. For complex figurative scenes, or when code drawing fails review after a few rounds, also hand over a ready image prompt (Gemini or similar) for use with client approval. Kaif's own sketches are traced with nazar-core/engine/trace.py instead.
---

# Nazar illustration

Read `../nazar-core/SKILL.md` first. **The user's prompt leads; take only what the job needs from here.**

## Where code drawing shines, and where it doesn't
- **Shines:** small, sharp concepts built from a few objects. Lines, tools, icons, spot illustrations, patterns, hatching, op-art and math art. Reference: `examples/pencil_cursor.py`.
- **Struggles:** complex figurative scenes (several people, clothes on bodies, precise hand actions) and photorealism. Make at most 3–4 honest rounds, then simplify the concept, **and** offer a ready image prompt for the advanced version (to be used only with the client's written approval). The `examples/helping_hands.py` stress test, with its Gemini prompt in the header notes, shows this route.
- Cute for its own sake reads childish. Keep Kaif's register: sober, one wink.

## Everyday objects and series
For object illustrations (spots, collections, daily or weekly series), read `references/objects.md` (read at a glance, charm without a face, the one-page style sheet, drift checks, the ship checklist) and `references/colour.md` (palette frame, value first, Chevreul's contrasts, print-made palettes, 11 measured palettes). Short version:
- Silhouette test first. One view, one defining feature, built on a type solid.
- Three line weights, one light for the whole series; shade and highlight are each one flat shape.
- One twist per object, and the object stays whole. A prop or garment reads; posture alone rarely does. No faces by default.
- Palette: one ground, 2–3 flats, one accent under 15%, one neutral. Settle value before hue. Lock it in hex, rotate within it, never add a colour.

## Rules
1. **Concept lock first.** At the top of the scene script, write the idea in one sentence, the focal point, the light, the budget (paper + ink + 3–5 flats + one accent; 3 line weights) and what it must say. Propose 2–3 concepts and let Kaif pick before drawing anything sizeable.
2. **Draw like a hand** (`engine/ink.py`):
   - Filled pressure strokes with taper.
   - Key points through centripetal Catmull–Rom splines.
   - Low-frequency wobble only.
   - `corners=True` for anything with corners.
   - Tone from hatching and stipple, not blur.
   - Flats offset like print.
   - `hand=0` for deliberately mechanical parts, such as the vector half of the demo.
3. **Paint order is depth.** Run backgrounds past the frame. Hide joins: tops tuck under rims, limbs start under clothes.
4. **Look, then fix one thing.** Render, open the PNG, name the most visible fault, fix only that. Check for:
   - the image contradicting the brand message,
   - a shape reading as something it isn't,
   - occlusion errors,
   - flat-on-flat value with no edge,
   - spline-rounded corners,
   - AI tells (gradients, glow, uniform jitter).
5. **Archive grammar, never copies.** Study CC0 and public-domain sources (Met, Smithsonian, Rijks, BHL, pre-1929 cartooning manuals, Pennell on pen drawing). Never trace other artists.

## Engine
`engine/ink.py`:
- `Sheet(w, h, paper, seed, hand)`
- `stroke(pts, width, taper, pressure, closed, corners)`
- `flat(pts, colour, offset)`
- `hatch(poly, angle, gap, tone 1–4)`
- `stipple(poly, n)`
- `save(base, riso=True)`: print look, occlusion kept
- `save(..., overprint=True)`: true riso overprint
- helpers: `ellipse_pts`, `arc_pts`, `catmull_rom`
- `with s.group(dx, dy, rot, pivot, scale):` places a whole object (rotate, move, scale) in local coordinates; line widths stay fixed, so line weight is consistent across a series. Groups nest.
- 3/4 view: `box(x, y, w, h, d)` gives the front, top and side faces; `rect3d`, `rotate3d` (hinges: laptop screens, book covers, lids) and `oblique` project to the page. A 2D rotation is not a 3D recline: open things with `rotate3d`.
- `python engine/ink.py --selftest` (known answers, in CI). `Sheet(paper=None)` draws a transparent piece for a series.

## Series engines (collections, daily/weekly series)
- `engine/style_lock.py`: the one-page style sheet as JSON. `st.sheet()` gives a Sheet whose `fill`/`line` accept only palette names and line roles (an off-palette colour raises); `style_lock.py check style.json *.svg` flags off-palette colours, too many colours per piece, and drift (colours only one piece uses).
- `engine/parts.py`: 15 everyday objects on a baseline (cup, mug, bottle, can, jar, book, plant, shoe, ball, teapot, phone, fruit, ticket, pot, candle) + `pack()` for rows. For layout mockups and as bases to dress; a real piece still gets its own drawing.
- `engine/series.py`: slots (grid or section-ordered blocks, e.g. 8×4 month blocks), fill one slot at a time (never overwrites), render the whole collection over ONE container SVG (shelf, rack, cabinet) with pieces standing bottom-centre, label empty slots, cut into seamless strips per platform profile (`behance`: 2800 px wide, under 32 MP and 10 MB).

- `engine/pop.py`: the pop-line look (one even warm-black line, flat fills, patterns, hands as one silhouette, faces). `engine/objects.py`: object families with a size and an after-state (half drunk, muddy, charging). `engine/shelf.py`: a bordered page with an uneven shelf unit that seats any family in any cell. `engine/sheet_qa.py`: checks for a sheet that grows day by day (put the project palette in the layout JSON), plus an eye checklist. It cannot judge whether a drawing reads: eyes do.
- Read `references/clutter_composition.md` before placing more than about 6 objects in one picture.
- Clean-line looks: `hand` at most 0.15, no taper, even pressure, and `filled()` so colour never spills past the line.

## Growing series (a page that gets one entry a day)
Read `references/growing_series.md`. Engines: `engine/seat.py` (size and centre by the drawn pixels), `engine/print_wear.py` (hand-printed finish that stays stable as the page grows), `engine/grow.py` (versioned daily panels, only the changed one to re-upload).

## Real handwriting
For letters, signed notes and hand-written titles use the person's own hand, never a script font: `references/handwriting.md`, with `engine/lift_ink.py` to lift the ink from a photo and find touching lines.

Examples: `python examples/pencil_cursor.py` → `exports/illustration/`.
