# Backdrops: craft from open skills, standards and veterans

Craft taken from open skills and veterans' own pages, in our words; only what this kit did not already say. "[backed]" = two independent sources agree. Read in December 2026; none of it tested on our work.

| Source | Licence |
|---|---|
| emilkowalski/skills | MIT |
| EBU, Nielsen Norman Group, W3C, Billo | Web page, rights with its author: facts only, our wording |

## Setting safe zones
- 16:9 graphics: keep text and logos 5% in from every edge and important action 3.5% in (96 x 54 px for graphics at 1920 x 1080). A television standard; use it as the floor for video and thumbnail frames, on top of the app's own overlays. [EBU R 95, broadcaster standard](https://tech.ebu.ch/docs/r/r095.pdf) [one source, not tested]
- Reels and Stories: one vendor guide gives 14% top, 6% sides and up to 35% bottom for Reels, 14% top and bottom for Stories alone. The kit's own numbers differ (~250 px top and bottom; "roughly 35%" in playback). For a shared master take the deeper box and check in the app. [Billo blog, ad-tool vendor](https://billo.app/blog/meta-ads-safe-zones) [one source, not tested]

## Making the image window and photo slides
- Contrast over a photo is set by the worst photo, not the sample one. Test the lightest and busiest likely picture behind each text position. [Aurora Harley, Nielsen Norman Group](https://www.nngroup.com/articles/text-over-images/) [one source, not tested]
- Fixes, in the order to try: move text to a calm area; put it near the lower edge on a gradient or solid panel; darken the whole frame; blur behind the text. A 30% black box under white text failed over pale skies; 50% was the fix in that case, not a universal number. [Aurora Harley, Nielsen Norman Group](https://www.nngroup.com/articles/text-over-images/) [one source, not tested]
- These scrims are for photo content. The kit's flat-backdrop rule stays for the static layer.

## Before handoff: break the templates
- Run one worst-case set through every role and mode at once: longest headline, one word, empty field, very long handle, a 7-digit number in the stat role, 1 and the maximum slide count, the second script, a very light and a very dark photo, a tall and a panoramic photo. Report breaks before fixing. [Emil Kowalski, break-ui](https://github.com/emilkowalski/skills/blob/3ee2f065beba5b627beba0217d79d17b9c2a8423/skills/break-ui/CATALOG.md), [W3C i18n, citing IBM](https://www.w3.org/International/articles/article-text-size) [backed]
- Size title zones for expansion: short English strings (up to 10 characters) can double or triple in European translation; long ones grow about 30%. [W3C i18n, citing IBM](https://www.w3.org/International/articles/article-text-size) [one source, not tested]
- Scripts such as Nastaliq and Devanagari need more height, not only width: give the zone spare height and render the real string. [W3C i18n, citing IBM](https://www.w3.org/International/articles/article-text-size) [one source, not tested]
- Keep the data realistic (real naming patterns, real limits). Nonsense strings get dismissed and prove nothing. [break-ui](https://github.com/emilkowalski/skills/blob/3ee2f065beba5b627beba0217d79d17b9c2a8423/skills/break-ui/SKILL.md) [one source, not tested]
