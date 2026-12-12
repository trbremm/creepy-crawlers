## 2026-12-11 09:36 — Axial twist muscles pass the angle school with shelf adders

Ran `node walk/tentacle_toy/multi/twist_school.mjs`. Reused the fly runtime's frozen 1x shelf arrow adders (s1-s3) to combine angle error and angular speed. Scored 18 candidate pairs of input gains on 12 training scenes per shelf seed. Tested on the same 48 fresh scenes per seed, with larger bends and loads, varied start angle and velocity, and independent target angles. At 0.5 s, a constant axial disturbance of up to 0.035 N m was applied in loaded scenes. The target arrow is directly supplied to the sensor bridge, which reads it in the current body frame.

| Controller | Seed 1 | Seed 2 | Seed 3 |
|---|---:|---:|---:|
| Frozen shelf adder + fitted gains | 48/48 | 48/48 | 48/48 |
| Exact sum, same gains | 48/48 | 48/48 | 48/48 |
| Frozen shelf adder, unsigned angle, same gains | 31/48 | 15/48 | 31/48 |
| Equal muscle commands | 0/48 | 0/48 | 0/48 |

The signed shelf control met the pre-run bar (within 15 degrees for the final 0.3 s of a 2 s trial). The median of each trial's worst error in that window was 2.48, 2.45 and 2.59 degrees across the three shelf seeds. The unsigned arm is an input ablation with gains held fixed. This is a rigid-section mechanical bench with an ideal bearing, not a prey-contact, feeding, or deformable-shear result.

[School and physics](../../walk/tentacle_toy/multi/twist_school.mjs) · [Held-out scores and sample traces](../../walk/results/tentacle_twist_20261211T083600915Z.json)
