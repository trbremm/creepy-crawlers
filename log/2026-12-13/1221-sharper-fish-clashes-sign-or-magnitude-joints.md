## 2026-12-13 12:21 — Sharper fish clashes: sign or magnitude, joints, arrival

<!-- Lookup for this title (python lookup.py <words> for more):
  lesson L61 A design trick can hide a range adapter: the fish's shared cord passed and two relay cords failed (v = 1.0 fell to .70) only because the share's gain kept signals in the relay's schooled range. **
  reflex L55 (you changed volumes/ladder/twowant2.plan.json) Paraphrase agreement is not correctness: longer definitions raised agreement 15→19/24 as correct agreement fell 15→12; editing only MAX broke 4/4 sums. **Do:** score interpretation
  reflex L43 (you changed volumes/ladder/twowant2.plan.json) A capability plan written by reading the code still got 2 of 9 want lines wrong (wrong clock checkpoint, a missing quarter-turn delay); only a parity replay of the lowered board ag
  reflex L56 (you changed volumes/ladder/twowant2.plan.json) A build checked against cases generated from itself passes with two inputs swapped, and equal-input cases never expose a swap (antenna override: same .4751 both ways; .2255 vs .388
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


Lookup: L60 (a clash both the build and a control pass cannot choose), L56 (equal inputs hide a swap: a ring situation with one value on every element), L50 (a chooser needs cases with incompatible actions) apply.

**Why.** The research thread "Apply hive research to the compiler" (log 2026-12-13 12:08, PR 309, L71) found that the fish's clashes reject 9 of 12 plausible wrong builds. The two survivors that the sheet format allowed: a ring situation sets one value on every joint (a joint wired to the wrong clock copy passes), and carry_steer's [.2, .6] band only read the sign (a halved steer gain passes).

**What changed.** `volumes/ladder.py`: every interval row needs `reads` (sign | magnitude) and `ladder check` prints the sign-only count. Rows may name one ring `element`. New `arrive` rows (element, [t1, t2], level). The sheet needs `written_by`, and `judged_by` may not be the author. `twowant2.sheet.json`: intervals labelled (4 of 15 sign-only, all head lines, not runnable today); carry_steer is now magnitude ±[.3, .55]; written_by claude:1esl7q. Plan hashes and the held board's description were regenerated (board otherwise identical; sha 8130aba457a0). PLAN_ir.md: the format, plus the blind second-reader protocol.

**Numbers.** Clashes on the held v2 board: all 5 runnable rows still pass (carry_steer .41-.49 / -.49..-.43 / cross -.03..02 inside the new band). Ladder round trip 5 lowered, 3 gaps, 0 differences. `python -m unittest volumes.test_ladder volumes.test_lower volumes.test_clash`: 28 OK (2 torch skips). Not measured here: the mutation count with the new band (the research thread's harness is in PR 309; their ±[.3, .5] gave 11 of 12).

**Next.** Ask the compiler thread to make clash.py take per-element situations and run `element`/`arrive` rows, then add a ramp situation and an arrival row to carry_steer.
