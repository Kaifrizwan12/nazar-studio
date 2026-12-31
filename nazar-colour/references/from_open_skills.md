# Colour: craft from open skills and veterans

Craft taken from open skills and veterans' own pages, in our words; only what this kit did not already say. "[backed]" = two independent sources agree. Read in December 2026; none of it tested on our work.

| Source | Licence |
|---|---|
| pbakaus/impeccable | Apache-2.0 |
| google-labs-code/design.md | Apache-2.0 |
| Kennedy, MacEvoy, Okabe and Ito, Pritchard, Wiley | Web page, rights with its author: facts only, our wording |

## Building the palette
- Judge lightness by number (OKLCH L) or a greyscale view, not by eye: hue and saturation fool it. [MacEvoy, author of the handprint.com colour pages](https://www.handprint.com/HP/WCL/color11.html), [Erik Kennedy, designer, Learn UI Design](https://learnui.design/blog/color-in-ui-design-a-practical-framework.html) [backed]
- A shade is not the colour plus black. Lower brightness and raise HSB saturation; for a tint, do the reverse. Optional hue nudge: darker toward red, green or blue, lighter toward yellow, cyan or magenta. [Erik Kennedy, designer, Learn UI Design](https://learnui.design/blog/color-in-ui-design-a-practical-framework.html) [one source, not tested]
- That is HSB. In OKLCH, reduce chroma near white and black ([impeccable](https://github.com/pbakaus/impeccable/blob/98b3a9d307d5e2477bac5fba66b557c8728bf3ad/skill/reference/colorize.md)). The two scales differ; do not move one rule to the other.
- Secondary text on a coloured ground: take it from the ground's hue or the text colour, not a neutral grey. [impeccable](https://github.com/pbakaus/impeccable/blob/98b3a9d307d5e2477bac5fba66b557c8728bf3ad/skill/reference/colorize.md) [one source, not tested]
- List where each token is used (text, ground, rule, state). A colour with no job comes out of the palette. [design.md orphaned-tokens check](https://github.com/google-labs-code/design.md/blob/326ec860e51fce0241ce4d750df0fe880a374759/packages/cli/src/linter/linter/rules/orphaned-tokens.ts) [one source, not tested]

## Colour-blind safety (beyond running a simulation)
- When colours carry meaning: use vermilion rather than pure red, bluish green rather than green, reddish purple rather than violet; alternate warm and cool; two warms or two cools need a clear lightness gap. [Okabe and Ito, colour-universal-design authors, both protanopes](https://jfly.uni-koeln.de/color/) [one source, not tested]
- Avoid meaning carried by hues between yellow and green. Thin lines and small text: dark blue and orange, not sky blue and yellow. [Okabe and Ito, colour-universal-design authors, both protanopes](https://jfly.uni-koeln.de/color/) [one source, not tested]
- A simulator shows the strongest cases only and can miss problems with vivid colours. For wayfinding or safety use, test with a colour-blind person. [Okabe and Ito, colour-universal-design authors, both protanopes](https://jfly.uni-koeln.de/color/) [one source, not tested]

## Before specifying a brand spot colour
- If it must also print in CMYK, pick it inside the CMYK gamut: only about a third of the Pantone library fits. [Pritchard, The Print Guide](http://the-print-guide.blogspot.com/2009/08/custom-spot-brand-and-pantone-colors.html) [one source, not tested]
- Write the target as CIE L*a*b* plus a Delta E tolerance you set (the swatch maker gives none); name the ink vendor and the RGB source space. [Pritchard, The Print Guide](http://the-print-guide.blogspot.com/2009/08/custom-spot-brand-and-pantone-colors.html) [one source, not tested]
- Use the same base inks at every printer; match the proof paper's optical brighteners to the stock; test heat and lamination on the real ink. Keep swatch books out of light. [Pritchard, The Print Guide](http://the-print-guide.blogspot.com/2009/08/custom-spot-brand-and-pantone-colors.html) [one source, not tested]
- A spot-ink tint has no standard gain target and the ink may not be ground for screening. Proof the tint before approving it. [Pritchard, The Print Guide](http://the-print-guide.blogspot.com/2009/08/custom-spot-brand-and-pantone-colors.html) [one source, not tested]

## Preparing artwork for press
- Tints print darker than the file. Coated sheetfed: a 50% tint gains about 18 to 24 points; newsprint 28 to 35 (Pritchard's figures). Screens of black at 80% and above read almost solid. [Pritchard on dot gain](http://the-print-guide.blogspot.com/2009/06/all-about-dot-gaintvi-tone-value.html), [Wiley print-file specification](https://authors.wiley.com/asset/book-author-documents.html/Printer%20Specification%20Guidelines.pdf) [backed]
- Build a colour from as few inks as will do it. Several inks of similar value drift in hue when any one gains or drops. [Wiley print-file specification](https://authors.wiley.com/asset/book-author-documents.html/Printer%20Specification%20Guidelines.pdf) [one source, not tested]
- Larger coloured type: build from 2 inks, 3 at most; none for 8 pt and under. [Wiley print-file specification](https://authors.wiley.com/asset/book-author-documents.html/Printer%20Specification%20Guidelines.pdf) [one source, not tested]
- Large blacks: the kit uses rich black there. [Wiley print-file specification](https://authors.wiley.com/asset/book-author-documents.html/Printer%20Specification%20Guidelines.pdf) says avoid it on web offset, where density is hard to hold. Ask the printer which press and which build.
