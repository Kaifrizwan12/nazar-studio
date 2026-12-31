# Type: craft from open skills and veterans

Craft taken from open skills and veterans' own pages, in our words; only what this kit did not already say. "[backed]" = two independent sources agree. Read in December 2026; none of it tested on our work.

| Source | Licence |
|---|---|
| pbakaus/impeccable | Apache-2.0 |
| mblode/agent-skills | MIT |
| anthropics/skills, frontend-design | Apache-2.0 |
| Butterick, Just Another Foundry, W3C, Wiley | Web page, rights with its author: facts only, our wording |

## Choosing and pairing
- Small sizes want wider letters, a taller x-height, less stroke contrast and looser spacing. Use the text or caption cut there, never a display cut; a text cut blown up looks loose. [Ahrens and Mugikura, type designers, Just Another Foundry](https://justanotherfoundry.com/size-specific-adjustments-to-type-designs), [mblode](https://github.com/mblode/agent-skills/blob/a9b041ecba47e8ee8aef5e65697a38f999d80b85/skills/typography-audit/rules/font-optical-sizes.md) [backed]
- Before pairing, compare stress and skeleton: old-style serif with humanist sans, Didone with geometric, transitional or slab with grotesque. A superfamily is the safe shortcut. A guide, not law. [mblode](https://github.com/mblode/agent-skills/blob/a9b041ecba47e8ee8aef5e65697a38f999d80b85/skills/typography-audit/rules/pairing-stress-skeleton.md), [superfamilies](https://github.com/mblode/agent-skills/blob/a9b041ecba47e8ee8aef5e65697a38f999d80b85/skills/typography-audit/rules/pairing-superfamilies.md) [one source, not tested]
- Check real italic and bold files exist; software fakes them by slanting or smearing. Look at a, e, f, g: a true italic changes shape. [mblode](https://github.com/mblode/agent-skills/blob/a9b041ecba47e8ee8aef5e65697a38f999d80b85/skills/typography-audit/rules/font-true-styles.md) [one source, not tested]

## Setting the system
- Make the main heading and body differ by at least 1.25 times at one step or more. [impeccable rule list](https://github.com/pbakaus/impeccable/blob/98b3a9d307d5e2477bac5fba66b557c8728bf3ad/crates/live/assets/antipatterns.json) [one source, not tested]
- Give a heading more space above than below. Measure both on the render. [mblode](https://github.com/mblode/agent-skills/blob/a9b041ecba47e8ee8aef5e65697a38f999d80b85/skills/typography-audit/rules/spacing-subhead-proximity.md), [impeccable](https://github.com/pbakaus/impeccable/blob/98b3a9d307d5e2477bac5fba66b557c8728bf3ad/crates/live/assets/antipatterns.json) [backed]
- Mark paragraphs with an indent (1 to 4 times the point size) or a space (4 to 10 pt), never both. [Butterick, author of Practical Typography](https://practicaltypography.com/summary-of-key-rules.html), [impeccable](https://github.com/pbakaus/impeccable/blob/98b3a9d307d5e2477bac5fba66b557c8728bf3ad/skill/reference/typeset.md) [backed]
- Line length: the kit's 45 to 75 is held by [mblode](https://github.com/mblode/agent-skills/blob/a9b041ecba47e8ee8aef5e65697a38f999d80b85/skills/typography-audit/rules/size-line-length.md) and [impeccable](https://github.com/pbakaus/impeccable/blob/98b3a9d307d5e2477bac5fba66b557c8728bf3ad/skill/reference/typeset.md); [Butterick, author of Practical Typography](https://practicaltypography.com/summary-of-key-rules.html) allows 45 to 90. Sources disagree above 75.
- Light text on dark: add some leading and a weight step if the face thins out; impeccable also adds a little tracking. [impeccable](https://github.com/pbakaus/impeccable/blob/98b3a9d307d5e2477bac5fba66b557c8728bf3ad/skill/reference/typeset.md), [mblode](https://github.com/mblode/agent-skills/blob/a9b041ecba47e8ee8aef5e65697a38f999d80b85/skills/typography-audit/rules/brand-dark-backgrounds.md) [backed]
- In CMYK, do not build type of 8 pt or less from several inks; keep small reversed type out of builds of more than 2 inks. [Wiley print-file specification](https://authors.wiley.com/asset/book-author-documents.html/Printer%20Specification%20Guidelines.pdf) [one source, not tested]

## Setting the text (check the set words, not the font file)
- Caps and small caps need extra tracking: 5 to 12% ([Butterick](https://practicaltypography.com/letterspacing.html)) or 5 to 20%, more when smaller ([mblode](https://github.com/mblode/agent-skills/blob/a9b041ecba47e8ee8aef5e65697a38f999d80b85/skills/typography-audit/rules/spacing-letterspacing-uppercase.md)). Both agree it is needed; the upper limit differs. [backed]
- When you track caps widely, widen word spaces too, or the words run together. [mblode](https://github.com/mblode/agent-skills/blob/a9b041ecba47e8ee8aef5e65697a38f999d80b85/skills/typography-audit/rules/spacing-letterspacing-uppercase.md) [one source, not tested]
- All caps only for runs shorter than a line. [Butterick, author of Practical Typography](https://practicaltypography.com/summary-of-key-rules.html), [impeccable (80 characters)](https://github.com/pbakaus/impeccable/blob/98b3a9d307d5e2477bac5fba66b557c8728bf3ad/crates/live/assets/antipatterns.json) [backed] One source says no caps labels at all, as a generated-look habit: [Anthropic](https://github.com/anthropics/skills/blob/719bc4d770751e89b8937629f83a2f87bcdef070/skills/frontend-design/SKILL.md).
- Feet and inches: sources disagree. [Butterick, author of Practical Typography](https://practicaltypography.com/summary-of-key-rules.html) keeps straight marks; [mblode](https://github.com/mblode/agent-skills/blob/a9b041ecba47e8ee8aef5e65697a38f999d80b85/skills/typography-audit/rules/punct-primes.md) wants true primes. Pick one for the job; never curly quotes.
- Justified text must be hyphenated, on a wide enough measure; never letterspace a line to fill it. [Butterick, author of Practical Typography](https://practicaltypography.com/summary-of-key-rules.html), [mblode](https://github.com/mblode/agent-skills/blob/a9b041ecba47e8ee8aef5e65697a38f999d80b85/skills/typography-audit/rules/layout-justified-text.md) [backed]

## Urdu and Arabic script
- Never track joined script, in any tool: joins break or distort. Stretch for emphasis or justification along the joining stroke (kashida), sparingly; long or repeated stretches blotch the colour. [W3C Arabic layout requirements](https://www.w3.org/TR/alreq/) [one source, not tested]
- An outline, shadow or transparency goes on the merged word shape, not letter by letter; colouring one letter must not break its joins. [W3C Arabic layout requirements](https://www.w3.org/TR/alreq/) [one source, not tested]
- Proof mixed lines: digits still read left to right, and signs, currency and percent can jump sides. Check each on the render against the client's copy. [W3C Arabic layout requirements](https://www.w3.org/TR/alreq/) [one source, not tested]
