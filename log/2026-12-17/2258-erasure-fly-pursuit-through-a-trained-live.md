## 2026-12-17 22:58 — Erasure fly pursuit through a trained live colony

Assignment #21 at 6f78a480. Prediction before fitting. Lookup L18 suggests keeping
the hand gains fixed, L54 and Oppenheimer 2224 caution against calling a rhythm
handoff a decision to pursue. Reuse 2110 HighLife's validated three colony
genomes and live interpreter with a new continuous input and trained reader.
Expect hunger and strength to control the output independently of flow and side.
Default seed 11, controls 29 and 47. A false strong pursuit while fed, a lost
arena bar on fresh seed 170447 or a surviving capture after a zero drive cut
would reject replacement. Keep the existing browser sensor and cadence frozen.

Result. From repository root run python fly/rhythm_handoff/pursuit/train.py
to regenerate with NumPy and Node, node fly/rhythm_handoff/pursuit/fixed.cjs
for isolated inputs, python fly/rhythm_handoff/pursuit/run.py for all live
arms, then repeat run.py restart in a fresh process. The official evaluator
is imported from a temporary packet with its functions exposed. Fixed
b1 bearing, tied detector 1 and s1 cadence match the browser. Seed 170447
makes six fresh scenes and their mirrors, including three body seeds.
This was a predeclared engineering comparison, not a blind worker round.

Three validated genomes grow 32 sites with delayed contacts. Reuse 2110's
live volume interpreter. The nine input channels alternate hunger and cue
length. Per decision, inject once, run twelve pulses and read the complete
384-state history with a trained linear reader and sigmoid. Train offline
on 294 labelled hunger/strength pairs per colony. The original predicate
supplies training labels only. The margin target of 0.5 was not reached
in 5000 iterations (minimums 0.140, 0.423, 0.019) but all three training
sets were classified correctly. No cached responses or hive calls in flight.
Use pilot.cjs for colony 11. Compare seed29.cjs and seed47.cjs.

Colony 11 and the original each passed all 12 fixed food and reject cases.
Visual captures 12/12, rejection 12/12, sated 12/12 and safe 36/36 in
each of the three colony arms and the hand pilot. Colony 11 capture
times equalled the hand pilot and maximum drift differed by <4e-16 m.
Open cadence lost all 12 rejections. Cutting the learned pursuit output
lost all 12 captures with rejection, satiety and safety intact. Restart
reproduced the first visual food, reject and sated flight metrics exactly.

Isolated mirror and flow probes left urge unchanged. At 0.0001 spacing
from 0 to 1.4142 all 14,143 sated decisions per colony stayed below half.
For hunger, using half only to score, seed 11 disagreed with the old gate
at 0.1001 through 0.1007. Seeds 29 and 47 missed 69 and 9 cases. Seed 29
also had weak-cue false positives. Cutting between groups cost seed 11
13,142 hungry errors and 1,531 sated errors on this grid. See fixed.json.

Scope. Only the decision was replaced. Fixed gains, cue length, hover
bias memory, steering, altitude and clamping remain supplied. The urge
interpolates pursuit and damping, with complementary gain on bias updates.
Thus intermediate values can differ from either old branch. Training is
offline. The old pilot stays available for independent comparisons.
