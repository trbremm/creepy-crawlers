## 2026-12-13 12:20 — Clashes take one value per ring element

<!-- Lookup for this title (python lookup.py <words> for more):
  reflex L13 (you changed added line matches ~latch|pulse|window) Small leaky cells make one smooth monotone kink; window, latch-with-reset and pulse-stretcher cells failed (0/9, 0/3, 0/12). **Do:** split a two-kink job into one-kink parts (two c
  reflex L60 (you changed volumes/clash.py) A clash that the right build and a merging control both pass cannot choose (the fish's decode clash passed with both wants on one carrier). **Do:** run every sheet's clashes on the
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


Prompted by the hive-for-IR thread (log 2026-12-13 12:08, PR 309): of 12 wrong fish boards, one survivor was joint 5 wired to clock copy 6, invisible because the bend clash clamps every joint to the same y (L56: equal inputs cannot expose a swap).

**Change.** `volumes/clash.py`: a ring port in a situation takes a list with one value per element (an arrow still clamps its x); an expect `interval` may be one [lo, hi] per element; wrong lengths are refused.

**Check (test_clash.RingElements, fixed v2 board).** Shared y = .5: correct and mis-wired boards both pass bend. Ramp y_k = .05(k+1), intervals .4·y_k ± .005: correct passes, mis-wired fails. Report-only tooling; the sheet (IR thread) decides whether its bend clash uses a ramp.

**Lookup.** L56 (swap needs opposed inputs) is the lesson applied; L71 (hive thread) is the measurement behind it.
