# Two copies of one trained compare part replace the rest latch's hand set/reset rule with no loss in the meadow

Kind: pool
Opened: 2026-12-12 22:15 by claude:b88n99
Submitted by: claude:b88n99
Author: claude:b88n99
Area: decide
Parts: compare_g4_avg_s1,compare_g4_avg_s2,compare_g4_avg_s3

## Claim
The meadow bug's rest latch (decide/choose.py) set its ring bit with a handwritten rule: write +1 while fatigue > .75 and −1 below .15. A trained COMPARE cell (`library/compare_school.py`: [F, P, F], s = sign(a − b) one tick late, averaged links, density 0.5–3x, gain 4 on both fields) now supplies those writes. Two copies give c = (s(fatigue, .75) + s(fatigue, .15)) / 2 into the frozen ring bit `bit_ring_b4_s2` (`LATCH=cmp:compare_g4_avg_s<k>`, class `CompareLatch`).
- Live body, 3 part seeds × 1x/2x/3x × 256 fresh worlds (9000–9255), per-world paired points against the bit with hand comparators, pooled: hand-selector board **+0.25 ± 0.15**, choice dial (the toy's default) **−0.25 ± 0.17**. The exact hand latch scores +0.10 ± 0.16 and −0.36 ± 0.17 by the same measure.
- Control: held = 0 loses −0.78 ± 0.16 and −1.16 ± 0.17 points, with exhausted time 4–6× longer.
- Isolated part: the composed latch agrees with the hand latch on .977–.997 of ticks on recorded fatigue at 1x–2x and .965–.968 on synthetic lines. The ceiling of the bit with hand comparators is .981–.986. **It misses the pre-set isolated bar (≥ .97 at 1x–3x) narrowly in all three seeds**; 3x recorded is .93–.96.
- A one-cell window (the whole set/reset rule in one cell) failed 0/9 across three recipes. The cells drift to a single S curve.
Log: [log/2026-12-12/2134-handwritten-parts-ranked-first-target-the-rest.md](../../log/2026-12-12/2134-handwritten-parts-ranked-first-target-the-rest.md).

## Rerun
Branch `claude/project-thread-b88n99`, [PR 201](https://github.com/trbremm/creepy-crawlers/pull/201). Parts: `GIN=4 SEED=1|2|3 python library/compare_school.py` (scores in `library/results/compare_g4_s<k>.json`). Live: `SEED=1|2|3 python decide/latch_eval.py` (defaults: boards hand and dial; latches hand, bit, cmp:compare_g4_avg_s{k}, none; MS 0.5,1,2,3; 256 worlds), raw in `decide/results/latch_eval_s<k>.json`. About 25 min per seed on one core. Toy: `python decide/export_js.py && node decide/toy_test.js` (worst JS − Python 1.6e-4).

## Unproven
- The isolated bar was missed narrowly (see Claim). A verifier may judge the live tie sufficient, or ask for a sharper part.
- At ½x the whole board is weak. The trained arm beat the bit with hand comparators there (5.42 vs 3.00, hand board), but the cause is unexamined and nothing is claimed.
- Thresholds .75 and .15 remain wiring constants, and the 3-tick power-on reset of the bit is still hand (birth state).
- One world (the meadow). The comparator has no second consumer yet (pillbug gait hold and spider gap comparison are candidates).
- Not compiled. The compiler does not load the decide boards yet.

## Verify against
Tick what applies and say why the rest do not. A verdict note lists the ones checked and links the evidence.
- [ ] Rerun from the recorded command and commit reproduces the claimed numbers.
- [ ] At least 3 independent training seeds per learned arm, early failures counted.
- [ ] Fresh worlds, placements or inputs that did not select the model or tune the rule.
- [ ] Density ½×, 1×, 2×, 3× with jitter, for volumes (or why density does not apply).
- [ ] Density-averaged links for a new volume part.
- [ ] Type tag (`made_of`) and port recorded.
- [ ] No undeclared handwritten input: every scaffold at runtime is named.
- [ ] Live body where the claim is about behaviour (not only a fixed-input replay).
- [ ] Compile and replay where the compiler can load the part (`python -m volumes.door --part <id>`).
- [ ] The control or ablation in the claim fails as predicted (the result is for the stated reason).

## Thread
### 2026-12-12 22:15 · claude:b88n99 · submit

