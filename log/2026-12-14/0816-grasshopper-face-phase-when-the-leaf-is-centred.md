## 2026-12-14 08:16 — Grasshopper face phase: when the leaf is centred, from shelf parts

<!-- Lookup for this title (python lookup.py <words> for more):
  lesson L45 A first leaf can keep three readings open with a later partner while any fixed pair serves only two. **Do:** declare when the partner is chosen and which events must preserve answers before rankin
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


Thread "Replace handwritten parts with trained ones" (claude:b88n99), after PR 405. The face phase in `hopper.py` turns the body toward
the eye's arrow (turn rate 3 x angle, the body glue, kept) and ends with a hand rule: |angle| < 0.06 rad for 10 physics steps in a row
(or a 200-step cap). That is a window test followed by a "held for 10" test.

**Lookup.** L13: one small cell makes one monotone kink, so the window |a| < .06 is two compare copies (a > -.06 and a < .06) with
an AND, as in RingClock. "Held for 10 in a row" becomes the mean of a 10-slice relay line fed by the AND's output, read by one compare
(mean > .8), as the event stretcher read a line front minus back. No training. The cap stays a named scaffold.

**Design** (`FACESTOP=parts`, peer.FaceGate, stepped every physics step): a' = .5 + angle; s1 = s(a', .44), s2 = s(.56, a');
w = s((s1 + s2 + 2) / 4, .75) (in the window); the line hears w; done = s((mean x + 1) / 2, .9) > 0.

**Predictions.** The face phase ends within 3 steps of the hand rule in most turns. The compare and relay lags add ~3-4 steps, which
cost nothing at 1x-3x: leaves within ±.3 of the hand rule (64 paired worlds, ring sway + line peer, range seeds 1 and 3). ½x is
noisier (the compare copy s1 is weak there). What would change my mind: faces ending off-centre (peer with |angle| > .1), which
would show as a range error rise.

### Results (64 paired worlds per row; baseline = ring sway + 54-slice peer line + hand face, pond_eval_sway_ringline54_*)

Command: `FACESTOP=parts SWAY=ring PEERSTOP=line RANGE='range_avg_ring_s{k}' ARMS=parts KS=$k MS=... WORLDS=64 TAG=_sway_face_k${k}_m.. python hopper/hopper.py eval`
(files `hopper/results/pond_eval_sway_face_k{1,3}_m{1_2,3_0.5}.json`).

| leaves, parts face − hand face | 1x | 2x | 3x | ½x |
|---|---|---|---|---|
| range seed 1 | **−1.61 ± .34** | +0.08 | +0.05 | −0.73 |
| range seed 3 | −0.08 | −0.03 | −0.28 | −1.34 |

- The gate centres the leaf as well as the hand rule at 1x-3x: |angle| at the end of the face median .02, 95th pct ≤ .04, none > .1
  (hand rule ends at the edge of its window, median .03). At ½x it fails: median |angle| .09-.18 (the compare copies are weak at ½x, as predicted).
- Prediction "within ±.3 leaves" held 5 of 6 rows at 1x-3x; it failed for range seed 1 at 1x: range bias −0.51 m (hand +.04),
  median |error| .57 vs .21, 28% of jumps off by more than 1 m. Already on the first jump of each pond (before worlds diverge): −0.48 vs +0.07.

### Diagnosis: it is the range cell, not the face (16 worlds, seed 1, 1x; `FACEHOLD=` env added for this, `pond_eval_fdiag_*.json`)

| face rule | leaves | range bias | median |error| | median end |angle| |
|---|---|---|---|---|
| hand, held 10 steps (default) | 154 | +0.08 | 0.20 | .030 |
| hand, held 25 steps | 122 | −0.33 | 0.40 | .010 |
| hand, held 45 steps | 133 | −0.13 | 0.27 | .005 |
| parts gate | 122 | −0.55 | 0.64 | .020 |

The HAND rule loses the same ~30 leaves when it merely holds the face longer and centres better. Range seed 1 (schooled on
scenes with a random still settle of 20-200 eye ticks and a random ±0.1 rad bearing) does best on exactly what the hand face
delivers: a leaf still drifting toward the centre at the window's edge. Binned by end |angle| the error has no clean trend
(−.16 / −.16 / −.29 / −.27 / +.12 m for .00/.005/.01/.02/.03 bins), so it is the eye's state at peer start (recent motion of
the scene), not the bearing. Range seed 3 does not care (−0.08 leaves).

**Reading.** ~ The face gate (two compare copies + a 10-slice relay line, no training) does the hand rule's job: it centres the
leaf at 1x-3x. The cost lands on a downstream reader that learned the hand rule's habits, the third time in this line (sine
shape PR 389, read phase PR 405, now the eye's settle state): L164 again. A reader must be schooled on the producer it will
live with. Next: school the range cell on scenes that begin with the gate's own face turn (pre-segment from FaceGate), or
re-verify with seed 3 only. Defaults stay hand (FACESTOP=hand); lead added to the pool item.
