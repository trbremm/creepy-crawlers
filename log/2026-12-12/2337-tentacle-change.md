## 2026-12-12 23:37 — The stop disappears while the command stays on

[Prediction](2334-tentacle-sense-prediction.md) · [Matched traces](../../walk/results/tentacle_change.svg) · [Frozen pair](../../cog/change_pair.py)

In the soft 18 cm positive bend the target stays at 0.2 rad. The loaded joint averages 0.1933 rad and 0.467 N m over the last five loaded samples, versus 0.2000 and effectively zero free. The capsule shears even though the bend almost reaches its goal. When the stop is withdrawn at 1.04 s, the s2 shear difference peaks at −0.299 at sample 56 (1.14 s, samples timestamped at their end). Command stays fixed. The long shear branch still carried +0.586 on average just before release.

| Soft 18 cm, positive side, s2 | Loading peak | Largest absolute late response | Release peak |
|---|---:|---:|---:|
| Free bend | −0.002 | 0.002 | −0.002 |
| Active against stop | +0.390 | 0.025 | −0.299 |
| Push at zero target | +0.375 | 0.036 | −0.275 |

One hinge, 3 distances × 2 sides × 2 contact settings × 3 modes. Free repeats have no obstacle. Passive means zero position target with the servo still resisting. Load and release peaks are signed at maximum magnitude in the first 12 ticks of each interval. Late uses the last five ticks before withdrawal. All 24 contacted fixtures gave the expected signs above late magnitude for all three checkpoints. Largest s2 late magnitude 0.042, weakest loading and release magnitudes 0.338 and 0.223. Shared deterministic cases, no independent success rate. Default contacts repeatedly opened and closed under the fixed stop. At 18 cm the last six force samples alternate near 0 and 5.9 N. The game soft settings give 2.43–2.57 N there. Residual oscillation remains at 22 cm.

The frozen one-way 3 and 11 slice tapes each receive 0.8 times the same normalized scalar each tick. Sign reversal is explicit subtraction at the readout. Arithmetic controls check sum, one and two negations and swapped branches. Physical sides were separately simulated. Quiet cancellation failed exact equality. Maximum zero-input drift was 0.00236 for s2 and 0.00903 across checkpoints. A held +1 step gives s2 sum 1.508 and difference 0.035 after 36 samples. The two time scales have different gains. On the existing Doppler replay the s2 difference pointed toward the new direction in 712/768 cases at the fourth tick after the full reversal. This is a selected time point, not a change detector accuracy.

The physics supplies signed section shear from contact forces, along with command, hinge angle, speed, servo torque and force. These are diagnostic simulator ports. Input scales and tanh are hand chosen in the [observer](../../cog/tentacle_change.py). The ear uses the prior template votes. No retraining, no feedback to movement. This is a fixed replay of one simulated section. No learned strain receptor, full feeding arm or general struggle claim. Next match the same push to a commanded bend and a zero target with similar shear. Compare movement predicted from the command with actual movement. Check whether it separates self-generated strain from being displaced.

From the repository root run the following commands.

    node walk/tentacle_toy/multi/self_sense.mjs
    node walk/tentacle_toy/multi/self_sense.mjs --soft
    python cog/tentacle_change.py
    python cog/plot_tentacle_change.py

[Default](../../walk/results/tentacle_self_sense.json) · [Soft](../../walk/results/tentacle_self_sense_soft.json) · [Observer scores and example traces](../../walk/results/tentacle_change_pair.json)
