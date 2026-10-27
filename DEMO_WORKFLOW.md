# Boundary demo workflow

Boundary currently presents fictional match, athlete, exposure, permission and fan-action data. The three sample matches are dated 26, 22 and 18 October 2026 and appear newest first. Choosing one match recalculates the shortlist from that match's cohort only. The figures are illustrative, not ICC data or a measure of talent or fairness.

The performance calculator uses `runs + 20 × wickets` as a deliberately simple proxy. It compares each athlete's share of the match's proxy points with her share of the match's demo impressions. The priority score blends normalized performance and relative undercoverage, with the slider controlling the blend. Demo consent is a hard gate. An editor must still judge role, match context and story value.

In Story studio, generate a deterministic draft, then edit its headline, standfirst, byline, section heading, article paragraphs, quote and supporting-image caption. An editor can attach one original PNG, JPEG or WebP image under 1 MB. That upload is stored in the same browser only; the original fictional cricketer artwork remains the cover. Editing an approved story returns it to draft review.

Fan view lists each current draft and approved demo story. Select one to preview it, or open its standalone article page. Drafts are labelled unpublished and cannot accept fan-action clicks. Approved demo stories can record simulated interest clicks, but no story is sent to fans or ICC channels. On static hosting, a standalone demo URL works only in the browser that holds the story. The loopback Python server can also supply draft text from its database; uploaded images remain browser-scoped.

For a clean walkthrough, reset the demo session. This removes fictional drafts, recorded clicks and browser-stored supporting images, and restores the starting match data. It does not affect any ICC system.
