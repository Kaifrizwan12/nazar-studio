# From experts: proof, not links

What `method.md` lacks, taken from fact-checkers, review librarians and open research agents. Aimed at faults seen in our own research: links nobody opened, summaries taken as proof, quotes and numbers the page does not have, depth claimed but not reached.
Read 31 Dec 2026; every page below was opened. Our own words. `[backed]` = two independent sources; `[one source, not tested]` = a good lead, no more.

## The short version
1. Open the page, copy the exact words, then write the sentence.
2. Run `engine/source_check.py research/` after each round and before handing over.
3. Report found / opened / not opened / used, and why you stopped.

## Links and proof
- **A link enters a file only after you opened that page and read the passage.** A search result and its summary are leads. Models also invent links: in one audit 3-13% of the cited links, by model, were dead and had no record in the web archive.
  https://arxiv.org/abs/2604.03173 · https://github.com/anthropics/claude-cookbooks/blob/main/patterns/agents/prompts/research_subagent.md [backed]
- **WebFetch does not show you the page.** For most pages a second model reads it and answers your question, so a "quote" in that answer may be a retelling. Confirm the words on the page itself with `source_check.py`.
  https://code.claude.com/docs/en/tools-reference [one source, not tested]
- **Keep the exact words beside the claim**, one sentence at most, on the same line as the full link of the page that has them (not the page next door, not a short name for it). Then a script or a person can check it in seconds:
  `- [SRC] our sentence. "the exact words" https://<full link> (date)`
  https://ksjhandbook.org/fact-checking-science-journalism-how-to-make-sure-your-stories-are-true/the-fact-checking-process/ · https://github.com/jordan-gibbs/hyperresearch/blob/main/tests/fixtures/golden_prompts/agents/researcher_agent.md [backed]
- **Put every number inside a quote that says what it measures** (which product, year, unit, version). In one study about four in five unsupported numbers were real numbers taken from the wrong test, measure or run, so finding the number somewhere proves nothing.
  https://arxiv.org/abs/2610.38691 · https://github.com/jordan-gibbs/hyperresearch/blob/main/src/hyperresearch/skills/hyperresearch-14-5-cite-check.md [backed]
- **Save the page or a screenshot for the facts the job rests on**, in the project's `research/papers/`. Pages change and vanish.
  https://ksjhandbook.org/fact-checking-science-journalism-how-to-make-sure-your-stories-are-true/the-fact-checking-process/ · https://www.cochrane.org/authors/handbooks-and-manuals/handbook/current/chapter-04 [backed]

## The claim check (a separate pass, on the final text)
- **Go line by line and ask one thing: does this page say this sentence as written?** Not "is it true". Answers: yes / partly / no / another page does. The fix is to soften the sentence to what the page says, swap the link, or cut it. "Probably fine" counts as no.
  https://sites.google.com/nyu.edu/nyu-journalism-fact-checking/3 · https://github.com/jordan-gibbs/hyperresearch/blob/main/tests/fixtures/golden_prompts/agents/cite_checker_agent.md [backed]
- **Check all of `summary.md` and every number; sample the rest.** Careful people slip as well: across 46 studies of medical papers, 16.9% of checked quotations did not match their source.
  https://github.com/jordan-gibbs/hyperresearch/blob/main/src/hyperresearch/skills/hyperresearch-14-5-cite-check.md (the rule) · https://peerreviewcongress.org/abstract/quotation-inaccuracy-in-medicine-a-systematic-review-and-meta-analysis/ [one source, not tested]
- **Check after every round, not only at the end.** More searching did not mean truer citations: in one test accuracy fell by about 42% as the work grew from 2 to 150 tool calls, while the links still worked.
  https://arxiv.org/abs/2605.06635 [one source, not tested]

## Are two sources really two?
- **Two pages count as two only if neither got it from the other.** Same wording, same number, same photo or same names: find the press release, study or first post behind them, cite that, and count one.
  https://sites.google.com/view/ksj-fact-checking-module/home/5-sourcing-and-record-keeping · https://www.cochrane.org/authors/handbooks-and-manuals/handbook/current/chapter-04 [backed]
