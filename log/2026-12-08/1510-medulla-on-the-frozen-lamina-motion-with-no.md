## 2026-12-08 15:10 — Medulla on the frozen lamina: motion with no hand-made input in 2 of 3, weaker than the hand high-pass; an untrained lamina gives nothing


Follows the lamina results / medulla design entry. `LAM=trained|random SEED=1..3 [LSEED] python vision/medulla.py` (3,000 steps,
about 20 minutes each, 7 runs on 4 cores). Raw: `vision/results/medulla_*.json`, `lamina_s4.json`.

**Lamina seed 4** (run to check seed 1's failure): learns like seeds 2 and 3 (motion correlation 0.98 at N = 6, 12, 32; flicker 0.97).
So the lamina learns in 3 of 4 seeds; seed 1 is the one bad start.

**Medulla (wide-field motion, mean of the medulla columns).**

| arm | medulla seed (lamina seed) | N = 12 mixed: sign / slow / corr / RMSE | N = 6: sign / corr | N = 32: sign / corr | bar (unseen), N = 12 |
|---|---|---|---|---|---|
| trained lamina | 1 (2) | **0.88** / 0.63 / 0.83 / 0.39 | 0.86 / 0.75 | 0.82 / 0.72 | 0.90 |
| | 2 (3) | chance (constant) | | | |
| | 3 (2) | **0.88** / 0.65 / 0.76 / 0.39 | 0.85 / 0.67 | 0.80 / 0.62 | 0.88 |
| untrained lamina | 1-3 | chance in 2; 0.63 / r 0.18 in seed 3 | | | |
| *motion v2 (one ring + hand high-pass)* | *1-3* | *0.96-0.97 / 0.71-0.78 / 0.91-0.92 / 0.24-0.25* | | | |

**Predictions.** Q1 half: 2 of 3 learn, but sign 0.88 is 0.08-0.09 below motion v2 (predicted within 0.05), and correlation 0.76-0.83
against 0.91. Q2 held: the untrained lamina gives nothing usable (0 of 3; best 0.63). Q3 just missed: 0.80-0.86 from 6 to 32 units
(within 0.08 of N = 12, predicted 0.07).

**Reading.**
1. **A two-layer stack learns motion with no hand-made input**: the lamina school replaces the hand high-pass, and the medulla, hearing
   only the lamina through distance, learns the direction of motion (88%, an unseen bar 88-90%), at every eye size.
2. **The trained lamina is what makes it possible**: the same medulla over an untrained lamina learns nothing. Stacking schooled layers is
   the point of the insect design, and it shows here.
3. **It is weaker than the hand version** (sign 0.88 against 0.96; RMSE 0.39 against 0.25). The medulla only hears the lamina's points
   at distance; the hand version put the change straight into every point. Medulla seed 2 learned nothing on lamina 3 (a bad start or a
   bad pairing; not separated yet).

**Next (plan revision 2):** step 3, the chiasm test for bearing; or first a third layer or a longer medulla training to close the gap.
