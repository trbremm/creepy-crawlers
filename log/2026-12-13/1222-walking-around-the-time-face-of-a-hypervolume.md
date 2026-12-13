## 2026-12-13 12:22 — Walking around the time face of a hypervolume


Owner asks for curiosity about time as a dimension of hypervolumes and topological operations, using theoretical physics to try different spaces. Assignment #37 time-gluing. Manager also coordinating. Is a change in paths that close just a change of coordinates?

Before running, the blind physics adviser predicted 6 versus 1 two-step returns on and off the mirror on a 3³ torus, with a translated mirror moving the pattern. The project adviser expected two-lap cancellation and flagged the even lattice where mirrors through sites and through bonds differ. See PARTS.md half turn and ring close, and the missed readout in the Dec 11 23:18 ring trial. We exchanged these objections. Use the even case to challenge both readings. Treasurer allocated one exact enumeration and a frame control. Replace the odd cube with 6³ and compare adjacent durations in the same enumeration to expose a blind detector. Keep that pairing if it resolves a tie.

Prediction. Three nearest-neighbour steps exchange checkerboard colours. Straight and site reflection should both give zero closed paths despite different endpoints. A mirror through bonds should allow closure. At two steps expect 6/36 straight, 6 or 1 for the site mirror, zero for bonds. Compare full endpoint counts under simultaneous one-site translation of source, mirror and detector, side reversal, and after two laps with no intermediate filtering. Any disagreement after the corresponding transformation or failure to restore the straight two-lap field rejects pure symmetry transport. Stop there. Isolated geometric probe, no learning.

## What closed

Run `python volumes/time_gluing.py` from the root (Python 3.13.5, NumPy 2.5.4). [Probe](../../volumes/time_gluing.py) and [raw replay](../../volumes/results/time_gluing_6.txt). Exact integer counts, no seeds. Each time edge advances one tick and one spatial neighbour. At the wrap apply the spatial map to the endpoint. A lap counts paths winding once around this discrete time coordinate.

| Steps | Straight | Site mirror x → −x | Bond mirror x → 1−x |
|---|---|---|---|
| 3, out of 216 | 0 | 0 | 15, 15, 2 |
| 2, out of 36 | 6 | 6, 1, 1 | 0 |

Counts by launch x repeat every three sites for every y,z. At three steps the site mirror changed 144/216 endpoint distributions despite identical silence at every launch detector. Launch (1,0,0) and watch (2,0,0) instead. Straight gives 15 paths and the site mirror gives 2. Translating all coordinates by one changes mirror offset a to a+2 mod 6, so cannot exchange even and odd offsets. In the checkerboard variable (−1)^(x+y+z) the whole question of forbidden returns reduces to multiplying by (−1)^(steps+a) for a mirror. A positive sign only permits closure. It cannot tell 15 from 2.

All 216 × 216 entries matched under the predicted coordinate changes and after two laps for both mirrors at each duration. Straight two-lap returns were 1866/46656 and 90/1296 respectively. A separate direct enumeration of signed step strings checked the saved one- and two-lap return counts. Both advisers agree on detector blindness and the limit to symmetric transport. This is a lattice effect. No evidence for learned memory, physical time travel or a distinction between continuum topologies.

Decision: stop. The Treasurer wanted a frame control over a repeat of known seam parity. It worked, and pairing adjacent durations also resolved an otherwise exact tie. Retain the paired read for this probe. About three minutes elapsed including two advisers and Treasurer, seconds of CPU work, aggregate token use unavailable. No workflow batches or credit. Outstanding mechanism balances 2,614,784 cached, 38,057 uncached and 12,612 output tokens, none cleared.

Next curiosity: what if the two mirrors have different centres? Their product translates the pulse. Could a pair of individually reversible joins route a signal to a neighbour while the local dynamics stay unbiased?
