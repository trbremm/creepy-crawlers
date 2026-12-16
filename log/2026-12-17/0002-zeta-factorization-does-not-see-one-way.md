## 2026-12-17 00:02 — Zeta factorization does not see one-way information

<!-- Lookup for this title (python lookup.py <words> for more):
  lesson L236 Being at the edge did not keep information: in a quiet/loud world one steady gain beat 12 harmonic and homeostatic gain schemes at 1k-16k points; moving moiré removed the switch dip but each band
  reflex L208 (you changed pandora/chorus_zeta.py) A walking toddler bypassed its intended brain. **Do:** swap the hive choice, cut communication in the developed genome and disconnect the field. Check delivered motor forces and po
  reflex L230 (you changed pandora/routes.py) Adding one Pandora route meant editing two 70-name lists and an anatomy row, and agents filed experiments under the wrong body to get through. **Do:** add a route as one line in `p
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


Owner 2026-12-17 00:00: "What about the zeta function and factorability?" Round 3 of the chorus line (rounds 1-2: [2233](../2026-12-16/2233-prediction-overlapping-harmonics-against.md), [2325](../2026-12-16/2325-overlapping-harmonics-do-not-hold-a-volume-at.md)), where zeta at 1 as a single number ranked nothing (Spearman -0.11 over 867 runs). Lookup: L236 (mine, zeta at 1 does not rank), [zeta.md line](../../zeta/) earlier negative results, L230 (routes live in pandora/routes.py: used).

## Design, before the full run

A chorus volume of 600 points is split by the plane x = 0.5. Each half hears its own independent bit stream at the same loudness. 1/zeta(z) = det(I - zJ) is an Euler product over the volume's prime loops, so if the halves shared no loop the whole zeta would be the product of the halves'. The defect `log|det(I-J)| - log|det(I-J_A)| - log|det(I-J_B)|` is the crossing loops' contribution, and `tr(J^n) - tr(J_A^n) - tr(J_B^n)` counts crossing closed walks of each length.

Arms (links zeroed, geometry and points kept): `across f` cuts a fraction of crossing links both ways; `oneway f` cuts only the crossing links that carry B into A, so no loop can cross while every A-to-B path stays; `random f` cuts the same number anywhere. `oneway 1.0` and `random 0.5` cut about the same number of links. Readers are fitted afterwards on one half's points and score the other half's bits over 12 delays, on a fresh stream.

Prediction: the defect falls to exactly 0 under `oneway 1.0` (no crossing cycles), and **cross-talk does not follow it**: B keeps knowing A's bits. If so, zeta's factorization is a statement about mutual coupling only, blind to one-way flow. Control: `random` at matched counts keeps a nonzero defect and keeps both cross-talks.

## Pilot (seed 1, 600 points, 6,000 ticks, one run per setting)

| Cut | links cut of 517 | defect | A knows b | B knows a |
|---|---:|---:|---:|---:|
| none | 0 | +0.952 | 7.13 | 7.00 |
| across .5 | 284 | +0.702 | 6.61 | 5.45 |
| across .75 | 406 | +0.003 | 5.17 | 5.16 |
| across 1.0 | 517 | 0 | 0.00 | 0.00 |
| oneway .5 | 141 | +0.830 | 6.42 | 7.06 |
| oneway 1.0 | 258 | **0** (every crossing walk 0) | **0.00** | **7.04** |
| random .5 | 258 | +1.051 | — | — |

The pilot already shows it: with every crossing loop gone, the two halves are exactly factorable in zeta, and one of them still knows everything about the other's input (7.04 against 7.00 uncut). `across .75` is the same point made softly: the defect is already 0.003 while 5.2 of cross-talk remains, carried by crossing paths that never come back.

Full run with 3 seeds next: `python -m pandora grow "What about the zeta function and factorability?" --body Frankenbolt --test chorus_zeta --out chorus-zeta`.
