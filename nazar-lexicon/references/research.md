# Researching the vocabulary of any project

The goal is not a glossary. It is the set of named looks, techniques and concepts that make THIS project better than its maker knew to ask for, down to the ones only specialists know.

For a field you may know nothing about. No field is named here on purpose: the steps are the same for ink drawing, watch straps, title design or bread. General research method (source checks, snowballing, saturation): `../../nazar-research/references/method.md`.

## 1. Which fields?
Read the brief for four things: what is **made**, what it is made **with**, who it is **for**, where it **ends up**. Each can bring a field. A short film about shoes for a phone screen brings film, shoemaking and vertical video. Two to four fields are normal. A field that would change no decision is left out.

## 2. Split a field into branches
Ask these seven questions of the field. Every answer with its own words becomes a branch in `map.md`.

| Question | Where the branch names come from |
|---|---|
| How is it made, step by step? | the contents page of a working handbook, a course syllabus, a production schedule |
| Who does each step? | credits, job titles, guild and union pages |
| What can one see, hear or feel in the result? | reviews by practitioners, teachers' marking schemes, critique guides |
| Which kinds, periods and schools are there? | museum and library subject headings, histories |
| With what tools and materials? | makers' manuals, material standards |
| What goes wrong, and what do they call it? | repair guides, quality standards, retake notes |
| How is it delivered and measured? | specifications, platform and printer sheets |

Put the branches the brief leans on first. Mark the ones it barely touches `(side)`: they get one round.
Line format: `- field > branch: what this project needs from it`.

Above the branches stands one line `Things: …`, 10 to 30 concrete nouns of the project: its objects, people, places, surfaces, screens, formats. Every term must say what it does to one of them. That keeps the list about this project.

## 3. Where to look, best first
1. **The makers' own papers:** manuals, production notes, textbooks, technical sheets, making-of books, patents.
2. **Standards and controlled word lists:** ISO, trade bodies, museum thesauri, library subject headings.
3. **Schools:** course notes, glossaries by a named teacher.
4. **Practitioners showing their work:** talks, interviews, breakdowns.
5. **Encyclopaedias:** for the way to the sources above, not as the only proof.
6. **Forums and fan wikis:** a hint for what people *say*; never proof of what a term *means*. Good for the `say` phrases.

Search patterns, with X = field or branch: `X glossary pdf` · `X handbook contents` · `X syllabus` · `"known as" X fault` · `X terminology standard` · `how to brief a X` · the same in the language where the craft is at home. Then follow every keeper to the terms it leans on, up to three levels.

**Dig in five layers per branch.** Most lists stop at the second. The value is in three to five.

| Layer | What it is | Where |
|---|---|---|
| 1 | what any client says | skip, or one line as `known` |
| 2 | what every professional says | handbooks, courses: `pro` |
| 3 | what only specialists say: exact variants, older names, regional schools, named effects | theses, trade journals, restorers, archives, conference talks: `rare` |
| 4 | named looks and movements around it: who started them, their visual marks, what they reject | histories, museum essays, manifestos, critics |
| 5 | concepts from neighbouring fields that would fit this project and are not used there yet | follow the project's things and effects into craft, architecture, cinema, music, nature |

For every keeper ask: what is its opposite, its extreme form, its older name, its best partner, its cheap imitation? Each answer is a new search.

## 4. When does a term stay?
All four, or it goes:
1. **It changes the work.** With the word, a maker would set, draw, cut or ask for something else than without it. If `changes` can't be written, it is trivia.
2. **It is exact.** It narrows what is meant. Praise words (cinematic, premium, stunning) fail.
3. **Practitioners use it.** Two independent sources for the terms the project leans on, one good source for the rest. A link goes in only if the page or its search result was seen to use the term; never a link from memory.
4. **Nobody else in the list says it already.** Synonyms become `say` phrases of the one term.
5. **It is about this project.** `here` names one of the project's things and says what would be seen or built. If the sentence fits any project, it is refused.

Fill every branch the project stands on with **looks** (named styles and movements), **concepts** (ideas and principles), **techniques** (how it is done) and **faults** (what it is called when it goes wrong). `gives` holds the effects people wish for in their words; it is what `propose` searches.

Never: living artists or studios as a style name (describe the qualities: line weight, palette, timing), slurs, client names.
If sources disagree on a meaning, write both and say who uses which. If a term is shared by two fields with two meanings, enter it twice, once per field.

## 5. How deep?
| The branch is | Do |
|---|---|
| what the project stands on | all terms that pass the bar, and a card for the ones that decide the look or the build |
| needed, but not the point | the terms that pass the bar, no cards |
| `(side)` | the few words without which one would be misunderstood |

A card (`cards/<term>.md`) holds what a line cannot: how it is made step by step, how to recognise it, typical faults, two real examples with links, one sentence that asks an image, video or 3D tool for it, when not to use it, sources. Write it in your own words. One screen, not an essay.

## 6. When to stop
Plan the budget first: a branch needs three rounds, so take fewer branches rather than shallow ones. A list for any project (no `here`) is added with `lexicon.py add <dir> <round> --general`.
Depth first: under a fifth `rare` terms means the wrong shelf, not a full branch. `next` says so.
`lexicon.py add` counts, per branch and round, how many of the good terms you met were new. `lexicon.py next` answers:
- **go on** while rounds still bring something;
- **stop** when two rounds in a row each add under 5 % new terms (the saturation rule of `method.md`, section 3), and not before the third round;
- **stop and split** after eight rounds: the branch was too wide.

The count is only honest if you also hand in good terms the list already has, and if each round uses other sources than the last. A stop with weak sources is a gap: write it into `gaps.md`.

## 7. Directions: better ideas, not only better words
Write `directions.md`: five to eight named directions for this project.
- Each joins **three to five terms** from different branches that strengthen each other: a look, a technique that carries it, a concept that gives it a reason.
- At least two use a layer 5 idea. At least one is quiet and cheap to make. None is the look everybody in the category already has: name that look first, then avoid it.
- First line: the idea in one plain sentence the person can picture. Then why it fits the brief, the risk, how to test it small, two links to real examples.
- Say what a direction is *not*. "Not grey minimalism" is clearer than three adjectives.

## 8. Test it on people's language
Write twenty messages the way this client would type them: short, vague, with slips and mixed languages. Run each through `lexicon.py find`. Wrong hit: the phrase is too general, make it longer. No hit where one was needed: add the phrase they would use. Then ask of every hit: would the work now be different? If not, the term fails section 4.

Then five wishes without a craft word ("it feels flat", "more expensive, but quiet") through `lexicon.py propose`. The offers must differ from each other, and at least one should be a term this client has never heard.
