## 2026-12-08 14:39 — General multiplier: results (twist + number-to-angle part)

Follows the design in LOG 14:29. `JOB=nangle python library/school.py` (6 seeds, not the 3 planned: three more were cheap; predictions are judged on seeds 1–3, and 4–6 are reported too) and `python library/multtest.py` → `library/results/multtest.json`.

**Number-to-angle part.** |cos(output angle) − b| RMSE: 0.031 / 0.043 / 0.054 (seeds 1–3), 0.031 / 0.043 / 0.040 (seeds 4–6).
**G1 failed narrowly: 2 of 3 under 0.05** (s3 at 0.054); 5 of 6 over all six.

**Product a·b** (a a slow line or a swing, b a slow line; 256 sequences × 400 ticks; a delayed one tick so it meets the angle part's answer):

| Multiplier | RMSE | where |a|, |b| > 0.8 |
|---|---|---|
| twist + nangle s1 … s6 | **0.019–0.033** | 0.034–0.057 |
| flat multiplier cell s1 / s2 / s3 (LOG 14:20) | 0.36 / 0.38 / 0.10 | 0.89 / 0.94 / 0.28 |

**G2 held:** every seed (also s3, which misses its own bar) multiplies within 0.033, 3 to 19 times better than the best flat cell; the corner
error is under 2× the overall error. The turn does not saturate. The only error is the part's map from b to an angle.

**Chain a·b·c** (two twists in a row, each turned by its own nangle part, all 25 pairs of the 5 ready seeds): RMSE 0.016–0.022 (median 0.020).
**G3 held** with a wide margin. Errors do not grow along the chain: a turn of a turn is a turn.

**Leg s2, swing × its gain number through twist + nangle** (gain computed by hand, as for the flat multiplier in LOG 13:20): turn 1.09–1.12 of the teacher, straight walking 0.99–1.01, 5 of 5 ready seeds. **G4 held.**
The leg-specific angle part of 14:20 gave the same (1.11 / 1.01). The general part does the leg's job once the gain is a number.

**Reading.** Multiplication made by shape: a twist join whose angle comes from a small trained map of one number. The map is easy to learn
(5 of 6 seeds within 0.05). The flat cell had to make the product from tanh units and could not (0 of 3). This is the same lesson as the seams in the addition loops:
let the shape do the operation and train only what the shape cannot know. The general part is on the shelf as `nangle_s*`.
Still hand-made: the gain rule g = 1 − 1.5 max(0, s) feeding it in the leg test.

**Next (not started).** Let a part make g from the steer and use nangle for the product (two parts instead of the leg-specific angle part);
a twisted-leg bug built that way; division (b near 0 makes the arrow point straight up and the product vanish; 1/b would need a stretch, not a turn).
