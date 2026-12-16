# How long does a dent last?

The plastic seams of [frankenbolt-seams](../frankenbolt-seams/README.md) and [frankenbolt-resistance](../frankenbolt-resistance/README.md) written as a dynamical system, with each prediction checked against the shipped worker. Toy: [docs/frankenbolt/dents.html](../docs/frankenbolt/dents.html). Numbers and reasoning: [log entry](../log/2026-12-16/2128-dent-memory-in-plastic-seams-what-the-math.md), predictions written first in [21:21](../log/2026-12-16/2121-dent-memory-in-plastic-seams-predictions.md).

[Free rolling after inheritance](../log/2026-12-16/2250-seam-inheritance.md) · [Trial records](inheritance/trials.json). Passing only the spring signs through Mendel kept newborns near their donors for 15 s in the twin. Individual turns could differ.

**The law.** In steady state a seam's load is its own familiarity minus a weighted mean of its neighbours', L_k = d_k (f_k − f̄_k), with d_k between 0.30 and 0.47. The sign only decides which motion habituates the bond. Each seam is a latch on that contrast at ±0.10.

| Question | Answer | Evidence |
|---|---|---|
| How long does a dent last? | Forever in silence: all familiarity fades at one rate (3 s), so the contrast shrinks without changing sign | 0 flips in 10 min, 8 directions × 3 births, both genomes |
| Resistance genome in silence | Safe while the resting load stays under L_c = 0.0474 (closed form); it sits at 0.0467 | lowest resistance seen 0.0472 |
| What reverses one? | A push across it, not back along it | across: resets 24/24; same direction 0/12; straight back 1-4 seams on 3 of 4 axes; theory right on "any or none" 279/288 |
| How many memories? | 107 bits stored, one direction read (the motor heading), about one push deep | 360 pushes → 171 maps, 158 headings, heading = push + 179.5°; an earlier push is 0.06 above chance one push later (3 lives) |

Births differ by 10⁻⁶ and gave identical seams, so counts are of histories, repeated three times.

## Can another brain read the same signs?

[Transfer replay](../log/2026-12-16/2239-heading-transfer.md) connects the latch to the [newborn heading law](../frankenbolt-heading/README.md). On one simulated body, copying the signs reproduced the quiet command within 1.29° across 24 pushes. Swapping the motor part's activity revealed a smaller history effect at the next tick. Run `python frankenbolt-dents/transfer.py` from the root.

## Files

- `theory.py`: the linear model, contrast matrix, steady latch cascade (`write_map`), bounds. `python frankenbolt-dents/theory.py`.
- `trace.mjs`, `sim.py`: the shipped worker (`volumes/seams.mjs`, `volumes/resistance.mjs`, `volumes/curious.mjs` and the two bit rings) stepped with full internal state.
- `tests.py`: `silence`, `lines`, `resistance`, `fixed`, `capacity`, `sequence`; `summarize.py` writes `summary.json`.
- `export_toy.py`, `check_toy.mjs`: the toy's engine copies and their exact replay against `volumes/seams.mjs`.
