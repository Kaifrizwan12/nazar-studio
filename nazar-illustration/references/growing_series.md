# A series that grows: one page, one new entry a day

For a 365-day journal, a weekly drawing, a countdown, a collection wall: any piece people come back to.

## Lock before entry 1
- **The idea of the container** (a shelf someone holds, a garden, a wall, a train). It must have a reason to get bigger, and the growth is part of the joke.
- **Scale.** Entries never shrink and the page never zooms; the container grows downward or sideways. A finished entry never moves.
- **Style sheet:** line, palette, shading rule, print finish (`style_lock.py`).
- **What changes each day and what never does.** Only the growing part is remade and re-uploaded.

## Build order
1. One finished entry at full quality. Show it. Then the container. Then a **dry run of a full month** with invented entries.
2. Draw objects from families with a size (`objects.py`), one twist each, plus an after-state (used, spilled, charging). No two neighbours alike.
3. Seat each object by what is drawn (`seat.py`): measure, size, stand it on the floor, centre by visual weight.
4. Finish with `print_wear.py` if the look should feel printed by hand. Its marks are fixed to the page, so old entries stay identical. For separate panels pass each one's `--y0`.
5. `sheet_qa.py` on every render, then eyes: whole page, squint, phone width, today at 100 %.
6. Publish with `grow.py`: it versions each day, never overwrites, and names the only panel to re-upload.

## The daily loop
Owner gives the day in one line (or a sketch) -> draw -> QA -> show -> publish only after a yes. Write down the one command in the project so any agent can run it.

## Posting a living project (for example Behance)
- Zero space between images; 2800 px wide, under 10 MB and 32 MP each.
- Publish when the first entry is in, not empty: later edits don't reach followers as new.
- Check the joins on a phone. Panels that share a finish must be rendered so no seam shows.
- A title panel that hooks, a short note in the owner's own words and hand, and a cover made for thumbnail size.

## Traps seen on real work
- A plain grid or frame reads as a template: keep the illustrated world, fix only the named fault.
- Many identical copies of one character look pasted: one character, repeated only with a reason.
- Removing texture to fix "dirt" makes it look machine-made: move the roughness into line and ink.
- A portrait is judged harshest: show it early and alone.
