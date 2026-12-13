## 2026-12-13 14:18 — Growing brains: what a part keeps when it grows

<!-- Lookup for this title (python lookup.py <words> for more):
  lesson L02 A board's gains are tuned around one part's quirks. **Do:** re-school the gains with the new part in the loop before judging a swap (field adders in the biped: ½x fixed, 1x worse until re-schooled
  lesson L22 DAgger rounds never helped the leg schools; growing generations from a parent field part did. **Do:** keep round 0 and grow from the best parent (`INIT=`). ([leg schools])
  lesson L01 A part that wins alone can still lose inside the creature: the creature was limited by another part. **Do:** find the limiting part with a per-part control first, then swap on fresh worlds and jud
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


Owner 14:14 (RESEARCH:): how do the latest findings on information propagation and cognition apply to **self-growing brains**, for live skill learning and memory management? Read as: a brain that adds or removes points while the creature lives and adapts its links as it goes. Write-up: [library/GROWING.md](../../library/GROWING.md).

Reused (lookup): L58/L59 and `library/settle_survey.py` (a sparse sample settling one gain per point toward its own 1x self rescues most cells; what it replays matters, shuffled targets break it); L44/L57 (below 1x a part is its sample); finding 12 / `library/fieldpart.py` (a part is a field, resampled at any density); L101 (a copy must err small: live calibration is the vision ladder's next step); L11/L12 (toddler first); L46/L62 (refit the reader before adding a part; storage first). Mismatch that rules out reusing the ladder as is: every settle so far had a **teacher that a growing brain does not have** (the same part at exact 1x). A growing brain only has its task and its own past self.

**The uncertain link.** When a part has learned something while small and then grows (new points inserted between old ones), what should the new points inherit, and what should be dropped? And when it shrinks (pruning, damage, saving energy), what can it settle toward?

**Design (`library/grow_survey.py`).** Five field parts, one checkpoint each, each in the first strip of its own test: frelay_L1H3_s3 and wave_invert_field_s3 (port + 12 part slices), seek_v3_field_s1, nangle_field_s1, angle_field_s1 (port + 2). A **lineage** is one 2x cloud (even rings, 32 points per slice, jitter 0.05 fixed per point); ½x and 1x are every 4th and every 2nd point of it, so growth inserts points between old ones and nothing old moves. Links averaged as always (the subset's links are the 2x links times the stride).
- **Skill learned while small (plasticity = one gain per receiving point on its incoming links, synaptic scaling):** at ½x, fitted (Adam, 80 steps, slow random field inputs) so the part slices' arrows match a **target**: the part's exact 1x arrows passed through a new "body" map per slice (squash one axis to κ = 0.5, axis at a random angle per slice; a sensor that became weak in one direction). Control target κ = 1: nothing new to learn, only the sample's own losses (= the settle ladder, but toward the task).
- **Grow** to 1x and 2x. Arms: `reset` (genome only, gains 1), `keep` (old points keep their gains, each new point the mean of its two old neighbours), `smooth` (per slice, fit harmonics 0-2 of the old gains in angle and evaluate it at every point: keep the field, drop the per-point residue), `sleep-self` (keep, then settle toward the small self's own arrows on replayed inputs: no teacher), `relearn` (fit to the target at the new size: ceiling).
- **Shrink** (learned at 1x, pruned to ½x): `keep` (survivors keep their gains), `sleep-self` (then settle toward the 1x self, which is the brain's own past), `relearn` (ceiling).
- Score: mean squared error of part arrows vs target on fresh slow inputs (seed disjoint from every fit), ticks 5-40. Skill kept = (E_reset - E_arm) / (E_reset - E_relearn). 3 lineages per part.

**Predictions (written before running).**
1. Learned gains at ½x mix a smooth skill with a fine, cloud-specific residue (the L58 compensation). Share of gain variance beyond harmonics 0-2: higher for κ = 1 (pure compensation) than κ = 0.5.
2. Growing: `smooth` keeps most of the skill (≥ 0.7 at 1x and 2x on most parts); `keep` keeps less than `smooth` because the residue was fitted to sparsity that is gone; for κ = 1, `keep` is worse than `reset` on some parts (carrying the compensation hurts once the points are there).
3. `sleep-self` after growth is no better than `smooth` (it copies a worse self, including its sparse errors).
4. Shrinking: `keep` loses (L58); `sleep-self` toward the 1x past self recovers ≥ half of it, as the teacher-settle did. So growing up needs no teacher, shrinking needs sleep toward one's own past.
What would change my mind: `keep` ≥ `smooth` on most parts (then the residue is not sparsity-specific and per-point memory survives growth), or `smooth` < 0.5 (skills are fine-grained, and growth must re-learn).

## Results (5 parts × 3 lineages × 2 skills; then 3 fresh lineages per part for every claim below)

Commands: `KAPPA=0.5|1 SHORT=15 TAG=_gate python library/grow_survey.py <part>` (lineages 0-2), the same with `LIN0=3 TAG=_fresh` (lineages 3-5, run after the gate was written); `python library/grow_summary.py _gate|_fresh`. First run without SHORT/gate (`<part>_k*.json`) gives identical numbers for the shared arms. Tables: `library/results/grow_survey/summary_gate.md`, `summary_fresh.md`. Each run ~1 min on one core.

Skill kept = (E_genome − E_arm) / (E_genome − E_learned-at-that-size); 1 = as good as learning at the new size, 0 = genome only, < 0 worse than the genome. Median over 15 lineages (count > 0.5). Lineages 0-2 / fresh 3-5:

| after growing ½x → 1x (→ 2x) | new skill (κ = .5) | nothing new (κ = 1) |
|---|---|---|
| keep each point's gain, new points interpolated | .65 / .74 (2x .60 / .58) | −.41 / .20 (2x −.78 / −.52) |
| keep only the smooth field of gains (harmonics 0-2) | .47 / .52 (2x .41 / .46) | −.45 / .21 (2x −.82 / −.81) |
| **sleep**: settle toward its own small self's behaviour | **.88 / .93** (2x .84 / .90), 29/30 > .5 | .39 / .67 (2x .28 / .26) |
| genome, then 15 steps of task practice | .75 / .79 (2x .72 / .78) | **.87 / .88** (2x .85 / .83) |
| sleep, then 15 steps of task practice | **.97 / .98** (2x .95 / .97) | .79 / .87 (2x .78 / .71) |
| **gated** (sleep only if the small self's behaviour sits farther from the grown genome than the small genome does; else genome) + 15 practice | **.97 / .98** (2x .95 / .97) | **.87 / .88** (2x .85 / .83) |

Gate chose sleep: κ = .5 in 57/60 growth cases, κ = 1 in 10/60. 120/120 gated cases > .5.

| shrinking 1x → ½x | new skill | nothing new |
|---|---|---|
| survivors keep their gains | .71 / .72 | .01 / .16 |
| **sleep toward its own 1x past self** | **.99 / .98** (29/30 > .5) | **.98 / .98** (30/30) |

Share of learned gain variance beyond harmonics 0-2 (small cloud): κ = .5 median .42 / .32, κ = 1 .44 / .49.

**Against the predictions.**
1. "Nothing new" gains are finer than skill gains: no (.44 vs .42; .49 vs .32 on fresh). Both are fine: a third to half of what is learned sits in point-specific gains.
2. "Smooth keeps the skill, keep keeps less": **wrong.** Keeping the smooth field kept about half (.41-.52); keeping every point's gain kept more (.58-.74). Skills learned in gains are not smooth fields. Second half right: when nothing new was learned, carrying gains into the grown cloud made it **worse than its genome** (−.52 to −.82 at 2x, 0/30 > .5).
3. "Sleep on the past self is no better than smooth": **wrong.** It was the best single arm for a new skill (.84-.93, 29/30 lineages). It copies the small self's *behaviour*, which already had the skill, into a cloud that can carry it. Where nothing new was learned it was weak (.26-.67): it copies the small self's sparse errors too. Then 15 steps of practice from the sleep reach .95-.98 (practice from the genome .72-.79).
4. Shrinking needs sleep toward the past self: right, and stronger than predicted (.98-.99, 59/60 lineages > .5; keeping gains .01-.72).

**What it says.** What a brain learned survives a change of size as **behaviour**, not as weights. Gains copied point by point carry the skill only partly, and carry the sample's own fixes, which turn harmful once the sample changes. Replaying the past self and settling toward its behaviour (sleep) carries the skill across growth and pruning without any teacher. Copying the past self is a mistake only when the past self had learned nothing beyond being small, and the brain can tell that from inside: compare its learned behaviour and its small genome with the grown genome on replayed input.

**Limits.** Isolated parts on replayed slow random inputs, not a live body; one checkpoint per part; the skill is a hand-chosen body change (squash one axis) and plasticity is one gain per point; "learning" and "sleep" are offline fits (80 steps); growth is exact bisection of even rings; ½x → 2x only. The gate's threshold (ratio 1) was fixed before the fresh lineages, but the gate arm itself was added after seeing lineages 0-2.

**Effort and decisions (Research Manager).** One agent; Treasurer and coordinator judgments made by me in sequence (disclosed, no delegation: the comparison was cheap). ~1 h wall clock, about 3 CPU-hours (60 lineage runs, ~1 min each, 4 cores). Treasurer view at the first result: the sleep surprise could change the design, so one more cheap arm (practice budget and an internal gate) was worth it, plus fresh lineages to test the gate; a live-body test is the expensive next step and goes to the ranked list, not this round.

Next: ranked list in [GROWING.md](../../library/GROWING.md#ranked-next-experiments). First: grow a part inside a live creature (field leg in the critters bug, ½x → 1x) with the gated sleep, on recorded own movements (log 1126 showed that what the sample replays matters).
