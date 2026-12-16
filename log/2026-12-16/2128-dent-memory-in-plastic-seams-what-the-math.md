## 2026-12-16 21:28 — Dent memory in plastic seams: what the math explains

Results for the predictions in [21:21](2121-dent-memory-in-plastic-seams-predictions.md). Model: [frankenbolt-dents/theory.py](../../frankenbolt-dents/theory.py). Tests: `python frankenbolt-dents/tests.py silence|lines|resistance|fixed|capacity|sequence`, then `python frankenbolt-dents/summarize.py` ([summary.json](../../frankenbolt-dents/summary.json)). All runs use the shipped worker through [trace.mjs](../../frankenbolt-dents/trace.mjs) (exact on `frankenbolt-seams/births.jsonl` births 0 and 1). Births 0, 500 and 999 differ by ±10⁻⁶ and gave identical seams in every test, so every count below is of histories, repeated three times, not of independent animals.

### The law the rest follows from

In steady state the load of seam k is **L_k = d_k (f_k − f̄_k) + offset**: own familiarity minus a weighted mean of the neighbourhood's, times d_k = 0.30–0.47 (the matrix M has zero row sums and no positive off-diagonals). The sign enters only through which motion habituates a bond. A seam is a Schmitt latch on that contrast with thresholds ±θ = ±0.10.

### 1. How long does a dent last? Forever in silence; until the next crossing push in life

| Test | Prediction | Result |
|---|---|---|
| Seam genome, 10 min silence after 8 push directions × 3 births | 0 flips (contrast shrinks at one rate, offset ≤ 0.047) | **0 flips**, largest load 0.0467, heading drift ≤ 0.10° |
| Resistance genome, same | 0 flips, margin 1.7% (L_c = 0.0474 vs offset ≤ 0.0466) | **0 flips**; largest load 0.0467, lowest resistance 0.0472 (margin 1.0%) |
| Fixed seams, gap after opposite pushes, 4 axes | decays with familiarity, τ = 3 s, to a ring floor | familiarity τ = **3.00 s** exactly; gap excess τ 1.9, 2.9, 3.0, 4.5 s by axis; floor 0.2–0.8° |

L_c is closed form: the resistance a sustained load ℓ settles at, r*(ℓ) = (θ/T_r + low·ℓ/(θT_f)) / (1/T_r + ℓ/(θT_f)), equals ℓ at ℓ² + ℓ(θT_f/T_r − low) − θ²T_f/T_r = 0, so L_c = 0.0474 with θ 0.10, low 0.04, T_f 2 s, T_r 30 s. A ring-site receptor 2% stronger, or a robot whose resting receptors load a seam by more than 0.0474, would erase resistance-genome dents in silence. The seam genome has a factor of two to spare.

### 2. What does it take to reverse one? Crossing experience, not reversal

288 second pushes (4 dent axes × 24 directions × 3 births, 60 s each):
- Same direction: **0 resets** in 12. Predicted.
- Straight back (180°): **1, 2 and 4 resets on the 45°, 90° and 135° axes**, 0 on the 0° axis. My prediction ("never") was **wrong**; the steady-state theory itself foresaw it (it said 0, 1, 2, 1). This is why the seams README saw at most a 12.73° turn after reversal: a reverse push does little, but not nothing.
- Across (90° and 270°): **resets in 24 of 24**, 2–12 seams each. Predicted.
- "Some resets or none": theory right in **279 of 288**. The counts are rougher (the theory flips whole waves at once and ignores transients): at 90° it says 8, 6, 4, 2 where the worker reset 12, 9, 5, 4.

Why: to flip back, a seam must be less familiar than its neighbours by 0.21–0.33. A push along the dent's own line keeps every flipped seam familiar (its new direction points along or against the line, and both kinds of push habituate whichever bonds face them). A crossing push habituates the neighbours and leaves the flipped seam out.

Resistance genome, reverse push after each of 8 dents × 3 births (4 s and 30 s gave the same result; every reset happens within 4 s): 135 resets, 129 predicted by "steady reset contrast ≥ L_c"; the count matched exactly in 21 of 24 histories. Prediction 4 said none below the 0.04 floor: **6 resets were of seams whose steady contrast was below 0.04** (as low as 0.0076). Those come from the transient while neighbours flip, which the steady theory ignores.

### 3. How many memories can 107 bonds hold? 107 bits, one readable direction, about one push deep

- All 107 seams are writable (each flipped under some single push).
- 360 single 4 s pushes (1° apart) wrote **171 distinct maps** (theory's long-exposure limit: 164) and **158 distinct rounded headings**. Heading = push + 179.5° on average (90% within 166–190°), never stepping back as the push turns. So one push stores one direction with about 2° resolution, about 7 bits, through the only reader there is.
- The motor heading Σ s_k b_k a_k is the only thing that reads signs in silence: bends do not depend on sign without motion, so the LED, wheel and IR taps cannot see a dent until the ball moves.
- Three lives of 8 random pushes: the number of flipped seams stays at 39–70 (no saturation; resets balance sets). Fraction of a push's own map still present, above chance (chance = fraction of seams flipped): **0.17 right after it, 0.06 one push later, 0.03 two pushes later**. Interference, not time, is the forgetting. Only 3 lives: treat the curve as a lead.

### What I'd test next
- On the real ball, measure the resting load from its receptors; the resistance genome's 1% margin says this decides whether T1 keeps its dents overnight.
- Aster's seams on PR 424 (`volumes/aster.mjs`) subtract `sign × strain` from the bend: the sign enters the load directly, so the first law above (sign only through familiarity) no longer holds and silence permanence is no longer guaranteed. Not tested here; the branch is unmerged.
- A reader that sees signs (a second readout) would expose the 100 bits the heading hides; worth a school if a creature needs more than one remembered direction.

Code changes: `genome/words.json` (restore the nine `frankenbolt` words the 12-16 merge `ed339217` dropped; `mendel.frankenbolt.grow` refused every genome without them), `volumes/material.py` (`Tissue.kernel()` → `spring_kernel()`; `FieldRunner.kernel` became a string in PR 357 and shadowed it), `docs/genome/data.js` and `genome/results/conformance.json` rebuilt by `genome/check.py --bless`. Toy: [docs/frankenbolt/dents.html](../../docs/frankenbolt/dents.html), engine copied by `frankenbolt-dents/export_toy.py`, replay check `node frankenbolt-dents/check_toy.mjs` (exact over 500 steps).
