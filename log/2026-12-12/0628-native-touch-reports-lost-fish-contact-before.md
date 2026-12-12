## 2026-12-12 06:28 — Native touch reports lost fish contact before release

[Prediction](0623-prediction-for-sensing-a-fish-before-release.md) · [Live-body trials](0619-what-releases-fish-in-spatial-feeding.md)

```powershell
node walk/tentacle_toy/fish/feeding_grip.mjs 45 all all sensation > feeding-sensation.json
```

In the live body, the bend cell receives `tanh(touch/5)` from every section. Several kinds of contact can contribute. Its drum field at pickup and the depth reflex's signed arm-contact input have different sources. The sensory experiment replays recorded live inputs without actuation. It uses the first securely loaded section to align the native pressure samples, then tests two consecutive zero-pressure samples there or across that section and its neighbours. For the torque probe, it tests a fall to less than half the previous three-sample median of the two-axis actuator torque magnitude. Only the evaluator reads solved fish contact and game outcomes after alignment. No isolated-part test or training run was performed.

The secure one-arm slip (seed 11, first held at tick 955) shows the difference between losing the fish and the game releasing it. These samples are at 20 ms intervals, with the bend cell pressure centred on section 11.

| Tick | Solved fish contact sections | Pressure at sections 10, 11, 12 | Actuator torque magnitude at section 11 | Missing-contact ticks |
|---:|---|---|---:|---:|
| 960 | 11, 12 | 0, ≈1, ≈1 | 6.32 N·m | 0 |
| 961 | 11, 12 | 0, ≈1, ≈1 | 8.24 N·m | 0 |
| 962 | 11, 12 | 0, ≈1, ≈1 | 2.70 N·m | 0 |
| 963 | none | 0, 0, 0 | 1.75 N·m | 1 |
| 964 | none | 0, 0, 0 | 6.86 N·m | 2 |

Both pressure alarms fired at tick 964, 20 ms after solved fish contact disappeared and 480 ms before `held` cleared. This cue reports loss after separation. The torque threshold gave a 20 ms lead on the mechanical loss in this episode. It uses a simulator actuator measurement that the bend cell never receives.

| Secure attempts with an alert while the fish still contacted the carrier | At the first secure section | Including adjacent sections | Actuator torque |
|---|---:|---:|---:|
| Timed out, 18 attempts | 6 | 1 | 18 |
| Delivered, 5 attempts | 0 | 0 | 5 |
| Censored, 6 attempts | 3 | 2 | 6 |

Pooling reduced false alerts. In the remaining timeout false alert (four arms, seed 47, catch tick 1611), the original secure section was 10 and the fish ended the carry in contact with sections 12 and 13. A fixed three-section window can lose track of a grip that moves. The torque decrease occurred during continued fish contact in all 29 other secure carries, so its one-tick lead in the slip does not distinguish the reactions. The four-arm brush never reached secure contact and was outside this fixed replay's alignment criterion. The sensory and live outcome runs had matching trajectories and game counters across all six seed and arm configurations.

The next question for a mini school is whether recent local pressure can follow a loaded patch as it moves and call for reacquisition when support actually vanishes. Use the existing pressure field and neighbour geometry. Keep a second readout for supported carries that make poor progress, and test that it requests a change in carry direction without weakening the grip. The scoring oracle can locate the fish, measure mouthward progress and label contact migration. The proposed sensory readout would need to earn those distinctions from the arm's own signals on new live trials.

[Two sensory traces](../../walk/results/feeding_sensation_20261212.json) show the secure slip and the false alarm after a patch moved beyond the neighbourhood.
