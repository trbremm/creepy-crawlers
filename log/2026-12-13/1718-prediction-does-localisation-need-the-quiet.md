## 2026-12-13 17:18 — Prediction: does localisation need the quiet background

<!-- Lookup for this title (python lookup.py <words> for more):
  lesson L72 Choosing among near-equal options needs a summary that reaches every option: local inhibition kept several on (≥97% of 28,800 trials); a ring-wide mean picked a 2%-taller bump 1.00 on even rings a
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


Owner 17:11: `RESEARCH: does localisation need the quiet background? Evaluate how the lessons learned can improve our senses, transmission and memory`. Builds on [16:32](1632-between-worlds-superposition-localisation-and.md). Manager, coordinator and treasurer: one agent, sequential (no separate agents). Allocation: part 1 small and exhaustive (under 20 min); part 2 a measurement on real shelf parts with the same instrument, no retraining.

### Part 1: what carries localisation?

A worked identity first (by hand, to be checked by the code): complementing every cell, y = ¬s, turns s(t+1) = f(s_t) XOR s(t−1) into y(t+1) = f(¬y_t) XOR y(t−1). So rule f seen in complemented cells is rule g(a,b) = f(¬a,¬b): **AND is NOR in disguise**, and a∧¬b is ¬a∧b. Yet with the same uniform worlds AND localised and NOR scrambled. The only thing complementing does not map is the start: worlds began with an empty previous row (all 0), which under complement becomes a full one (all 1). So the "quiet background" may live in time (the previous row), not in the rule.

Predictions:
1. NOR started from a full previous row reproduces AND exactly (same reach, same number of difference patterns): an identity, so a check of the code.
2. AND started from a full previous row scrambles like NOR (reach grows to saturation).
3. AND started from a random previous row: between the two; I guess it scrambles (reach above 3 cells by t = 32 on ring 16).
4. Density of 1s in the current row (previous row empty): AND localises at low density and spreads at high density; the crossover near 1/2 (the uniform worlds sat in the localised regime with a few dense worlds spreading the worst case).
5. So the answer I expect: localisation needs a quiet background in the sense "the rule's resting state, in both the current and the previous row"; the rule's algebra (single-term product) is necessary but not sufficient.

### Part 2: the same instrument on real parts (prediction written before running)

The between-worlds test carries over to any board: run many input contexts, and in each a twin with one input nudged by δ at one tick; compare the output differences across contexts. **Context dependence** CD = mean distance of each context's difference from the average difference, over the mean difference size (0 = one shared difference in every world, superposition; large = each world its own). Also **gain** of 2δ over δ (2 for linear), **persistence** (difference left 4+ ticks later over its peak) and **spread** (output ports the nudge reaches). Calibration: a pure sum (CD 0) and a pure product a·b (CD large). Boards (built and run with `python -m volumes`, no torch): relay (transmission), fly (five field adders, senses), libbug scanhold (memory: holds a touch), libbug scanover (override: a choice).

Predictions: the fly adders and the relay sit in the superposition class (CD < 0.2 for small nudges), which is the GF(2) face of L98 (arrow cells cannot make a product): a part that shares one difference across worlds cannot multiply, because a product's difference depends on the other input. The hold is the localised class: the difference persists (persistence > 0.5) and stays on its port. The override is the closest to a meeting: CD > 0.5. If the adders show CD > 0.5, the class reading of L98 is wrong.
