## 2026-12-13 02:30 — Toddler support adders: input scale as a temperature knob


Energy thread, biped job (coordinator 12-13 02:16: measure the toddler thread's boards, do not re-school what it owns). Their finding
(LOG 2026-12-12 22:04): shelf field adders fsum_L1H3_s* fail the toddler's balance sums because balance is a small difference of two
large opposing pulls; adder error grows with input size (.001-.015 below .1, .004-.094 above .3). Gains s3 + adder s3: 2-5/16 recovered
at ½x-3x (hand 16/16). Their fixes: sleep-probe offset (no), one adder per law (no), opposition-adder school (no), gains schooled with
adders in the loop (yes for the toddler, lost growth for s1).

Question: is this a temperature problem? The support feeds arrows x scale (Support.scale = 0.5) into the adders and divides back.
A smaller scale keeps the opposing pulls in the adder's quiet (linear) range but magnifies its resting bias and noise floor by 1/scale.
There should be an optimum, like the fly adders' heat optimum (LOG 2026-12-09 15:19). Nothing trained; growth_support.py not edited
(energy/toddler_scale.py sets the scale from outside).

Design: 1. offline, record the real (a, b) traffic of toddler episodes (g 0, shelf gains s1-s3, 4 seeds x 2 sides, exact adders), replay it
through each adder s1-s3 at ½x/1x/3x with scale .05-.5, error vs the exact sum (in output units). 2. live: growth_parts arms with the
scale that replay picks per adder (one number per part, chosen on recorded traffic of seeds 900000-900003; tested on fresh starts
900004-900011), gains s1-s3 at g 0/.5/1, densities ½x-3x.
Predictions: replay error is U-shaped in scale with a minimum near .1-.25 (inputs stay below .1); adder s3 at its optimum scale recovers
>= 14/16 with gains s3 at 1x-3x (from 3-5/16); ½x improves less (bias floor larger). If error is flat in scale, the cancellation loss is
not a range effect but a structural one (the adder squashes small differences at any scale) and the opposition school is the only route.

## Results (02:35-03:35)
Runs: JOB=record (gains s1-s3, g 0, starts 900000-900003 x 2 sides, exact sums: energy/results/toddler_traffic.npz, git-ignored size
permitting); JOB=replay MS=<m> (scales .05-4, results toddler_replay_m*.json, toddler_replay_hi_m*.json); JOB=live GAINS=k ADDER=j
SCALES=<S> (fresh starts 900004-900011 x 2 sides = 16 per cell, g 0/.5/1, m .5/1/2/3, kick x3; toddler_live_g<k>_a<j>_S<S>.json).

1. Replay (open loop, exact-sum traffic): adder error FALLS with scale all the way to 4 (no U): e.g. adder 3 at 1x, balance RMSE
   .120 (S .05), .015 (S .5), .009 (S 2), .008 (S 4). The traffic is small: median larger input arrow per law at S = 1 is .09-.12
   (balance) and .018-.021 (levelling), while the shelf adder was schooled on arrows of length 0-.5 (median .25). At S = .5 the balance
   inputs sit ~5x below the school's range and the levelling inputs ~25x below: the adders run COLD, inside their own resting error.
   Prediction (U-shaped, optimum .1-.25) was WRONG in direction: the support's 0.5 was already too small, not too large.
2. Live, recovered of 192 (16 starts x 3 stages x 4 densities); shelf toddler gains (growth_toddler_s*.json), shelf adders fsum_L1H3_s*:
| gains + adder | scale .5 (as on main) | scale 1 | 1.5 | 2 | rule (per law) |
|---|---|---|---|---|---|
| s1 + s1 | 168 | | | 187 | 186 (S 2.17 / 12.1) |
| s2 + s2 | 191 | | | 191 | 189 (S 2.54 / 12.6) |
| s3 + s3 | 79 | 144 | 178 | 186 | 181 (S 2.84 / 14.2) |
| s3 + s1 (worst cross) | 129 | | | 188 | 184 |
   Worst cells with the rule: toddler (g 0) at ½x-1x, 11-14/16 (s3 + s3: 13/11/14/15; was 3/2/3/3). Every g .5 and g 1 cell with the rule
   is 15-16/16 except s1 + s1 g 1 ½x (11/16; 12/16 at scale .5).
   The rule ("datasheet scale") uses no teacher and no outcome: per law, scale so the median larger input arrow of the recorded exact-sum
   traffic (starts 900000-900003, not the test starts) equals .25, the median arrow length of the adder's school (fly/sumcell.arrows_seq).
Reading: the toddler's balance did not fail because large opposing pulls swamp the adder (LOG 2026-12-12 22:04's reading) but because the
whole traffic was fed far below the range the adder was schooled on, where its resting error and lag dominate the small difference.
Matching the traffic to the part's own schooled range (a temperature/gain match at the port, no retraining) makes shelf gains + shelf
adders stand the toddler 181-191/192 on every seed, the growth carry included (the in-loop gain school lost growth for s1).
Not done: the toddler thread's own boards after PR 229 (sole sense) were not re-run with this rule; the rule assumes recorded exact-sum
traffic exists (a "sleep" pass over the creature's own traffic would supply it without exact sums: replay the part's output lengths).
Lead submitted to the pool.
