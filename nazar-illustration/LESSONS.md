# Lessons: nazar-illustration

`date · what happened · evidence · change`

- 2026-12-20 · Fill and outline were jittered separately, so colour spilled past the line in a clean-line look · side-by-side renders · `ink.Sheet.filled()`: one set of points for both, covered in `ink.py --selftest`.
- 2026-12-22 · Hand-coding each object does not scale to a long series · owner asked for a rule engine · `objects.py` (families with a size), `shelf.py` (measures and seats any family in any cell), both with selftests in CI.
- 2026-12-22 · Hands made of separately outlined fingers read as a rubber glove · owner correction · `pop.mitt`: one silhouette with short split lines; `clutter_composition.md` section 7.
- 2026-12-22 · Dust and scratches scattered over a drawing read as dirt, above all on faces and empty boxes · owner correction · `pop.texture` now has them off by default.
- 2026-12-22 · Removing all texture then made the drawing look machine-made · owner correction · the handmade feel lives in the line and the ink (wobble, colour slightly off the line, dry fill, a broken line), not in specks on top. Never remove a texture without replacing what it did.
- 2026-12-22 · Objects fitted by an estimated footprint looked small and off-centre · owner correction · measure the rendered object, then size it and centre it by its box and visual weight.
- 2026-12-22 · A first portrait was rejected as ugly: heavy features, staring eyes, drawn teeth, hard jaw · owner correction · for a likeness keep 3 or 4 features people recognise and soften the rest. Show the face early and alone.
- 2026-12-22 · An arm drawn as an even pipe around a frame looked wrong · owner correction · slope the shoulder, taper the sleeve, tuck it behind the object, give the hands a job.
- 2026-12-23 · Four versions of a personal letter failed with drawn or typeset letters; the owner's own handwriting worked in the first round · `references/handwriting.md`.
- 2026-12-25 · Joined words copied straight from a note could not be read at page size · owner: "some words not readable" · `handwriting.md` section 4: spell tight small words letter by letter, test at 400 px.
- 2026-12-25 · Making the pen heavier left bright specks around strokes that should have had no ink: the ink map was cut to the old stroke width. Found only at 100 % · `handwriting.md` section 4: margin wider than the added width, look at 100 % after every change of pen.
- 2026-12-26 · Techniques proven on a daily-series job were left inside one project · the owner asked for them in the kit · `print_wear.py`, `seat.py`, `grow.py`, `lift_ink.py` with selftests; `references/growing_series.md`; `series` task in the scaffold.
