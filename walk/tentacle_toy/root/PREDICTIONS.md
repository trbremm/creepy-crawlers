# Anchored root segment + rail: predictions written before running (2026-12-05 ~12:55)

Setup:
- Hand brain, redesigned muscles, one mouth at (0.75, 1.45).
- 30 games of 60 s per cell, on 8 and 16 segments.

The root:
- An anchored segment from a shoulder at (0, 2.2): it swings ±90° and telescopes 0–0.6 m.
- The tentacle hangs from its end and keeps its own root joint.
- It has no dynamics; the pivot's top speed is 0.6 m/s.
- Rule for where to stand: put the pivot 0.9 m above the current target, as close as the half-disc allows.

Arenas:
- A is today's: balls within reach of the fixed root.
- B is wide: x within ±2.5 m.
- The rail moves the shoulder along the ceiling at up to 0.6 m/s, within ±1.8 m.

Predictions:
1. In arena A, the anchored root eats at least 2× the fixed root, on both lengths.
2. With the anchored root, the segments do under half of the tip's movement (the "crane" effect): share < 50% on both lengths.
3. In arena B, root + rail eats at least 1.5× the root alone, on both lengths.

## Results (same day; 30 games of 60 s per cell, seeds 1–30, hand brain)

Balls eaten / caught, and the segments' share of the tip's movement:

| Arena | Root | Top speed | 8 segments | 16 segments |
|---|---|---|---|---|
| A | fixed | – | 414 / 644 | 157 / 311 |
| A | arm (preregistered) | 0.6 | 82 / 694, seg 84% | 87 / 584, seg 87% |
| A | arm | 0.2 | 195 / 704 | 150 / 477 |
| A | arm | 0.1 | 259 / 1059 | 185 / 582 |
| A | arm | 0.05 | 367 / 978 | 146 / 436 |
| B | fixed | – | 38 / 109 | 33 / 147 |
| B | arm (preregistered) | 0.6 | 48 / 495 | 27 / 214 |
| B | arm | 0.1 | 97 / 586 | 57 / 230 |
| B | rail (preregistered) | 0.6 | 70 / 663 | 51 / 420 |
| B | rail | 0.1 | 111 / 840 | 82 / 474 |

Predictions:
1. **Failed, the other way.** The anchored root ate less than the fixed root: 82 vs 414 and 87 vs 157. Slower roots recover most of the gap, but none clearly beats the fixed root.
2. **Failed.** The segments still do 84–99% of the tip's movement; there is no crane effect.
3. **Held on 16 segments (1.9×), narrowly missed on 8 (1.46×).**

Why: the moving root catches more but drops most of what it catches. In arena A, eaten per catch was 0.64 with the fixed root and 0.12 with the root at 0.6 m/s. The moving pivot knocks the ball out before the suckers set.

Post-hoc (not preregistered): "calm" holds the root still when the tip is within 0.35 m of the target, and for 0.8 s after a catch.
- Arena A, 0.6 m/s: 302 / 480 (8 segments) and 155 / 321 (16 segments). Still not above the fixed root.
- Arena B: calm did not help (rail 0.6: 49 and 90).

Reading:
- Once the mouth was moved, reach stopped being the bottleneck; holding on to the ball is.
- A moving base is a disturbance the hand controller doesn't know about: its damping uses joint velocities only.
- The root pays off only where balls are out of the fixed root's reach (arena B: about 3× the fixed root).
