## 2026-12-13 14:54 — Grow the leg inside the bug: does sleep on the past self carry a learned skill in a live body

<!-- Lookup for this title (python lookup.py <words> for more):
  lesson L117 A part's learning survives a change of size as behaviour, not weights: after growth, copied gains kept 58-74% of a skill, smooth gain fields 41-52%, sleep toward its past self's behaviour 84-93% 
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


Follows [1418](1418-growing-brains-what-a-part-keeps-when-it-grows.md) (ranked next test 1 in [GROWING.md](../../library/GROWING.md)); coordinator 14:50 relayed go-ahead under the autonomy rule. Reused: L117 (this is its live test), L58/L59 and `legwhy.settle` (per-point gains on recorded leg inputs; log 1126: per-point settle took the ½x leg from 5.3 / 5.9 to 9.6 / 10.2 food), L44 (judge over clouds), L27 (creature on jittered clouds), L103 (a merged or averaged state needs a multi-step test: the live day is that test), L17 (judge in the live world).

**Design (`library/grow_bug.py`).** Critters bug A and C (SPECS before, 4 segments), every leg the field leg leg_field_half2_s3; all other modules exact 1x. Worlds 500000-500009 (fresh; fits use recorded leg inputs, seed 777). Each world draws one leg lineage: a 1x cloud with jitter, and the ½x cloud of every 2nd point.
- **The skill: weak swing muscles.** The body multiplies every swing command by STRONG = 0.6, so the leg must swing 1/0.6 times harder. Probe on worlds 300000-3 (bug A, 1x leg): normal body 6.75, weak body with the genome leg 2.5, weak body with the leg fitted at 1x 6.5. (A stronger body, 1.6, ate *more* with no learning, 12.75, so that direction tests nothing.) Control STRONG = 1: nothing new to learn.
- Learning = one gain per point fitted (150 steps) on recorded leg inputs toward the 1x leg's outputs with the swing divided by STRONG. Arms: `small_genome`, `small_learned` (½x); grown to 1x: `grown_genome`, `grown_keep` (old points keep gains, new points interpolated), `grown_sleep` (keep, then fit toward the small self's outputs on the same recorded inputs), `grown_gated` (sleep only if the small self's outputs sit farther from the grown genome than the small genome's do, then 15 practice steps; else genome + 15 practice), `grown_sleep_practice`, `grown_practice` (genome + 15), `grown_relearn` (fit at 1x, ceiling).

