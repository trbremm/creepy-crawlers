## 2026-12-12 00:42 — Native touch saved one regrasp tick without opening a near-contact window

[Prediction](0038-prediction-for-native-touch-at-the-regrasp-port.md) · [Per-grasp results and post-loss tick traces](../../walk/results/grip_regrasp_replay_20261212.json).

On all 12 archived spatial slips across seven geometries and two shelf checkpoints, the native touch-loss port requested regrasp one control tick (20 ms) after final contact ended. The existing distal-contact scaffold asked two ticks (40 ms) after. Neither requested in any of the 24 matched retained prefixes or the 12 retained switched episodes. Pinned held completed and issued no restart in all 48 episodes. The original .5 reconsideration decisions matched the preceding replay's gate ticks. All 12 slips followed the archived switch. The cue and scaffold read the same poses with the original motor commands.

| Port or scorer | Candidate starts within distal curl's outer envelope | Starts meeting the 20 mm, three-sample screen |
|---|---:|---:|
| Scoring oracle, at first physical loss | 12/12 | 0/12 |
| Native touch loss | 12/12 | 0/12 |
| Existing regrasp scaffold | 12/12 | 0/12 |

The oracle also found zero qualifying starts scanning the entire observed post-loss span. At loss the instantaneous signed capsule gap was 3.1–23.1 mm, with 11/12 within 20 mm. By the native request it was 20.5–55.0 mm, and by the scaffold request it was 22.1–71.1 mm. Eleven trajectories stayed inside the outer envelope until the grasp timed out. In the other trajectory the prey left the envelope after 15 eligible samples from the native request. Being inside that envelope only means the arm's length did not rule out distal contact at the sampled pose.

The native cue gained 20 ms in 12/12 slips and gained zero screened opportunities over the existing scaffold. Stop before fresh fixtures and live intervention under the pre-logged rule. The 20 mm screen measures passive proximity on archived fixed inputs. A counterfactual reset might change the arm and prey trajectories. These fixtures used a single rigid prey and an imposed grip switch. The three deformable feeding worlds in the earlier regrasp study remain separate evidence.

From the checkout root, with the local source object `5fc893a8` available, run `node walk/tentacle_toy/multi/grip_regrasp_replay.mjs <new-output.json>` (Node 22.17.1). The capture verifies 48 trajectories from `488bfdfe`: saved simulator contact flags, mouth distances within 1e-10 m, final contact, terminal tick and outcome, and aggregate contact counts and longest streak. The scorer reconstructs the held port's bookkeeping and checks native cue and frozen gate timing against the prior replay. No new training or movement policy.
