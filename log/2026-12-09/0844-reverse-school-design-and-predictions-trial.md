## 2026-12-09 08:44 — Reverse school: design and predictions (trial school for the gear)


Owner, 08:25: "We need a school to train the bugs to understand the limitations on their bodies to not only rely on turning, reversing
should be a strategy to get out of tight corners, or make tight turns. No hand written rules unless to scaffold the training."
Code: `library/reverse.py` (new). Board: the long library bug that turns by bending (`library/bendsteer.py` ARM=joint, legs hear no
steer; LOG 2026-12-09 00:54), bugs A/B/C, 12 segments.

**The gear is an operation, not a part.** `compose.Brain`'s `reverse` (each leg mirrored front to back) is now switched tick by tick by
the sign of a gear signal. The bend board already handles both directions. Measured with a held steer of ±0.5, bug A, 12 segments, 8 s:
heading +4.74 / -5.36 rad forward and +2.16 / -1.78 rad backward: the same steer turns the head the same way in both gears. So a bug
that backs up while keeping its seek steer swings its head towards the target (a three-point turn) with no new steer rule. A second
output scales the steer while backing (k = 0 backs straight, 1 keeps the steer). The eyes stay at the head.

**Scenes** (one visible target, eaten within 1.5 m, 30 s; the walled scenes put the target beyond the logs, so the way out is back):
tight (open, target 2.5-4.5 m at 80-130°), wall (a log across the way 1-1.8 m ahead), pocket (a U crevice 2.8-3.6 m wide, nose in;
narrower than the head's turning circle 3.6-4.4 m at full steer), wedge (a V of logs, 40-80°, nose near the apex).
Premise check, bug A, 12 segments, 8 starts each (seeds 900000-7):

| arm | tight | wall | pocket | wedge |
|---|---|---|---|---|
| forward only (board today) | 8/8, 3.9 s | 6/8, 11.9 s | 0/8 | 0/8 |
| hand back-up rule, 3 s straight (scaffold, never shipped) | 8/8, 8.4 s | 8/8, 6.1 s | 0/8 | 2/8 |
| hand back-up rule, 5 s straight | 8/8, 8.4 s | 8/8, 9.1 s | 6/8, 14.5 s | 6/8, 18.9 s |

Forward only, the bug pushes its nose into the log and stays (pictures checked). Backing helps, but how long and whether to steer depends
on the scene, and the hand rule's triggers reverse needlessly in the open (3.9 -> 8.4 s). That is what is to be learned.

**The school: a trial school (no hand teacher).** The body tries. While a bug drives through a scene, every 1 s it is copied and each copy
tries one option for real: go on, or back up 2, 4 or 6 s, straight or steering, then walk forward; horizon 14 s. Cost = time to the
target (or 14 s + distance left / 2 m/s). Label: back up if the best back option beats going on by > 0.5 s; k from the best back option.
Round 0 driver: forward with random back-up bouts (0.5-4 s, about one per 3 s), only so both gears are visited. Round 1 (DAgger): the
trained cell drives 70% of episodes and is the continuation after each option (policy iteration).
**Gear cell:** `[F F P P F F]`, fields eyes (eL-eR, eL+eR), steer want (s, 0), feelers (fl-fr, max), body (turn rate/2, forward speed
smoothed 0.5 s / 2 m/s); outputs slice 2 (gear, sign) and 3 (k). Mirror pair with even outputs ((g(f)+g(mirror f))/2) so left and right
corners are one skill. Averaged links, density 1 for 1,000 steps then ½×-3× (curriculum, SCHOOLS.md), 3 seeds.
Senses are the body's own: is the nose touching, is it moving, how hard does it want to turn, how fast does it turn. That is its knowledge
of its own limits; the outcome of its own tries is the only teacher.

**Predictions.** (1) Labels: back-up better in most pocket and wedge states before escape, rare in tight (< 15%). (2) At least 2 of 3 seeds
learn the gear (held-out label accuracy >= 80% on states where the options differ by > 1 s). (3) In fresh scenes the cell bug eats at
least as many as the 5 s hand rule in pocket and wedge (>= 6/8) and stays within 1 s of forward-only in tight. (4) In the wood-pile arena
(fresh worlds), long bugs get stuck less than forward only. Risk: the gear flickers (re-decided every tick); the body's own speed sense
(negative while backing) should carry the decision, else stack the shelf hold part.
