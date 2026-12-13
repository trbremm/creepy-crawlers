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

**13:10 update, after PR 311 merged and the compiler's mutant list for sheet 8130aba457a0 (48 of 64 wrong builds killed; PR 316).**
- (a) joint 6 reading joint 7's s_k or v_k survived. Bend now also has case 4 (a v_k ramp .05(k+1) per joint, y .5 → bends .2·v_k ± .003) and case 5 (an s_k ramp → −.12·s_k ± .003).
- (c) and (d): a one-tick vigour delay and a moving-mean window of 15 or 17 do not matter to the want, so the sheet does not pin them. Instead, carry_steer and carry_vigour get arrival *deadlines*: the first joint within 8 ticks (half a beat), the tail within 15 (one beat), at level .2 for steer and .5 for vigour. My first try used windows taken from the shared build: steer arrives at joint 0 at tick 3 and the tail at 8, vigour at 7 and 14. Those windows failed the two-cords build, which is a correct build that arrives *sooner* (joint 0 at 1, tail at 12). A window copied from one build encodes that build; a want states a deadline.
- (b) the decode clamps are a scaffold's range guard. They are not part of the want, so there is no row for them.
- (e) left alone, as the compiler suggested (equivalent or near-equivalent).
Sheet 0337eae7ac60. Shared and two-cords boards both pass every runnable row; round trip 0 differences; `test_ladder test_lower test_clash` OK (2 torch skips). The mutant kill count on the new sheet comes when `--mutants` is on main.
