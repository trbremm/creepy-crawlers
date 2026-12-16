## 2026-12-14 10:57 — Which change gives away the hidden crossing

PROMOTE, solo editorial pass. Link the [earlier crawler](../2026-12-03.md)
to the [two-link test](0226-what-survives-folding-a-relation-into-a-part.md)
and [reader correction](0237-project-reader-review-for-nuclear-relations.md).
Before checking, expect Flip to leave XX and II tied and split ZI from IZ.
Force 0 should reverse which pair splits. Reject the invitation if changing
paths loses the edit or the exits disagree. Test both widths and both starts.

Added four path buttons to [the toy](../../docs/volume/relations.html),
updated its [card](../../docs/index.html) and existing [Journal item](../../docs/journal/index.html),
and added [chapter 14](../../docs/notes/index.html). No generated copies.
The method, Bestiary and catalog make no affected claim. The day link
points to main, whose local remote-tracking copy lacks the 02:26 entry.

Both predictions held. python -m unittest volumes.test_relations.Relations.test_cuts
gave 32 ties, splits I 0, X 16, Z 12, H 12. Extended and ran
python -m volumes.check_relations_page in Chrome. All 32 preset checks
passed across both starts, edits and widths, along with reset, download
and 64 compiler comparisons. Separate Playwright loopback run at 390 and
1280 px followed Home to toy to chapter to Journal and back, the chapter
list and earlier halves link, and touch or mouse changes to II and XX.
No horizontal overflow or console errors. Local only. Recheck if the
toy changes how it saves an edit or selects the middle.

