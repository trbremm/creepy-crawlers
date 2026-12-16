## 2026-12-16 22:35 — Why Aster's seams forget in silence: a delayed loop turns rest into a clock

<!-- Lookup for this title (python lookup.py <words> for more):
  reflex L208 (you changed pandora/material_law.py) A walking toddler bypassed its intended brain. **Do:** swap the hive choice, cut communication in the developed genome and disconnect the field. Check delivered motor forces and po
  reflex L201 (you changed mendel/material_law.py) Two silent gratings agreed under all 13 single edits but split under 14 of 90 paired edits. **Do:** change repeat and opening together before collapsing two recipes that agree on s
  reflex L220 (you changed mendel/material_law.py) A still T1 newborn heads along the sum of its spring arrows, each read low-numbered to high-numbered point; the sum's size is its urge (under ~0.12 it never moves). **Do:** predict
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


Follows LOG 2026-12-16 22:27 (one material law). There, predictions 2 and 4 failed: Aster kept turning seams in connected silence (6,530 to 11,760 flips in 10 minutes, 8 pushes).

## Diagnosis (done before the predictions below; `/tmp` scripts, one push at 90 deg, 60 s silence)

- Cutting Aster's own strain (`silent`, `short`, `disconnected`): 1,135 flips, the same. Aster's fast and slow residuals are 0 at the end. Aster's two faces are not the cause.
- The same protocol, one layer at a time: resistance 0, critical_stream 0, effort 0, **hypercloud 1,135**, aster 1,135. The layer that forgets is the hypercloud's delayed restoring force.
- Newborn in silence, no push: 165 flips in 30 s, 39 springs turning; bends swing 1.22 peak to peak with period 1.0 s; load swings 0.072. With `bypass` (cloud force off): 0 flips, swing 0.
- So rest is not rest in this tissue. It is a clock.

## Law (added to mendel/material_law.py)

Bend relaxes at a = 1/recovery = 2.38/s. The cloud pushes it back by k x(t - lag), k = restoring * 3 sech^2(3(b-1)) * m/(0.25+m) / recovery, m = the cloud's mass around the spring (1.3 to 5.4). Linear delay equation x' = -a x - k x(t-lag): stable at every lag when k < a; otherwise stable only while lag < tau_c = arccos(-a/k) / sqrt(k^2 - a^2).
For Aster's genome k/a = 6.0 to 6.9 (mean 6.6), tau_c = 0.11 s, lag 0.32 to 0.84 s: unstable, as seen.

## Predictions (restoring sweep, same genome otherwise, Pandora route `python -m pandora.material_law --cloud OUT`)

1. restoring <= 0.30 (k < a for every spring): no swing, 0 flips in 60 s of silence, newborn and after a push.
2. restoring >= 1.2: swing and flips, in both.
3. The edge sits between 0.36 (k = a) and 1.0 (tau_c = lag 0.32); I expect it near 0.7 to 1.0.
4. Where it swings, the period is longer than the linear onset 2 pi / sqrt(k^2 - a^2) because tanh saturates.
5. With restoring below the edge, Aster's own self-drive (buzz/lock) should survive and silence should keep dents: 0 flips after the push stops.

What would change my mind: flips at 0.3 (then another loop is unstable), or no swing at 2.4 with a short lag.

## Results (`python -m pandora.material_law --cloud frankenbolt-material`, then `--quiet`; one genome, births identical, so counts are histories)

Restoring sweep: newborn 30 s stepped silence then 5 min; pushes at 90 and 270 deg answered 4 s, then 30 s stepped and 60 s more silence (`frankenbolt-material/cloud.json`).

| restoring | law: lag < tau_c? | newborn bend swing | newborn flips in 5 min | after a push: first 30 s / next 60 s |
|---|---|---|---|---|
| 0.2-0.8 | stable | 2e-8 to 3e-8 | 0 | 0-2 / 0 |
| 1.0 | edge (tau_c 0.316 vs lag 0.32) | 4e-8 (period 0.97 s) | 0 | 1-2 / 0 |
| 1.3 | unstable | 4e-5, growing | 0 | 1-2 / 0 |
| 1.6 | unstable | 0.097 | 0 | 4-5 / 0 |
| 1.9 | unstable | 0.59 | 0 | 7-29 / 0 |
| 2.4 (Aster) | unstable | 1.22 | 7,396 | 470-496 / 1,029-1,482 |

