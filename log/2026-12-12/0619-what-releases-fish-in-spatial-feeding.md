## 2026-12-12 06:19 — What releases fish in spatial Feeding

[Prediction](0613-prediction-feeding-fish-grip.md) · [Probe](../../walk/tentacle_toy/fish/feeding_grip.mjs)

Run from the repository root with Node 22.

```powershell
node walk/tentacle_toy/fish/feeding_grip.mjs 45 all all > feeding-grip.json
```

The probe uses the page's `build`, `spawn`, `makeHoles`, fish kit and shipped MuJoCo WASM, following the existing headless spatial bench. It substitutes seeds 11, 29 and 47 for startup randomness and compares the default four arms with the one-arm setting. Replaying the unmodified page functions checks that the measurement hooks preserve joint positions, velocities, actuator commands and game outcomes across every control tick. The display and animation clock are outside this run.

A catch starts when the controller assigns `held`. A secure grip requires five consecutive solved fish-contact samples on the same section with positive adhesion actuator output. This records a supported patch for about 100 ms. The output is the section's actuator output, which can be shared across its contacts. The contact flag, solver readings and game outcomes are observer labels. The actual inputs are the drum-skin field and decoded section and side, the per-section contact input into the bend cell, and the signed load and charge of the buffered depth reflex. The drum skin's reference side is the game's projected side in the x–z plane. The replay checks section and side at pickup independently of delivery.

The drum returned a field at 19 of 32 pickups. Among those 19, its decoded section was within one of the contact section at 13 pickups and its side agreed with the projection at 12. The other 13 fell back to the game's contact section and projected side. In the baseline portions of the seven matched cases, the bend cell's local pressure was positive on a prey-contact section in all 1,464 samples with fish contact and no carrier arm-to-arm contact. The sampled section's depth-reflex load and signed load were zero on all 1,464. The code only routes arm-to-arm contact into that depth reflex. The pressure can therefore report the fish without a depth-reflex pulse, while its source can be ambiguous when several surfaces touch the arm.

The paired runs select the first secure slip, first slip before secure contact and first secure timeout in each seed and arm count, where present. They repeat the trajectory to the same physics state before zeroing only the selected fish's swim force. The passive fish keeps its collision capsule, mass, fluid drag, pose and momentum. For secure grips, compare ordinary feedback with the baseline actuator commands and adaptive root gains replayed up to the baseline release. Score the fixed replay at that common deadline. The passive-at-pickup control applies only to first touches that failed to become secure under baseline conditions. Each replay ends its observation at the selected attempt's first release or delivery, independent of any later recatch.

| Live board, three 45-second games each | Catch assignments | Secure | Delivered | Carry timeout | Slip | Still in progress |
|---|---:|---:|---:|---:|---:|---:|
| Four arms, shipped defaults | 20 | 19 | 4 | 12 | 1 | 3 |
| One arm | 12 | 11 | 2 | 6 | 1 | 3 |

The prediction missed. In all 18 timeouts the last physics sample still had fish contact and the release decision had zero missing-contact ticks. The controller gives up after about six seconds carrying. The two slips each occurred after the same contact gap with or without fish thrust. The four-arm slip came from seed 29 and never reached five consecutive adhesion samples. The one-arm slip came from seed 11 and reached the secure criterion at tick 960, lost solved contact at 963, and cleared `held` at 988 in the active, force-off and force-off fixed-command replays. Neither carrier had an arm collision during its slipping episode.

Five timed-out grips had matched force-off trials. Removing thrust delivered one of five with ordinary feedback and one of five under the fixed command schedule, on different seeds. Seed 11 delivered under ordinary feedback with thrust off, 0.202 m from the mouth, while its fixed replay timed out at 1.551 m. Seed 47 delivered under fixed commands with thrust off, 0.225 m from the mouth, while its ordinary-feedback replay timed out at 0.312 m. Both conditions kept the grip in all five pairs through delivery or the timeout. The capsule reach bound could not prove an unreachable mouth for any timeout. A matched delivery establishes reachability for that episode under the altered load.

Separate live collision controls start at secure contact and leave fish thrust on. Run `node walk/tentacle_toy/fish/feeding_grip.mjs 10 11 4 collision` and `node walk/tentacle_toy/fish/feeding_grip.mjs 17 11 1 collision`. Removing between-arm contact for the four-arm carrier changed its first timeout to delivery at 0.207 m. Removing self-contact for the one-arm carrier removed 19 colliding samples and still timed out at 1.558 m. Collision can prevent transport with a sound grip. It is not necessary for a carry stall, as the seed 29 four-arm example timed out without a carrier-arm collision throughout the attempt with or without thrust.

The first bottleneck for the companion experiment is what to do when contact stays firm and the fish stops making mouthward progress. The test should present matched firm-but-stalled and slipping carries. A firm grip calls for maintaining adhesion and recovering carry progress. Actual pressure loss calls for reacquiring the loaded patch. Start from the secured section and its current 3-D pose before changing the hook. [Sensation prediction](0623-prediction-for-sensing-a-fish-before-release.md)

[Sampled paired traces](../../walk/results/feeding_grip_20261212.csv). Tick duration is 20 ms, sections and arms are zero based, `adhesion_n` is the maximum observed actuator output among the fish's contacted sections and `thrust_n` is the applied fish swim force magnitude. Release rows record the game outcome. The only code changes are in the headless diagnostic.
