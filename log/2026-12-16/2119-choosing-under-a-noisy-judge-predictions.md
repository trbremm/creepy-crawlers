## 2026-12-16 21:19 — Choosing under a noisy judge: predictions


Thread "Explain why designers find but don't choose" (claude:h6txqd). Owner asked (20:13) for the math of finding versus choosing; coordinator brief: find the law that predicts when choosing goes wrong, derive the fix, test it on the designers' data and fresh runs.

**Lookup.** `python lookup.py winner curse judge noisy choose selection`: nothing. Related by analogy: L72 (choice needs a ring-wide mean) and the pool lead on near-equal bumps, where 0.02 rad jitter decides near-ties. Same law at a smaller scale: a chooser can only separate options whose gap is larger than its noise.

### The law (written before the fresh test)

The judge sees d = t + σz, where t is what a candidate earns on the exam worlds. Two consequences:

1. **Pairs (Thurstone).** The judge prefers the worse of two candidates with probability Φ(−Δ / (σ√2)), Δ their exam gap.
2. **Sets (breeder's equation R = h²S, read on the exam scale).** A set whose exam scores spread by τ offers a *found* gain τ·eₙ over its mean (eₙ = expected max of n standard normals). The judge keeps a fraction ρ = τ / √(τ² + σ²) of it. Regret (chosen minus best available) = (1 − ρ)·τ·eₙ.

So finding and choosing pull apart exactly when search works: a good explorer fills its set with contenders within about σ of each other, τ shrinks, ρ falls toward 0 and the judge becomes a coin among them. Finding is measured with the exam (hindsight); choosing has only the design world.

### Retro look (exploration, uses exam data, not a test)

- Over the whole menu the design world ranks recipes well: correlation with the exam 0.95–0.96 (memory, 3 lives), 0.59–0.98 (motion, 12 fresh worlds).
- Among the exam's top 5 recipes the correlation is −0.43, −0.64, −0.07 in the three memory lives, and −0.66 to +0.79 in motion. That is the range restriction the law predicts.
- **Memory ceiling:** even judging all 20 recipes with the design life picks an average exam error of 20.236 mm/s² against a menu best of 19.091. The recursive arm chose 20.333 from sets whose best was 19.263; every arm chose 20.25–20.33. The gap is the judge's, not the search's.
- Task mismatch is not the cause in memory: judging the design life with the exam's own masks correlates 0.993–0.999 with the original judge and picks the same.
- Motion σ fitted (Thurstone, top-15 pairs) on the 32 **training** worlds: 1.867 mm/s² with one design world; 1.245, 0.772, 0.573 with 2, 4, 8 averaged worlds (1/√k predicts 1.32, 0.93, 0.66: noise is mostly independent between worlds).
- Main issue: `genome/words.json` on main lost its frankenbolt dialect in the 12-16 merge, and `volumes/material.py` `Tissue.kernel` clashes with FieldRunner, so new Horizon worlds cannot be grown here (no torch either). Fresh runs below are fresh *searches and judges* over the 44 existing motion world tables and 3 memory lives; no new worlds.

### Predictions (σ from training worlds only; fresh 12 worlds and 3 lives untouched by the fit)

P1. **The law's regret on the recursive sets.** Motion, recursive arm, 1 design world: predicted regret 0.64 mm/s² (observed in retro 0.40; the law over-predicts motion, so judge the fix below by ratios). Memory: law with leave-one-life-out σ predicted 0.92 against 1.07 observed.

P2. **The fix the law predicts: spend evaluations on re-judging finalists, not on more proposals, once contenders are within σ.** On the frozen recursive motion sets (proposals unchanged, exam excludes every world the judge saw):
- re-judge the design world's top 3 on 1 extra world: regret ratio vs baseline ≈ 0.78 (0.499/0.642);
- top 3 on 3 extra worlds: ≈ 0.59 (0.380/0.642);
- all 13 on 1 extra world: ≈ 0.74.
Would change my mind: re-judging on more worlds leaves the regret ratio above 0.9.

P3. **Memory, same fix with a second life.** Judge on life i, re-judge top 3 on life j, exam on life k (all 6 orders), against life i alone on the same exam life k: regret falls (ratio below 1, roughly 0.75 if lives behave like motion worlds). Would change my mind: no fall; then life-to-life noise is not the cause and something shared (the masks, the task) is.

P4. **Budget crossover with uniform search** (fresh motion worlds, 12 world-evaluations per decision, 2000 random sets per policy). Law on the training menu predicts chosen exam error: 12 candidates × 1 world 10.39 < two-stage (10 + top 2 re-judged) 10.44 < 8 + top 4: 10.70 < 6 × 2: 11.28 < 4 × 3: 12.42 < 3 × 4: 13.40. With a wide menu (τ ≫ σ) proposing more wins; re-judging only pays once the set has concentrated (P2). Would change my mind: 6 × 2 beating 12 × 1 on fresh worlds.

Next: run `choosing/test.py` on the fresh data and compare here plainly.
