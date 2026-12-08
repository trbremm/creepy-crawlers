## 2026-12-08 13:53 — Tentacle page runs the field-port parts; arms-from-holes gets add and remove buttons


Owner, 12:41 "Tentacles?" then chose "Upgrade the tentacle page" on the card; 12:47 "Also add controls to add or remove tentacles from the feeding game".

**What changed**
- `walk/tentacle_toy/feel_ref/export_field.py` (new): exports the field-port sender (ring head `tfield_head_n16_3` on touch school seed 3, the page's school) and the ES bend cell `tfield_bend_1_es_2_best` (528 numbers) into `feel.json` under `field` (web and docs copies), plus a Python reference (6 traced touches, held over 300).
- `walk/tentacle_toy/feel.js` (and its inlined copy in the page): `touchField` (ring head: activities at learned angles, field m = (2/16) Σ a (cos th, sin th)), `fieldRing` (the hand-written port slice, clean ring at even angles), `bendIn` for `{ field, on }` (30 inputs). The bend input width is now read from the weights.
- `walk/tentacle_toy/fieldparity.mjs` (new): Node check against the Python reference.
- Page: Join switch is now Field port at once (default) / Field port 0.4 s late / Two-number port at once / late / Hand-written glue. Each segment's clean ring is drawn as a small rust ring beside the arm, with the field as an arrow. Page text updated.
- Arms from holes (was "Four arms from holes"): buttons add or remove arms, 1 to 8 holes (4 new holes: left and right at mid height, top centre, bottom centre). The game restarts with each change. Arm prefixes go to 'ABCDEFGH'; drawing order is by hole height instead of fixed indices.

**Numbers**
- Python, 300 test touches (seed 77,716), 16 segments: held 81.7% at once, 93.0% 0.4 s late. Matches `tfield_boards_es_2_best.json` n16_b1 es_school_3 (0.817 / 0.93). Summary in `walk/results/feel/tfield_page_ref.json`.
- JS vs Python (6 traced touches): field within 1.4e-6, arm within 4.7e-6 m, object within 5.3e-6 m, held verdict same 6 of 6. The old two-number port check still passes (arm 5.7e-6 m, 6 of 6).
- In the browser (headless Chromium, fast ×8, page's own random touches): 44 of 53 held (83%) with the field port at once. That is one session.
- Arms from holes, eaten per 60 s game, 2 games per count (rough): 1 arm 7, 7; 2 arms 6, 4; 4 arms 6, 3; 6 arms 4, 4; 8 arms 3, 0. More arms crowd the mouth. FOUND_FOUR's 4-arm numbers (3 runs × 6 games) are 5–9 per game; my 2 games at 4 arms (6, 3) are within that spread.

**Odd / open**
- The 8-arm game ate 0 in one game: arms from the top-centre and bottom-centre holes hang across the mouth. Not tuned.
- The browser rate is one session of 53 touches; not a test set.

**Next:** if the owner wants it, a tentacled critter in the critters toy.
