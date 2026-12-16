## 2026-12-12 22:37 — Prediction: a toddler-weighted school across growth keeps carry with adders in the loop


Follows LOG 22:36 (toddler-only school with shelf adders in the loop fixed the toddler but s1 lost growth carry).

**Design.** New arm `mixed` in `biped/growth_school.py`: each generation's 4 worlds use g = 0, 0, .5, 1 (toddler-weighted, so the hardest body still dominates). Same start as LOG 22:36 (the toddler schools `growth_toddler_s<s>.json`), same ES settings (20 gens, σ .15, lr .10, 6 pairs, kick ×3), shelf field adder `fsum_L1H3_s<s>` at a density drawn per world. Seeds 1, 2, 3. Fresh-world test with `growth_parts.py` (same 8 test seeds × 2 sides as before).

**Prediction.** s1 regains carry: ≥ 14/16 at g = .5 and 1 on parts at 1×–3×, toddler stays ≥ 14/16. s2 unchanged. s3 toddler ½× stays the weak cell (≤ 10/16), because ½× is an adder precision limit, not a gain problem.

**What would change my mind.** If mixed worlds lower the toddler scores by more than 2/16 per cell, toddler and adult want different gains under the adder's noise. Then a growth-scheduled gain (gains as a function of g) is the lean answer, not one frozen set.
