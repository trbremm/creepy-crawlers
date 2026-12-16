## 2026-12-16 21:45 — A resistance floor chosen by the dent formula

Owner asked for an improvement after the dent results ([21:28](2128-dent-memory-in-plastic-seams-what-the-math.md)). Lookup: L218 (the dent law) is what this builds on.

**Problem.** The resistance genome keeps its dents in silence by 1-2%: the worst resting load over all ring states is 0.0466 and the latch's bar under sustained load bottoms out at L_c = 0.0474. A slightly stronger resting receptor on the real ball would erase dents with nobody touching it.

**Change, derived not tuned.** Pick the bar first: L_c = 1.25 × 0.0466 = 0.0582. Invert the closed form, low = L_c + θT_f/T_r − θ²T_f/(T_r L_c) = 0.0534 (was 0.04). Nothing else changes. New genome `mendel/safe_resistance.py` (format `t1-resistance-safe-v1`, founder = the seam genome, same material law, only `low` and its derivation recorded); the original `mendel/resistance.py` and its experiments stay as they are.

**Predictions (before running).**
1. Silence: 0 flips in 10 min after 8 push directions × 3 births; lowest resistance ≥ 0.0582-ish, so the margin is about 25% instead of 1%.
2. Reversal is kept but costs more: a reverse push after each dent resets roughly the seams whose steady contrast was ≥ 0.0582. From the old run that is about 105 of 135 resets, and some reset in 21 of 24 histories. Transients may add a few.
3. What would change my mind: any flip in silence, or reversal disappearing (fewer than 12 of 24 histories with a reset).

### Results (`python frankenbolt-dents/tests.py safe` → [safe-silence.json](../../frankenbolt-dents/safe-silence.json), [safe-resistance.json](../../frankenbolt-dents/safe-resistance.json))

The stored floor rounds to 0.0535, so L_c = 0.0583.

| | old floor 0.04 | derived floor 0.0535 |
|---|---|---|
| Flips in 10 min silence (8 directions × 3 births) | 0 | **0** |
| Largest resting load / lowest resistance in silence | 0.0467 / 0.0472 (margin 1%) | 0.0467 / **0.0591 (margin 26%)** |
| Seams reset by a 4 s reverse push (24 histories) | 135 | **111** (predicted about 105) |
| Histories where the reverse push reset something | 24 / 24 | **24 / 24** |
| Resets of seams whose steady contrast was below the floor (transients) | 6 | 9 |

Prediction 1 held, with the margin as derived. Prediction 2 held: reversal survives in every history at 82% of the old reset count. The 30 s pushes gave the same numbers as 4 s again. The steady theory's per-history count is rougher here (exact in 9 of 24, was 21 of 24): more resets now sit near the bar, where transients decide.

So the floor can be set from the formula rather than by search: choose how much resting load the body must survive, and the genome follows. This is still the ring port only; on the real ball the resting load from its other receptors should replace 0.0466 in `mendel/safe_resistance.py`.
