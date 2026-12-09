## 2026-12-09 09:41 — Normalizer cell: design and predictions


Owner 12-09 09:41 "Do it", to my proposal (log 0923 and thread): a normalizer as the next school, so the port's unit arrow is kept by a
part instead of a calibration from outside (the sleep probe scaled the bearing eye by 1.17-1.52).

**School** (`fly/normcell.py`, mini school on the field port, stands on nothing but the port): cell [F(a), P, P]; output slice 1's whole
arrow = a / sqrt(|a|^2 + 0.05^2) one tick late (a unit arrow in a's direction, fading to 0 below |a| ~ 0.1). Inputs: random held / drifting
arrows, length 0-1.2. Averaged links, density 0.5-3x per batch after 300 steps at 1x, jitter .05; 3,000 steps; seeds 1-3. Bar: RMSE <= .08
at 1x-3x (as the loom cell). Also reported: mean output length for |a| > 0.2, median angle error.
**Board.** In the fly, each eye ring's arrow goes through its own normalizer copy before the board (one more port tick). Arms: shelf,
sleep-probed eye (EYECAL), normalizer (NORM=1); 3 seeds (normalizer seed k with eye seed k and adder seed k) x 1x, 2x, 3x x 10 worlds.

**Predictions.** (1) 2 of 3 seeds meet the bar at 1x-3x; ½x fails (RMSE > .15). (2) A unit arrow is the hard part of the job: tanh
points saturate, so the cell must learn a near-cosine pattern; output length 0.9-1.05 for |a| > 0.2. (3) In the fly, normalizer arms within
1 fruit of the sleep-probed eye at 1x-3x (23-25.7), and both well above the shelf (17.3-21.2). (4) The extra tick costs nothing visible.