**Predictions.** Weak body (0.6): small_learned well above small_genome; grown_genome near the weak-body genome (~2-3, skill lost); grown_keep in between; grown_sleep ≥ 80% of the way from grown_genome to grown_relearn; gated ≈ sleep + practice. Normal body (1.0): grown_keep below grown_genome (L117's control); gated chooses the genome in most worlds and matches grown_genome. What would change my mind: grown_keep ≥ grown_sleep in the weak body (weights do survive in a live body), or the gate choosing sleep in the normal body (its check fails live).

## Results (bugs A and C, worlds 500000-500009, one leg lineage per world; `library/results/grow_bug/`)

Food per day, mean ± standard error over 10 worlds, A | C. "Gate: sleep" = worlds where the gate chose to sleep on the small self.

| arm | weak muscles (0.6) | normal body (1.0) |
|---|---|---|
| ½x genome | 3.5 ± 1.1 · 3.7 ± 1.1 | 5.4 ± 1.6 · 4.9 ± 1.5 |
| ½x learned | 6.7 ± 1.0 · 7.2 ± 1.0 | 9.5 ± 1.1 · 8.4 ± 1.1 |
| 1x genome | 5.6 ± 0.3 · 6.1 ± 0.4 | 10.6 ± 0.6 · 11.7 ± 0.6 |
| 1x copied gains | 8.4 ± 0.9 · 8.8 ± 0.5 | 10.0 ± 1.5 · 10.4 ± 1.4 |
| 1x sleep on small self | 8.4 ± 1.0 · 8.5 ± 1.0 | 10.1 ± 0.8 · 11.2 ± 0.6 |
| 1x genome + 15 practice | 8.7 ± 0.9 · 8.2 ± 0.9 | 12.7 ± 0.9 · 13.2 ± 1.0 |
| 1x copied gains + 15 practice (added after) | 9.2 ± 0.8 · 9.2 ± 0.9 | 11.9 ± 1.2 · 11.1 ± 1.1 |
| 1x sleep + 15 practice | 10.1 ± 0.4 · 9.7 ± 0.5 | 11.3 ± 0.5 · 11.8 ± 0.9 |
| 1x gated + 15 practice | 10.1 ± 0.4 · 9.2 ± 0.3 (gate: sleep 9/10 · 9/10) | **13.0 ± 0.8 · 12.8 ± 0.9** (gate: sleep 3/10 · 3/10) |
| 1x learned at 1x (ceiling) | 10.1 ± 0.6 · 10.0 ± 0.6 | 13.5 ± 0.8 · 13.2 ± 0.6 |

The one close call, sleep + practice vs copied gains + practice in the weak body, got 20 more worlds (500010-29, `*_w2.json`). Over 30 worlds: 9.5 ± 0.5 vs 8.8 ± 0.7 (A), 9.2 ± 0.6 vs 8.9 ± 0.7 (C). Paired difference per world +0.67 ± 0.55 (A) and +0.30 ± 0.70 (C), wins / ties / losses 11/10/9 and 10/11/9: **not resolved**. Gated + practice over 30 worlds: 9.7 ± 0.5 (A), 9.1 ± 0.5 (C).

**Against the predictions.**
- Learning while small works, and the skill matters live: ½x learned 6.7 / 7.2 vs ½x genome 3.5 / 3.7 in the weak body. Right.
- The grown genome loses the skill: 5.6 / 6.1 vs 10.1 / 10.0 when learned at 1x. Right, though not as low as the 1x probe (2.5) on other worlds.
- "Sleep keeps ≥ 80% of the skill and beats copied gains": **wrong in the live body.** Alone, sleep and copied gains both keep about 62-69% of the way from grown genome to ceiling (A: both 8.4; C: 8.5 vs 8.8). The isolated survey's gap (.84-.93 vs .58-.74) did not carry into the bug. With practice, sleep is a slightly better start, but 30 worlds cannot resolve it.
- Normal body: copied gains under the genome (10.0 / 10.4 vs 10.6 / 11.7), within the noise. The gate chose the genome in 7 of 10 worlds per bug. Right.
- What does hold live is the gate. With 15 practice steps, gated growth reached the ceiling in both bodies: weak 10.1 / 9.2 (ceiling 10.1 / 10.0) and normal 13.0 / 12.8 (ceiling 13.5 / 13.2). Every fixed policy lost in one of the two bodies. Practice from the genome lost in the weak body (8.7 / 8.2). Copying and then practising lost in the normal body (11.9 / 11.1), as did sleep and then practising (11.3 / 11.8).

**What it says.** In a live body, what matters at growth is less *how* the brain carries what it learned (weights or behaviour tie here) than *whether* it carries it. Carry it when the small self learned something the grown genome lacks. Drop it when the small self only made up for being small. In both cases, practise afterwards. The brain can make that call itself from its own outputs, and in this body the call was right: weak body 9/10 carry, normal body 7/10 drop. L117 is narrowed accordingly.

**Limits.** One leg checkpoint, one body change, 2 bugs × 10 worlds (30 for the close call). Learning and sleep are offline fits on recorded teacher-driven leg inputs, not the bug's own recorded day. Growth is ½x → 1x only.

Effort: ~1 h 15 min wall clock; 44 runs of 10-20 worlds, ~4 CPU-hours. Decision (manager/treasurer, same agent): stop here. The next question is sleep on the bug's *own* recorded day and repeated molts, which is a new test, not more worlds of this one.
