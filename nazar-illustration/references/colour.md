# Colour for flat illustration

For object illustrations, spots and series in flat colour, riso or screenprint looks. Pair it with nazar-colour for brand palettes, OKLCH ramps and contrast checks. Rules carry their source. PD = public domain.

## Build the palette
- **The frame** (observed in 10 of 11 measured palettes):
  - one ground, 30–65% of the area
  - 2–3 main flats
  - one accent under 15%
  - one neutral (paper, cream or near-black) to anchor the values

  Pick the accent last: the hue furthest from the ground and the smallest area.
- **What matters is how the colours are chosen and placed, not how many there are.** Chéret's posters were built from red, yellow and blue in "violently opposed masses". That is the loudest a palette can go and still work. (Price, *Posters*, 1913, pp. 7–8, 25, PD)
- **Settle value first, then hue.** Three value steps (dark, mid, light) read at any size. If the image reads in greyscale, you can change the hues freely. Most failed palettes are a value error that looks like a hue error. (Munsell, *A Color Notation*, 1905, paras 21–23, PD)
- **Balance by area.** A small, strong-chroma hero sits on a large, weaker ground, with about twice as much of the weaker colour. (Munsell para 77)
- **Separate the hero by temperature:** a warm hero on a cool ground, or the reverse. On a dark navy or green ground, a small orange or pink hero glows. (Observed: crate labels, Jill Tran)

## Colours change each other (Chevreul, 1839, PD, Gutenberg #76939)
- Two colours side by side look as different as possible, in tone and in hue (para 16). Swatch every pair at its true size and viewing distance before you lock it (para 85).
- A deep colour next to black makes the black look weaker and the colour lighter (para 53). Black next to green looks reddish (para 56).
- Grey takes on the complementary tint of its neighbour: grey next to red looks greenish (para 64). In a colourful image, a "neutral" grey won't stay neutral, so use a warm or cool tinted neutral on purpose.
- Complementary pairs: red/green, orange/blue, yellow/violet (para 6).

## Print-made palettes (riso, screenprint, lithograph)
- **One ink per pass, mixed by overprint.** Three inks overprinted give a fourth colour. Inks are transparent, so layer order changes the result: 100% red over yellow is just red. (MICA riso file-prep guide)
- **Design for misregistration.** A layer that shifts must still work: use thick key lines and no multicolour small text. Take big solids down to about 85% to avoid smudging, and bring very light inks up to at least 25%. (MICA; Creative Bloq on three-colour riso) `ink.save(riso=True)` gives the look; `overprint=True` gives true ink mixing.
- **Screenprint:** overprint dark over light. Trap neighbouring colours by printing the lower one slightly larger. (Confirm trap widths with the printer.)
- **Vintage label method** (1930s–50s crate labels, 1921 seed packets):
  - 4–6 flats plus a black key line
  - the hero in 2–3 values of its own hue, plus white highlight shapes
  - the ground in the complementary colour
- **Name the colours** after real things, as Werner's *Nomenclature of Colours* (1821, PD) does: "asparagus green", "tomato red". Names keep a series talking about the same colour.

## Eleven measured palettes (median-cut cluster means; a starting point, not a copy)
| Source | Hex |
|---|---|
| Asparagus crate label, 1930s–50s | #C00101 #609A38 #456028 #A2C378 #FEFDF8 |
| Pears crate label | #E0C439 #BA1808 #AB984E #445048 #6B2118 |
| Celery crate label | #D12004 #FFFFFF #AFB849 #8B7730 #F5E592 |
| Pears label, blue circle | #6F4543 #4D5D78 #D0DBCC #A86F4A #B0B186 |
| Florida citrus label | #071151 #FFFFFF #815521 #A5874A #2F2048 |
| Bar poster set (7 locked colours) | #E2563F #66885D #F8E7AD #724941 #254AB0 #6BAA9A |
| Coffee cup grid, flat | #F0EADE #1B1B1B #DCDCD9 #B0A28A #35322F |
| Pattern vase on green | #10452C #A1A1C5 #9F6A9A #DDDEEB |
| Mid-century concept painting | #FFF5DF #BB3229 #C86962 #76292A #E48379 |
| Coffee and smoke, editorial | #202124 #373535 #80331F #58875A #C5D7C1 |
| Pattern spray bottle | #541E06 #C27F88 #CBC0C7 |

These were measured from thumbnails, so thin line work blurs into in-between tones. Re-measure at full size with `nazar-study/engine/look.py` before locking any of them.

## Keep it consistent across a series
- **Lock the palette in hex early and name every colour.** Lock the line colour to one hex. Check every new piece against the swatches. Check contrast and colour-blind legibility, and never let colour alone carry meaning. (RMCAD; Speckyboy)
- **Rotate which colours each piece uses, and never add one.** Keep one reserved colour for a rare event. [IDEA]
- **Check three views:** screen, print proof and greyscale. Each one catches a different mistake. [IDEA]
