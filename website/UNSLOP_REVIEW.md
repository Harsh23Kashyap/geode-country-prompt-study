# Unslop review

Checked against the Unslop signs list by Damir Sokolovsky (CC BY 4.0, commit 620163e). Screenshots opened: 3 of the 3 allowed (desktop-home.png from the first QA run, phone-text-250.png and step-pin-and-compare.png from the passing run).

## Signs found and fixed

- Copy: the "Saved results loaded" status line sat in body text at the top of the page. It now uses the small muted mono style, so it reads as a status note, not a sentence.
- Type: automatic hyphenation split words in the lead and notes ("re-gions", "coun-try"). Hyphenation is now manual for paragraphs and list items.
- Color: "right" and "wrong" in the evidence panel used the Europe slate and Africa clay, the same colours the chart uses for regions, so the two meanings collided. Results now use ink for right and muted text for wrong; the word carries the meaning.
- Layout (from QA, not a slop sign): the chart is in a named scroll region at narrow widths, the object picker is capped at the column width, and the heading size is capped by viewport width at 250% text.

## Signs checked and absent

No gradients, glows, blobs or glass cards. No emoji or sparkle icons. Headings at weight 600, sentence case, no tracked uppercase labels. One accent (brass) used for the key ledger rule, the primary action, the export button and focus. One chart, two series, muted grid and mono labels. No badges, no hover scale, no motion beyond the user-started chart step-through.

## Not verified

phone-text-250.png is 23,748 px tall and showed only as a thumbnail when opened, so it could not be read line by line. The QA runner's overflow and narrow-column checks at 200% (tablet) and 250% (phone) both passed. tablet-text-200.png was not opened, to stay within the 3-screenshot limit.
