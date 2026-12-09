## 2026-12-09 17:24 — Habituation taught by consequences: results


Follows the design entry of 16:58 (today). `neurons/habit_world.py`; cross test `python neurons/habit_world.py cross` -> `neurons/results/world_cross.json`.

**Round 1 (CB 1 = CS): failed, 4/4.** TWIG 30 seeds 1-3 and TWIG 300 seed 1 all learned to silence the startle (first startle 0.18-0.20,
bitten 100%, cost 0.127-0.129 = never-startle). Predators are 13% of touches, so with equal prices never-startle is near the optimum and the
school found that corner, with a negative listener term (c -0.9) depressing every link. Predicted failure mode #1 (switch off) came true.
**Round 2 (CB 6, the price where always and never cost about the same):**
- recovery 1/lam: TWIG 30 -> 18.9, 20.5, 18.3 ticks; TWIG 300 -> 60.2, 72.5, 58.1 ticks. Prediction (2) met, nobody wrote the numbers.
- rules: eta .20-.25, a -1.7..-2.4, b -1.8..-2.6, c +0.09..+0.15 (positive now).
- cross test, cost per touch at N 16 1x (3 seeds): short world: own rule .279-.287, long-world rule .324-.357, hand-curve rule .394-.420,
  never .651-.760, always .873-.892, frozen part .761-.811. Long world: own .155-.178, short-world rule .204-.236, hand .258-.281,
  never .723-.779, always .870-.880. ½x: own rule .278-.290 and .163-.177. Prediction (3) met (hand rule in between).
- prices (TWIG 30, seed 1): CB 3 / 6 / 12 -> missed predators at home 56% / 14-16% / 9%, first startle .45 / .55-.56 / .65. Prediction (4)
  met (higher price, less habituation).
**Not predicted:** positive listener term; after habituation a new kind or place startles 1.1-1.5x the first touch (rung-2 probe), a
sensitisation-like effect. The rung-2 probe now "fails" for the long-twig rules on recovery (rest 80 ticks gives .23-.48): correct for that
world, not a flaw.
**Caveat:** the prices are still hand-chosen; the curve is not. Shelf: `library/parts/habit_world_t{30,300}_cb6_s1..3`. Toy: Rule buttons in
docs/habit/ (check.js: all rules match Python to 1.4e-6). Message to the reverse thread with the entry point (it reuses the habit parts).
