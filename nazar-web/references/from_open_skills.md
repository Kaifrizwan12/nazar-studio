# Web: craft from open skills and veterans
Read after the kit's own files; only what they do not already say. UI animation craft is in `../../nazar-motion/references/from_open_skills.md`.

## Sources and licences
| Source | Licence | Used |
|---|---|---|
| emilkowalski/skills, jakubkrehel/skills | MIT | ideas, rewritten |
| pbakaus/impeccable | Apache-2.0 | ideas, rewritten |
| vercel-labs/web-interface-guidelines | MIT | ideas, rewritten |
| vercel-labs/agent-skills, raunofreiberg/interfaces (no licence); Chenruishuo/posterly (AGPL) | none / AGPL | nothing taken |
| Articles, standards, help pages | rights reserved by authors | facts only, own words |

Marks: [backed] = two independent sources agree. The skill repos borrow from each other, so treat a repo-only pair with care. Numbers are the authors' claims; we have not tested them.

## Hero and performance (before designing the signature moment)
- Never lazy-load the largest above-the-fold image; give it `fetchpriority="high"` (one or two images only). [web.dev, Walton and Pollard](https://web.dev/articles/optimize-lcp), [Harry Roberts, consultant performance engineer](https://csswizardry.com/2022/03/optimising-largest-contentful-paint/) [backed]
- Do not fade the hero in: the paint is timed when the fade ends. A CSS background hero is found late; use an `<img>` (or a hidden one with the same src). A video hero needs a poster. [Harry Roberts, consultant performance engineer](https://csswizardry.com/2022/03/optimising-largest-contentful-paint/) [one source, not tested]
- Targets, at the 75th percentile of real visits, mobile and desktop apart: LCP 2.5 s, INP 200 ms, CLS 0.1. A lab run cannot measure INP. [web.dev vitals](https://web.dev/articles/vitals) [one source, not tested]
- Content is visible by default; if only an animation reveals it from opacity 0, a failed script leaves a blank page. [impeccable](https://github.com/pbakaus/impeccable/blob/98b3a9d307d5e2477bac5fba66b557c8728bf3ad/.agent/skills/impeccable/reference/animate.md), [Jakub](https://github.com/jakubkrehel/skills/blob/46f3c57bdbdf8667df2722cd2ae8a2ea6fde9df6/skills/better-motion/SKILL.md) [backed]

## Type
- A fluid size can block zoom. Use rem in the clamp; keep max at or under 2.5 times min ([Maxwell Barvian, Smashing](https://smashingmagazine.com/2023/11/addressing-accessibility-concerns-fluid-type), for breakpoints no more than 5 times apart). Check: zoom to 200% and 500%; text must grow and never shrink. [Adrian Roselli, accessibility writer](https://adrianroselli.com/2019/12/responsive-type-and-zoom.html), [Maxwell Barvian, Smashing](https://smashingmagazine.com/2023/11/addressing-accessibility-concerns-fluid-type) [backed]
- Add 5-12% letterspacing to all caps and small caps. [Practical Typography](https://practicaltypography.com/summary-of-key-rules.html) [one source, not tested]
- Figures that change or line up in columns use `font-variant-numeric: tabular-nums`. [Vercel](https://github.com/vercel-labs/web-interface-guidelines/blob/434b7f91364665f2f733b310ec54809bf8f37937/command.md), [impeccable](https://github.com/pbakaus/impeccable/blob/98b3a9d307d5e2477bac5fba66b557c8728bf3ad/.agent/skills/impeccable/reference/craft-floor.md) [backed]

## Focus, targets, keyboard
- Focus ring: an outline at least 2 px all round, offset from the control; on mixed backgrounds pair a dark and a light ring. Dashed rings need to be thicker. [Sara Soueidan, UI engineer and accessibility teacher](https://sarasoueidan.com/blog/focus-indicators/) [one source, not tested]
- Use outline (it survives forced-colors mode) and `:focus-visible`; do not remove it without a replacement. [Sara Soueidan, UI engineer and accessibility teacher](https://sarasoueidan.com/blog/focus-indicators/), [Jakub](https://github.com/jakubkrehel/skills/blob/46f3c57bdbdf8667df2722cd2ae8a2ea6fde9df6/skills/better-accessibility/focus-and-keyboard.md) [backed]
- Sticky header or footer must not hide the focused element or anchor: set `scroll-padding`. Check by tabbing the whole page. [Sara Soueidan, UI engineer and accessibility teacher](https://sarasoueidan.com/blog/focus-indicators/), [Vercel](https://github.com/vercel-labs/web-interface-guidelines/blob/434b7f91364665f2f733b310ec54809bf8f37937/command.md), [Jakub](https://github.com/jakubkrehel/skills/blob/46f3c57bdbdf8667df2722cd2ae8a2ea6fde9df6/skills/better-layout/spacing-and-adaptivity.md) [backed]
- The kit's 44 px is comfort; the AA floor is 24 x 24 CSS px (or enough spacing around it). [Jakub](https://github.com/jakubkrehel/skills/blob/46f3c57bdbdf8667df2722cd2ae8a2ea6fde9df6/skills/viewport-audit/checks.md), [W3C](https://w3.org/WAI/standards-guidelines/wcag/new-in-22/) [backed]
- Borderless icon or text buttons need about 24 px between visible glyphs; bordered ones about 12 px. [Jakub](https://github.com/jakubkrehel/skills/blob/46f3c57bdbdf8667df2722cd2ae8a2ea6fde9df6/skills/better-layout/spacing-and-adaptivity.md) [one source, not tested]

## Forms
- Keep submit enabled until the request starts; then explain what is missing on click. Disabled buttons give no reason. [Roselli](https://adrianroselli.com/2024/02/dont-disable-form-controls.html), [Vercel](https://github.com/vercel-labs/web-interface-guidelines/blob/434b7f91364665f2f733b310ec54809bf8f37937/command.md), [Jakub](https://github.com/jakubkrehel/skills/blob/46f3c57bdbdf8667df2722cd2ae8a2ea6fde9df6/skills/better-accessibility/forms.md) [backed]
- Validate when the user leaves a field, not on focus or each keystroke. Exception: passwords and usernames may check while typing, after a short delay. [Luke Wroblewski, wrote Web Form Design; 22-person test](https://alistapart.com/article/inline-validation-in-web-forms/), [Jakub](https://github.com/jakubkrehel/skills/blob/46f3c57bdbdf8667df2722cd2ae8a2ea6fde9df6/skills/better-accessibility/forms.md) [backed]
- On a failed submit, where focus goes is disputed: an error summary at the top with links and `Error:` in the title ([GOV.UK Design System](https://design-system.service.gov.uk/components/error-summary/)), or the first invalid field ([Vercel](https://github.com/vercel-labs/web-interface-guidelines/blob/434b7f91364665f2f733b310ec54809bf8f37937/command.md), [Jakub](https://github.com/jakubkrehel/skills/blob/46f3c57bdbdf8667df2722cd2ae8a2ea6fde9df6/skills/better-accessibility/forms.md)). Long form: summary. Short form: field. [one source, not tested] for each choice.
- Never block paste; set `autocomplete`, right `type` and `inputmode`. [Vercel](https://github.com/vercel-labs/web-interface-guidelines/blob/434b7f91364665f2f733b310ec54809bf8f37937/command.md), [Jakub](https://github.com/jakubkrehel/skills/blob/46f3c57bdbdf8667df2722cd2ae8a2ea6fde9df6/skills/better-accessibility/forms.md) [backed]
- Inputs under 16 px make iOS Safari zoom on focus. [impeccable](https://github.com/pbakaus/impeccable/blob/98b3a9d307d5e2477bac5fba66b557c8728bf3ad/.agent/skills/impeccable/reference/harden.md) [one source, not tested]

## Layout that survives real content
- Fill every variable field with the worst case at once: very long, one letter, empty, huge number, accents, emoji, right-to-left, German about 30% longer. [impeccable](https://github.com/pbakaus/impeccable/blob/98b3a9d307d5e2477bac5fba66b557c8728bf3ad/.agent/skills/impeccable/reference/harden.md), [Vercel](https://github.com/vercel-labs/web-interface-guidelines/blob/434b7f91364665f2f733b310ec54809bf8f37937/command.md) [backed]
- A flex child that truncates needs `min-width: 0`; a grid track that must shrink needs `minmax(0, 1fr)`. [Jakub](https://github.com/jakubkrehel/skills/blob/46f3c57bdbdf8667df2722cd2ae8a2ea6fde9df6/skills/better-layout/spacing-and-adaptivity.md), [impeccable](https://github.com/pbakaus/impeccable/blob/98b3a9d307d5e2477bac5fba66b557c8728bf3ad/.agent/skills/impeccable/reference/harden.md) [backed]
- Full-height panes use `100dvh`, not `100vh`; full-bleed and fixed bars add safe-area insets. [Jakub](https://github.com/jakubkrehel/skills/blob/46f3c57bdbdf8667df2722cd2ae8a2ea6fde9df6/skills/better-layout/spacing-and-adaptivity.md), [Vercel](https://github.com/vercel-labs/web-interface-guidelines/blob/434b7f91364665f2f733b310ec54809bf8f37937/command.md) [backed]
- Let a cut-off card peek at the edge of a sideways row, or nobody scrolls it. [Jakub](https://github.com/jakubkrehel/skills/blob/46f3c57bdbdf8667df2722cd2ae8a2ea6fde9df6/skills/better-layout/spacing-and-adaptivity.md) [one source, not tested]
- Sweep many widths, not three. Compare 1 px either side of each breakpoint. `overflow-x: hidden` hides breakage: compare `scrollWidth` with `clientWidth`. [Jakub](https://github.com/jakubkrehel/skills/blob/46f3c57bdbdf8667df2722cd2ae8a2ea6fde9df6/skills/viewport-audit/checks.md) [one source, not tested]

## State and behaviour
- Filters, tabs and pages live in the URL; destructive actions get a confirm or an undo. [Vercel](https://github.com/vercel-labs/web-interface-guidelines/blob/434b7f91364665f2f733b310ec54809bf8f37937/command.md) [one source, not tested]
- Dark theme: set `color-scheme: dark` and matching `theme-color`, or scrollbars and native selects stay light. [Vercel](https://github.com/vercel-labs/web-interface-guidelines/blob/434b7f91364665f2f733b310ec54809bf8f37937/command.md) [one source, not tested]

## Refuse unless the brand earns it
- Small label above every heading, big-number hero block, cards nested in cards, a coloured stripe down one side of a box, section numbers with no sequence. Taste, not measurement. [impeccable](https://github.com/pbakaus/impeccable/blob/98b3a9d307d5e2477bac5fba66b557c8728bf3ad/.agent/skills/impeccable/reference/craft-floor.md) [one source, not tested]

## How to check
- Screenshot with real content at rest, then hover, focus, error, empty and loading states; read each shot for lost content first, awkwardness second. [Jakub](https://github.com/jakubkrehel/skills/blob/46f3c57bdbdf8667df2722cd2ae8a2ea6fde9df6/skills/viewport-audit/checks.md), [impeccable](https://github.com/pbakaus/impeccable/blob/98b3a9d307d5e2477bac5fba66b557c8728bf3ad/.agent/skills/impeccable/reference/craft-floor.md) [backed]
