# Clutter composition: how to arrange many everyday objects in one drawing

Read before placing more than ~6 objects in one picture (a shelf, a desk, a room poster, a growing series).
These rules come from reading dense pop-line posters and room scenes by eye: busy room posters with a shelf unit and
a tile border, a calm room with a figure at its centre, and a scene where a giant object is used as furniture.
They are written to be applied, not admired. Engines: `pop.py` (line, fills, hands), `objects.py` (families + traces),
`shelf.py` (container + fitting), `sheet_qa.py` (checks).

## 1. The container gives the order; the objects break it
- One clear structure holds the clutter: a shelf unit, a cabinet, a table top, a bordered page. It is drawn soft
  (big corner radii, lumpy edges), never as a ruler grid.
- **Uneven cells.** Neighbouring cubbies differ in width (ratios 0.75–1.3); at least one cell spans two rows. Equal
  cells read as a template sheet.
- **Something breaks every boundary type** at least once on the sheet: a tall thing pokes over its cubby top
  (≤ 15 %), a cable or tail hangs over a lip, a stowaway sits on the unit's top, a figure's arm or tool crosses the
  frame, a leaf leaves the pot's cell.
- The border is its own little world: tiles of **uneven length**, each a different pattern (checker, stripes, rings
  from a corner, polka, sparkle, waves), separated by ink lines. Patterns repeat around the frame, never in sequence.

## 2. Depth with no perspective
- Cubbies show depth by **one ink side plane** (inner left wall) and a lighter **floor strip** at the front, never by
  vanishing points. Everything else is frontal or a gentle 3/4.
- Overlap is the only depth cue inside a cell: the front object covers 10–30 % of the one behind. **No kissing
  edges:** two outlines either overlap clearly or keep a gap of ≥ 3 line widths.
- Objects stand ON something: the cubby floor, a table, a rug. Nothing floats except steam, confetti and marks.

## 3. Scale: three sizes, mixed
- Big (the day's hero, fills 80–90 % of its cell), middle (a partner object: glass next to the bottle, chips next to
  the cards), small (a crumb, a snail, a cork, a drop). Every cell has at least a big and a small.
- Scale jokes are allowed once per area: a tiny person on a giant mug, a snail on a shoe.

## 4. Context pairs (the story is in the partner)
- An object rarely stands alone: give it the thing it was used with or what it left behind.
  mug + spoon + stain · bottle + glass with lipstick + wine ring · cards + chips + one card running away ·
  phone + cable + sweat drops · plant + watering can + puddle · shoe + mud + untied lace · pot + lid ajar + steam.
- The **after-state** rule: draw the object after the day happened to it (half drunk, open, spilled, worn, charging).

## 5. Rhythm and colour across the sheet
- Alternate tall/short and wide/narrow along a row (a skyline, not a fence).
- Tilt: most objects upright, one or two per row tilted 5–10° (tipsy, leaning, falling over).
- Neighbouring cells never share the hero's main colour; each palette colour appears in 3+ places spread across the
  sheet (confetti balance). Cell interiors vary in 2–4 light tints so cells don't merge.
- An object never takes the colour of its cell; if it must, give it an outline-heavy white part to separate it.

## 6. Empty space is earned
- Wall space gets sparse marks (brick "T"s, dashes, dust), roughly one per 30–40 mm², never near a busy cell.
- Each cell keeps ~10–20 % air around its hero: full, not crammed. The top of a unit carries 2–4 container props
  (a lamp, a calendar or counter, a stowaway) spread out, tall and short alternating.

## 7. People in the clutter (rare days)
- A figure gets a tall or spanning cell, or stands in front of the unit. The pose must read in one glance: the
  action object at the face or hands (camera at the eye, cup at the lips, phone at the face).
- **Hands** are one silhouette (palm + fingers + thumb in a single outline) with short interior lines splitting the
  fingers (`pop.mitt`). A held thing sits between palm and fingers: the near hand is drawn after the object and its
  fingers lie over it; the far hand is drawn before and only its fingertips (or one finger on a button) show.
  Never outline fingers one by one, never show a far hand that floats free of the object.
- The figure is monotone or two-colour; its striped/patterned shirt is the one busy pattern in that area.

## 8. Order of drawing (so overlaps come out right)
border → wall → wall marks (skip where things will go) → unit → cell interiors (tint, side plane, floor strip) →
per cell: stains/shadows → back objects → far hand → hero → near hand → traces (steam, drops, motion) → day tag →
container props on top → boundary crossers last.

## 9. Growing series: the rules that keep day 300 as good as day 3
- Object scale is fixed for the year; the container grows, it does not zoom (cubby sizes stay in one family).
- A new day never re-arranges earlier days. Plan the cells for a week or month ahead; fill them in order.
- Check each new day against its neighbours (colour, family, tilt) and the whole sheet (balance) with `sheet_qa.py`.
