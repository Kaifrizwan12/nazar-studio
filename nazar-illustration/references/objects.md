# Everyday objects: draw them so they read at a glance, give them charm, keep a series of them consistent

Load this for object illustration: spot objects, icon-like objects, object collections, daily or weekly series. Rules carry their source. PD = public domain, free on Internet Archive, Gutenberg or HathiTrust. "Observed" means seen across a viewed study set of about 55 object illustrations (crate labels 1930s–50s, 1921 seed-packet sheets, Alain Grée, Mary Blair, Jiyung Lee, Jill Tran, Christoph Niemann, Kristian Mensa, Potter, Konashevich). [IDEA] means studio practice with no published source.

## 1. Read at a glance
- **Silhouette test first.** Fill the outline black at thumbnail size. If you can't name the object, redraw it before adding colour. Block the outer contour first, then the inner lines. (ICS *Still-Life and Figure Drawing*, 1925, Sec. 2 paras 15–17, PD)
- **Choose the contour that carries the character**: a teapot's belly and spout, a block's hard edges. (ICS Sec. 1 para 58)
- **One view, chosen for the silhouette, plus one depth cue** (an ellipse for an opening, a visible lid, a handle). Observed defaults:
  - cups, jars and bottles: side view, opening as an ellipse
  - fruit: side view or a slightly raised 3/4, with one leaf or cut
  - tickets, cards and books: front-on, flat
  - tins and packs: front face plus one side edge (`ink.box`)
  - gadgets: the side that shows the lens or trigger
- **Keep one defining feature and drop the rest.** "I never count the feathers in the wings; I just count the wings." (Charley Harper) "The simplest poster is always the most effective." (Price, *Posters*, 1913, p. 5, PD)
- **Every object is a type solid:**
  - box: books, phones, packs
  - cylinder: bottles, candles, mugs
  - sphere: balls, teapots, fruit
  - frustum: tumblers, flowerpots
  - hemisphere: bowls

  Draw the square before the circle, and remember that ellipses flatten toward eye level. (Merington, *Object Drawing*, 1929, pp. 40–42, 54–60, PD) In code: `ink.box`, `rect3d`, `rotate3d`, `oblique`.

## 2. Line, light and shade
- **Three line weights at most:** contour, inner detail, and one accent. Nearest parts get the boldest line and the farthest are left unaccented. Thicken on the side away from the light and at the bottom. Draw each line in one stroke, never at an even ruled width. (ICS Sec. 1 paras 57–59)
- **Make the base weight a series constant.** `ink.group` keeps line widths fixed when an object is scaled, so a small object and a big one carry the same line.
- **Decide the light before the shade, and use the same light for the whole series.** The shade is one flat shape on the side away from the light, the highlight is one white or paper shape, and an optional cast shadow uses the shade colour. No gradients unless the whole series uses them. (Matthews, *Commercial Art and Cartooning*, 1925, pp. 23–24, PD; observed on crate labels)
- **A hero object in 2–3 values of its own hue, plus a white highlight shape.** This is the crate-label method, and it reads from across a room. (Observed)

## 3. Charm without a face
- **One twist per object, and the object stays whole.** "A slight twist that takes the idea away from the obvious." (Briggs, *How to Draw Cartoons*, 1926, Ch. III, PD) Push the exaggeration in steps and stop at the last one that still reads as the object. (Lederer, *Cartooning Made Easy*, 1923, pp. 14–15, PD)
- **The twist that lands is a prop or a garment** (a cloth tied over a lid, a sleeve knitted as a sweater, porcelain pattern on a spray bottle), or a **reading** (bananas as a horse, tape rolls as wheels: Niemann, Mensa).
- **Posture alone rarely reads in a still image.** Tested: a lean or recline looked like falling or an error until a prop explained it. If you use posture, lean the object *on* something.
- **Faceless objects act through posture and secondary action** (Lasseter on Luxo Jr., 1987). A straight line comes alive with a slight wave or kink. (Lutz, *Animated Cartoons*, 1920, pp. 153–155, PD)
- **Exaggerate the size relationship, not the detail:** a giant bottle next to small mice (Potter, 1909, PD).
- **The thumb test** [IDEA]: cover the twist and the object must still read. Uncover it and the twist must land in one second, with no caption.
- **Too far:**
  - eyes and a mouth on everything (a generic mascot; every object looks alike)
  - two twists in one object
  - arms and legs growing out of a tin
  - heavy rendering
  - a pun that needs a caption

## 4. A series of objects (dozens to hundreds)
- **Write the one-page style sheet before piece 1:**
  - the palette in hex, with names and shares
  - the line colour locked to one hex
  - the base stroke and its multipliers, and the cap shape
  - the shape language and corner radius
  - one light direction
  - the scale rule
  - do and don't examples

  (RMCAD illustration-system guide; Speckyboy illustration guideline; model sheets) Lock it in code (`style_lock`, when available) rather than in memory.
- **Scale by rule, not by eye** [IDEA]: pick a unit object (a cup = 1), so a pot = 2 and a phone = 1.5. Every slot holds its object the same way: same baseline, same margin, same centre of mass. (Observed: the 1921 seed sheets keep one frame and swap the plant.)
- **Rotate within the palette and never add a colour.** One poster series uses 7 colours with 3 per poster (Biabum for Salva Bar). Keep one reserved colour for the rare event. [IDEA]
- **Parts library:** handles, lids, straps and a hand, drawn once in the system's line and reused. Trace a reused element from the approved one; don't redraw it from memory. (Lutz p. 154; Lederer Lesson 22, scrap sheets by category)
- **Review cadence** [IDEA]: a contact sheet of pieces 1, 5 and 10 against the sheet, then one every 10 pieces, and a full review at 50 and 100. The sheet changes only at a review, and the change is dated.
- **Drift checks** [IDEA]:

  | Drift | Check |
  |---|---|
  | line weight creeps | the sheet's line sample next to the piece at 100% |
  | palette "improved" by eye | eyedrop every flat against the hex list |
  | objects change size | overlay the slot grid |
  | light flips | look only at the side the shade is on |
  | the twist count rises | one twist per object |

## 5. Before an object ships
1. The black fill at thumbnail size names it.
2. One view, one defining feature, the right solid.
3. Three line weights at most, at the series' base weight.
4. The same light as every other piece; shade and highlight are each one flat shape.
5. Only colours from the locked palette.
6. One twist, and it passes the thumb test.
7. It sits in its slot by the scale rule.