Erasing edge (newborn, 40 s stepped, second half; `cloud.json` edge):

| restoring | bend swing | uneven part | load swing | peak load | lowest bar | flips |
|---|---|---|---|---|---|---|
| 1.6 | 0.071 | 0.020 | 0.0007 | 0.015 | 0.041 | 0 |
| 1.9 | 0.61 | 0.36 | 0.016 | 0.039 | 0.041 | 0 |
| 2.1 | 0.91 | 0.71 | 0.041 | 0.069 | 0.041 | 29 |
| 2.25 | 1.11 | 0.96 | 0.063 | 0.072 | 0.041 | 136 |
| 2.4 | 1.30 | 1.23 | 0.089 | 0.094 | 0.041 | 331 |

Aster with the loop at 0.8 (`frankenbolt-material/quiet.json`): 10 min of silence after answered pushes, 0-2 flips per push (8 pushes, 5 total, all at the start), closest margin 0.0005, heading drift 0.6-4 deg. Unanswered push at .05 for 10 s: buzz springs turning >= 3 times 22-48 of 39-55; "locked" springs that turned at least once 12-18 of 46-61; drive vs turns r = 0.77-0.89; **0 flips from 15 to 60 s after the push in 8 of 8** (was 585-1,325 at 2.4).

## Against the predictions

1. restoring <= 0.30: 0 flips, no swing. **Held** (also 0.45-0.8).
2. restoring >= 1.2 swings and flips. **Half wrong.** It swings from 1.3 up, but it does not forget until between 1.9 and 2.1.
3. Edge near 0.7-1.0. **Close for the clock:** the law puts it at 1.0 (tau_c = lag), the live loop starts between 1.0 and 1.3. My guess was too low by a little.
4. Period longer than the linear onset. **Held:** 0.93-1.19 s against 0.40 s at 2.4 (tanh saturation).
5. Below the edge Aster keeps dents and its after-push flips stop. **Held** for silence (0 late flips 8/8). **Not** for "locked" springs: 12-18 still turn. The own-term picture misses the neighbours' terms, which do depend on the signs.

## What it says

There are two edges, not one. The first is the clock: a delayed push-back that is stronger than relaxation and slower than tau_c turns rest into a ~1 s rhythm in every bend. The second is forgetting: the seams read only the contrast between a spring and its neighbours, so a rhythm that moves every bend together loads nothing (1.6: bend swing 0.071, load swing 0.0007). Only the uneven part of the swing writes. Dents last while the peak load stays under the bar (1.9: 0.039 under 0.041, 0 flips). Past that, the clock erases: Aster's shipped 2.4 sits there, with a load swing of 0.089 against a bar of 0.041.

So the one law grows one term: silence keeps a dent when resting load + the clock's uneven load swing stays under the bar, and the clock is absent when lag < tau_c. Heading, dents, Aster's buzz/lock and the forgetting rhythm all come from the same linear tissue plus one delayed loop.

Next: predict the uneven swing from the law (where saturation breaks the symmetry) instead of measuring it; and ask whether a clock below the erasing edge is useful (a heartbeat that does not erase memory).

## Pandora friction (directive: use Pandora, report friction)

- A new Pandora module fails `pandora.test_anatomy` until it is listed by hand in `pandora/anatomy.py` (one long line of file names). Nothing at write time says so; CI found it. A `python -m pandora anatomy --add FILE GROUP` helper, or the test's message naming the line to edit, would save the round trip.
- The seam worker (`pandora.seam_births.worker`) is the only door to Aster's live stack, and it needs a fresh start (`saved=None`) because a state without `aster` throws. Cuts are untyped `**kwargs`: a misspelt cut silently does nothing. A list of cuts per core would help.