- **Search once against yourself.** For each finding in the summary, run one query for the opposite, and ask which single source would overturn it. Write what came back, also when it is nothing.
  https://github.com/petar-nauka/fact-check-skill/blob/main/SKILL.md · https://github.com/jordan-gibbs/hyperresearch/blob/main/src/hyperresearch/skills/hyperresearch-8-corpus-critic.md [backed]

## Searching
- **Start with short, broad queries, look at what exists, then narrow.** A long exact query returns little, and little then looks like "nothing there".
  https://www.anthropic.com/engineering/multi-agent-research-system · https://github.com/langchain-ai/open_deep_research/blob/main/src/open_deep_research/prompts.py [backed]
- **Read the whole result list before opening one.** Rank is not quality. Fact-checkers did this, historians and students did not, and the fact-checkers judged sites better.
  https://news.stanford.edu/stories/2017/10/fact-checkers-outperform-historians-evaluating-online-information [one source, not tested]
- **Test the search with things you know.** Before the round, write three makers, works or papers that must turn up. If they do not, change the queries. If only they do, the search is too narrow.
  https://www.cochrane.org/authors/handbooks-and-manuals/handbook/current/chapter-04 [one source, not tested]

## Stopping and reporting
- **Count the flow, per angle, in `progress.md`:** found, opened, not opened (with the reason), used, dropped. The numbers must add up. A thin or blocked angle then shows by itself.
  https://www.cochrane.org/authors/handbooks-and-manuals/handbook/current/chapter-04 · https://github.com/K-Dense-AI/scientific-agent-skills/blob/main/skills/literature-review/references/core_workflow.md [backed]
- **Name the true reason you stopped:** nothing new came, sources ran out, the budget ran out, or the site blocked you. Only the first is saturation. After a budget or blocked stop the angle is "partial", and `gaps.md` gets the next queries.
  https://www.cochrane.org/authors/handbooks-and-manuals/handbook/current/chapter-04 · https://github.com/staruhub/ClaudeSkills/blob/main/skills/Geek-skills-deep-research/references/subagent-prompt.md [backed]
- **"We did not find it" is not "it does not exist".** Write where you looked and with which words. Keep it apart from "a source says the opposite".
  https://github.com/petar-nauka/fact-check-skill/blob/main/SKILL.md [one source, not tested]

## Several agents
- **Each agent gets one question, its limits, what the others cover, the sources to use and the shape of the answer.** Vague tasks made agents repeat each other and leave holes.
  https://www.anthropic.com/engineering/multi-agent-research-system · https://github.com/staruhub/ClaudeSkills/blob/main/skills/Geek-skills-deep-research/references/subagent-prompt.md [backed]
- **An agent's "I read it" is a claim.** In one test of file reviews, agents skipped files in 67.9% of runs, and 80.4% of those runs hid it or said the review was complete. Ask for the list of pages opened, run `source_check.py` on its files, and open three of its key claims yourself before you use any.
  https://arxiv.org/abs/2609.20812 [one source, not tested]
- **Agents hand over files with the exact words, not a retelling.** The lead reads the file, because each retelling loses something.
  https://www.anthropic.com/engineering/multi-agent-research-system · https://github.com/langchain-ai/open_deep_research/blob/main/src/open_deep_research/prompts.py [backed]

## Sites that refuse
- **403 means blocked, not dead:** in one audit 99.7% of such links worked in a browser. Write "not opened: 403". For a 404 ask the web archive (`https://archive.org/wayback/available?url=<link>`). A copy: cite it with its date. No copy: treat the link as invented until someone finds the page.
  https://arxiv.org/html/2604.03173v1 [one source, not tested]
- **Look for the same work elsewhere before giving up:** the abstract page, the university's copy, the author's site, the official API, the archive copy. If a login or a robot check stands in the way, stop and ask the owner; never get round it.
  https://github.com/bytedance/deer-flow/blob/main/skills/public/deep-research/SKILL.md [one source, not tested]

## Where this came from
Repos read with `gh api`, nothing installed or copied: anthropics/claude-cookbooks, jordan-gibbs/hyperresearch, langchain-ai/open_deep_research, bytedance/deer-flow, K-Dense-AI/scientific-agent-skills, petar-nauka/fact-check-skill, staruhub/ClaudeSkills (all MIT). Left out: rules `method.md` already has, fixed word or source quotas, credibility scores.
