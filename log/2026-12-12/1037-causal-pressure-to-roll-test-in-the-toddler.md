## 2026-12-12 10:37 — Causal pressure-to-roll test in the toddler margin kneel

Ran `python biped/toddler_pressure_brace_probe.py biped/results/toddler_kneel_margin_20261212.json --out biped/results/toddler_pressure_brace_20261212.json` against the [prediction](1036-prediction-for-causal-pressure-feedback-in-the.md). Three live starts and both body sides per mode and shove, with quiet matches, made 54 runs. The local touch reader and 20 ms pressure samples drove a fixed roll target over the existing preload and posture-servo scaffold.

| Shove | No cue | Proposed direct | Reversed |
|---|---:|---:|---:|
| .02 BW | 1.77 mm | 2.84 mm | 1.32 mm |
| .05 BW | 4.44 mm | 5.56 mm | 3.35 mm |

Numbers are median peak lateral pelvis displacement from the same mode's quiet trace. All six matched shoves per cell retained all four contacts and added no extra floor contacts during scoring. The proposed sign failed. Its reversal reduced peak displacement by 25% relative to no cue at each shove amplitude. At .05 BW, all cue arms detected the directed pressure threshold of .01 BW at 0.52 s, 20 ms after the shove began. No run reached 15 mm displacement, so relative timing to that threshold remains open. The 95th-percentile touch calibration held in the earlier probe. In this experiment the maximum physical mirror residual was 1.86e-13 BW for signed pressure and 1.35e-13 rad for the roll target. Straight and double seams were checked at the scalar port, and the live feedback used one seam.

In seed 11, the raw rear difference rose at 0.52 s while the palm difference was still in the opposite direction. At .05 BW the proposed sign hit the .08 rad cap on 178 of 456 shove-trial samples and the reversed sign on 90. The preload and front/rear floor constraints affect how rolling changes pelvis position. The result narrows the useful action on this posture and gain without assigning an invariant meaning to pressure polarity. Next keep this controller's effective sign and test the frozen pressure join alongside a one-tick delay control on new shoves. [Raw traces](../../biped/results/toddler_pressure_brace_20261212.json)
