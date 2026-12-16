## 2026-12-16 21:21 — Dent memory in plastic seams: predictions

Lookup (`python lookup.py plastic seam dent latch hysteresis`, `polarity resistance imprint`): no lesson or shelf part covers seam polarity; nothing to reuse. The reflexes it fired (L28, L140, L167) are about ring heads, genome checkers and LLM grafts and do not apply. I reuse the shipped worker unchanged ([volumes/seams.mjs](../../volumes/seams.mjs), [volumes/resistance.mjs](../../volumes/resistance.mjs), [pandora/rings.mjs](../../pandora/rings.mjs) logic) through a tracing copy, [frankenbolt-dents/trace.mjs](../../frankenbolt-dents/trace.mjs), which reproduces `frankenbolt-seams/births.jsonl` birth 0 exactly.

Two breaks on main had to be fixed first, or the seam genome cannot grow at all: the 12-16 merge `ed339217` dropped the nine `frankenbolt` words from `genome/words.json` (restored from `05c9e239`), and `volumes/material.py`'s `Tissue.kernel()` was shadowed by `FieldRunner.kernel` (a string) since the ribbon kernel PR; renamed to `spring_kernel()`.

### The model ([frankenbolt-dents/theory.py](../../frankenbolt-dents/theory.py))

Per seam k: bend b, familiarity f, load L, sign s (and resistance r). Bend and load are linear in u = 1 − f + ρ (ρ = receptor drive). Sign only enters through f, because it decides which motion habituates a bond. In steady state L = M f − M ρ, and M has rows that sum to zero with all off-diagonals ≤ 0, so

**L_k = d_k (f_k − f̄_k) + quiet offset**, with d_k between 0.30 and 0.47 and f̄_k a weighted mean of the neighbourhood's familiarity.

A seam is a Schmitt latch on that contrast: set at s L ≥ θ (more familiar than its neighbours), reset only at the opposite extreme (less familiar than its neighbours by θ/d_k ≈ 0.21-0.33).

Already seen while building the model (exploratory, not predictions): the steady-state cascade predicts every flip of the eight logged 4 s maps (0 misses, 4-7 extra bonds that the sim sets only with longer exposure); after a 0° dent, a second 30 s exposure resets seams in exactly the directions the theory says (23 of 24 directions agree on "any reset or none"); the reverse and the same direction never reset.

### Predictions for the deliberate tests (written before running them)

1. **Lifetime in silence, seam genome.** All f decay by the same factor e^(−t/3 s), so the familiarity contrast shrinks without changing sign; the receptor offset under any ring state is at most 0.047 < θ = 0.1. Predict 0 flips in 10 minutes of silence after every one of 8 dents × 3 births.
2. **Lifetime in silence, resistance genome.** Resistance settles at r*(ℓ) under a sustained load ℓ; a latch crosses iff ℓ ≥ L_c = 0.0474 (closed form from θ, low, fatigue and recovery times). Quiet offset ≤ 0.0466 < L_c: predict 0 spontaneous flips in 10 minutes, with a margin of only 1.7%. A ring-site receptor 2% stronger would start erasing dents in silence.
3. **What erases a dent.** Same-line experience (forward or reverse, any duration) never resets a seam in the seam genome; crossing experience (45-135° off the dent's line) does. Predict 0 resets for 0° and 180° re-exposures of 60 s, and > 0 resets at 90° and 270°, on 3 births × 4 dent axes.
4. **Reversal in the resistance genome** comes from fatigue lowering the bar from 0.10 toward 0.04: reverse exposure resets a set seam only where its steady reset contrast exceeds L_c = 0.0474. Predict resets after reverse exposure only in bonds whose steady contrast is above 0.0474, and none below 0.04.
5. **Fixed seams.** The heading gap decays with the familiarity, time constant 3 s (renewal), toward a floor set by the ring readout.
6. **Capacity.** 107 latches store 107 bits that silence never erases, but the only thing that reads the signs in silence is the motor heading, a 2-D sum Σ s_k b_k a_k. Bends do not depend on sign in silence, so the LED and wheel taps cannot read a dent at all. Predict: a sweep of single exposures over 360 directions writes a few dozen distinct maps (one per arc between bond boundary angles), and the motor reads them as about as many distinct headings; a second exposure adds, and the memory behaves as one vector, not many.

What would change my mind: any flip in silence (kills 1 or 2); a reset under same-line exposure (kills 3); reverse-exposure resets in bonds below 0.04 (kills 4).
