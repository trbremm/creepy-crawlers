## 2026-12-13 12:45 — Fish sheet gets a per-joint bend ramp and arrival rows

<!-- Lookup for this title (python lookup.py <words> for more):
  reflex L13 (you changed added line matches ~latch|pulse|window) Small leaky cells make one smooth monotone kink; window, latch-with-reset and pulse-stretcher cells failed (0/9, 0/3, 0/12). **Do:** split a two-kink job into one-kink parts (two c
  reflex L55 (you changed volumes/ladder/twowant2.plan.json) Paraphrase agreement is not correctness: longer definitions raised agreement 15→19/24 as correct agreement fell 15→12; editing only MAX broke 4/4 sums. **Do:** score interpretation
  reflex L43 (you changed volumes/ladder/twowant2.plan.json) A capability plan written by reading the code still got 2 of 9 want lines wrong (wrong clock checkpoint, a missing quarter-turn delay); only a parity replay of the lowered board ag
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


Lookup: L56 (equal inputs hide a swap) is why bend gets a ramp; L60 applies.

**What changed.** `volumes/ladder/twowant2.sheet.json`:
- bend gets case 3, a ramp y_k = .05(k+1) with s_k 0 and v_k 1, and a per-joint magnitude interval .4·y_k ± .005. A joint wired to another joint's wave fails it (compiler thread, PR 311).
- wave gets two `arrive` rows on case 0 (c held at .5, level .3): element 6 in [7, 9] and element 11 in [12, 14]. The measured arrival is k + 2 ticks (compiler thread: element 6 at 8, element 11 at 13); a lowering with two extra ticks of lag arrives at 10 and fails.
Sheet sha c6e1b76acbd5. Plan hashes and the held board's description were regenerated (board otherwise identical).

**Numbers** (held v2 board, PR 311's clash.py, deterministic replay). Every runnable row passes: bend case 3 is .02 to .24 across joints, inside its bands; wave arrives at element 6 at tick 8. Interval rows: 4 of 16 read only the sign (head, not runnable). This needs PR 311 on main, because main's clash.py refuses `arrive` rows.
