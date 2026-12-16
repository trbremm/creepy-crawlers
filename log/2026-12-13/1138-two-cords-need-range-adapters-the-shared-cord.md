## 2026-12-13 11:38 — Two cords need range adapters, the shared cord hid one

<!-- Lookup for this title (python lookup.py <words> for more):
  reflex L55 (you changed volumes/ladder/twowant2_two_cords.plan.json) Paraphrase agreement is not correctness: longer definitions raised agreement 15→19/24 as correct agreement fell 15→12; editing only MAX broke 4/4 sums. **Do:** score interpretation
  reflex L43 (you changed volumes/ladder/twowant2_two_cords.plan.json) A capability plan written by reading the code still got 2 of 9 want lines wrong (wrong clock checkpoint, a missing quarter-turn delay); only a parity replay of the lowered board ag
  reflex L56 (you changed volumes/ladder/twowant2_two_cords.plan.json) A build checked against cases generated from itself passes with two inputs swapped, and equal-input cases never expose a swap (antenna override: same .4751 both ways; .2255 vs .388
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


Lookup: L43 (only a replay of the lowered board finds plan errors) is what happened again here; L60 (clash on board and control) applies.

**Result (compiler thread, 12-13 ~11:35, built boards, deterministic replay).** The two_cords plan as first written (one relay_avg_s2 chain of 12 per want, no ops) FAILS carry_vigour case 0: v = 1.0 arrives as .97 at joint 0 and .70 at joint 11 (.4 passes, .40-.44). The relay family was schooled on |x| up to about .48, so 1.0 is twice outside its range and gets squashed. The shared cord passes only because its G = 1/2 modulation keeps the cord inside that range: **the share_channel pass was also hiding a range adapter.** With a gain of 1/2 into each relay cord and 2 out, two_cords passes every row (steer .42-.51 / -.41..-.38 / cross .00-.05; vigour .96-1.03 / .42-.51 / cross .00-.05).

**What changed.** `volumes/ladder/twowant2_two_cords.plan.json`: each carry line is gain 1/2 (where in) → relay_avg_s2 chain 12 → gain 2 (where out), both hand rules with a retire condition. `volumes/ladder.py`: `RANGE_ADAPTERS = ("gain",)`, an op with `where` in/out may stand on any line. `test_ladder.py`: two_cords now scores 8 hand rules; a missing `where` or `retire` is refused.

**Scores.** two_cords 8 hand ops, volume share 5 of 13, passes 0; shared cord 11 hand ops, 5 of 16, passes 1. On the cord alone: 4 vs 7 hand ops.

**What it says about design (the owner's question: is sharing a channel a tool?).** Sharing one cord did not save parts here; it cost 3 more hand ops. What it did, without anyone saying so, was keep both signals inside the relay's schooled range. So a range check belongs before any pass: compare each want's range with the part's schooled range and write the adapter as its own op, so a pass is judged on what it adds, not on an adapter it smuggles in. Retiring the adapters needs a relay schooled on |x| up to 1.

**12:00 update: v1 fixtures retired.** After the compiler thread's PR 303 (parity test moved to v2), removed volumes/ladder/twowant.{sheet,plan}.json and volumes/held/fish_twowant{,.gaps}.json (still in git history), the v1 clash line in CI, test_same_machine_as_v1, and moved LadderTests/GapTests to the v2 sheet (keep_apart is now tested on an injected share). `python -m unittest volumes.test_ladder volumes.test_lower volumes.test_clash`: 25 tests OK (2 skipped, torch).
