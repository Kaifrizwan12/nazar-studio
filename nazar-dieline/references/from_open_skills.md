# Dieline: craft from outside the kit
Read 31 Dec 2026. Only what engineering.md, layers.md and qa.md do not say. The converter's figures still win. Own words.

| Source | Who, and why they know | Licence: what was taken |
|---|---|---|
| [CITO creasing calculator](https://cito.de/en/MG/boxline/rillzurichtungen/cito-abakus_online/karton) | CITO, maker of creasing matrix | Web page, no open licence: formulas only |
| [C&T Matrix, specialist creasing sheet](https://static1.squarespace.com/static/5cd577a4d86cc94d79f09863/t/5ed55f11aec4287e58e4a571/1591041811736/Specialist+Matrix+v3.pdf) | UK creasing matrix maker | Maker's leaflet: formulas and uses only |
| [dieline skill](https://github.com/cigdem-gokdas/dieline/blob/928f57ec6a1a/SKILL.md) | Open tool for putting new art on existing dies | Apache-2.0 |

## When a die-maker's crease setting needs checking
- [ ] Solid board: matrix channel width is about 1.5 x board thickness + the creasing rule width. [CITO](https://cito.de/en/MG/boxline/rillzurichtungen/cito-abakus_online/karton), [C&T](https://static1.squarespace.com/static/5cd577a4d86cc94d79f09863/t/5ed55f11aec4287e58e4a571/1591041811736/Specialist+Matrix+v3.pdf) [backed]
- [ ] Corrugated: use 2 x the crushed thickness + the rule width. [C&T](https://static1.squarespace.com/static/5cd577a4d86cc94d79f09863/t/5ed55f11aec4287e58e4a571/1591041811736/Specialist+Matrix+v3.pdf) [one source, not tested]
- [ ] Channel depth is about the board thickness. [CITO](https://cito.de/en/MG/boxline/rillzurichtungen/cito-abakus_online/karton) [one source, not tested]

## When drawing folds
- [ ] A crease that must fold both ways, or a crash-lock base that needs strength, has special matrix (reverse or anvil crease). Mark it on the drawing and ask the die-maker for it; a cut-crease or perforation is the weaker substitute. [C&T](https://static1.squarespace.com/static/5cd577a4d86cc94d79f09863/t/5ed55f11aec4287e58e4a571/1591041811736/Specialist+Matrix+v3.pdf) [one source, not tested]

## When the client already has a die (new art on an old job)
From an open tool for existing dies:
- [ ] Find the die by measuring its lines, not by the file name. Line-to-line size differs from the inside size by about a board thickness, so show the near matches with the differences. [dieline skill](https://github.com/cigdem-gokdas/dieline/blob/928f57ec6a1a/SKILL.md) [one source, not tested]
- [ ] If the file does not name its line types, get the owner of the die to confirm which lines cut and which crease before placing art. [dieline skill](https://github.com/cigdem-gokdas/dieline/blob/928f57ec6a1a/SKILL.md) [one source, not tested]
- [ ] Art that does not fit is not stretched: report both sizes and stop. [dieline skill](https://github.com/cigdem-gokdas/dieline/blob/928f57ec6a1a/SKILL.md) [one source, not tested]
- [ ] A die flattened into the old artwork picture has no usable lines. Ask for the original. [dieline skill](https://github.com/cigdem-gokdas/dieline/blob/928f57ec6a1a/SKILL.md) [one source, not tested]
- [ ] Carry nothing of the old job (names, art) into the new file. [dieline skill](https://github.com/cigdem-gokdas/dieline/blob/928f57ec6a1a/SKILL.md) [one source, not tested]
