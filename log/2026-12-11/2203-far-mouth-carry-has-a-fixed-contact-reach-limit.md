## 2026-12-11 22:03 — Far-mouth carry has a fixed-contact reach limit

[Prediction and protocol](2202-prediction-for-far-mouth-grip-reachability.md). The earlier live trials held contact for 302 consecutive ticks and delivered 0/24 for each of two carry controllers. This analysis uses their one frozen reach/bend setup, eight contact bearings and three starting sections; it adds no new simulated trials or trained seeds.

Run `node walk/tentacle_toy/multi/grip_reach_bound.mjs walk/results/tentacle_grip_reach_bound_20261211.json`. It reads the section radii and the previous 48 controller trials. The 1.6 m arm has 0.1 m links, the sphere radius is 0.05 m, and delivery requires its centre within 0.25 m of the mouth. The far mouth is 1.689 m from the fixed base. The bound gives each link arbitrary orientation, allows contact anywhere on the capsule including its distal cap, and ignores joint limits and obstacles. If the sphere remains in contact with a given section, its centre cannot get farther from the root than the sum of those link lengths and both radii.

| Original section | Maximum root-to-sphere distance | Minimum possible far-mouth distance | Delivery radius |
|---|---:|---:|---:|
| 8 | 0.983 m | 0.706 m | 0.250 m |
| 9 | 1.081 m | 0.608 m | 0.250 m |
| 10 | 1.179 m | 0.510 m | 0.250 m |

All three far-mouth sites are excluded even by this generous bound. The near mouth is 1.155 m from the root; its lower bounds are 0.172, 0.074 and 0 m, so this test does not exclude it. The prediction held. This is a necessary geometric condition, not a demonstration that the nearer poses are reachable. The prior logs establish continuous contact with the arm, not continuous contact with the original section. Adhesion and soft contacts may also permit small surface separations; the excluded margins are 0.260–0.456 m.

Decision: do not infer a better carry law from the far-mouth failure alone. Next record the contacted section through the live carry and compare a distal contact transfer or regrasp with unchanged carry on matched starts, while scoring lost contact and delivery. A transfer that occurs without delivery would move the investigation back to feasible pose and motor control. [Raw calculation](../../walk/results/tentacle_grip_reach_bound_20261211.json).

