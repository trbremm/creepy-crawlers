## 2026-12-13 01:37 — A school across growth with adders in the loop: one seed regains growth, another leans on its adder


Follows the prediction in LOG 2026-12-12 22:37. Arm `mixed` (worlds g = 0, 0, .5, 1 every generation), 20 gens from the toddler schools, shelf adder `fsum_L1H3_s<s>` at a density drawn per world, seeds 1–3 (`growth_mixed_s<s>_parts<s>.json`). Fresh test `growth_parts.py` → `growth_parts_mixed_s{1,2,3}.json` (the first test runs were cut by a container restart and rerun in full).

Recovered / 16 (hand = exact sums; exact = 1-tick lag; then shelf adder at ½×, 1×, 2×, 3×):

| gains | g | hand | exact | ½× | 1× | 2× | 3× |
|---|---|---|---|---|---|---|---|
| s1 | 0 | 16 | 16 | 14 | 13 | 15 | 16 |
| s1 | .5 | 16 | 16 | 14 | 14 | 15 | 16 |
| s1 | 1 | 16 | 16 | 12 | 11 | 15 | 14 |
| s2 | 0 | 16 | 16 | 15 | 16 | 16 | 16 |
| s2 | .5 | 16 | 16 | 15 | 16 | 16 | 16 |
| s2 | 1 | 16 | 16 | 15 | 15 | 16 | 15 |
| s3 | 0 | 9 | 15 | 6 | 6 | 13 | 12 |
| s3 | .5 | 3 | 14 | 10 | 12 | 13 | 16 |
| s3 | 1 | 0 | 7 | 7 | 7 | 10 | 8 |

**Against the prediction.** s1 regains growth carry as predicted (hand 16/16 at every size; parts 11–16 against 2–7 after the toddler-only school). s2 unchanged. Not predicted: s3 got worse. Its toddler on parts at ½×–1× fell from 8–10 to 6, and its gains now fail with exact sums (hand 9, 3, 0 of 16). They have co-adapted to the quirks of adder 3 (it was the worst adder in the cross test, LOG 2026-12-12 22:04). So a school with one frozen part in the loop can tune the gains to that part's errors instead of to the body. The lean reading: the support law should not rely on cancellation inside an imprecise adder. Shelf adders stay out of the support for now; the sums stay a named scaffold. A cancellation-precise part (or a law that never subtracts big pulls) is a BACKLOG item, not this thread's next step.
