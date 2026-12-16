## 2026-12-12 10:20 — Frozen adder preserves toddler sole pressure cues on replay

Ran `python biped/toddler_support_replay.py biped/results/toddler_support_replay_20261212.json` against the [registered prediction](1018-prediction-for-the-toddler-sole-pressure-mirror.md). Three frozen field-adder checkpoints, three placements and four densities gave 36 draws on the same seven synthetic pressure traces. No new training seeds or live worlds. Exact straight and double seam matched, and one seam gave the expected signed difference with the unsigned total in the other coordinate. All contact-bit histories were identical.

| Density | All bars | Worst settled error | Worst mirror error | Smallest equal-imbalance total separation |
|---|---:|---:|---:|---:|
| ½× | 4/9 | .205 | .112 | .229 |
| 1× | 8/9 | .106 | .169 | .342 |
| 2× | 8/9 | .081 | .121 | .338 |
| 3× | 9/9 | .067 | .101 | .346 |

The 1×–3× prediction was met. All 36 draws crossed the directional threshold 2–4 ticks after onset (40–80 ms at the proposed tick), returned within .075 of zero at the release window, and separated equal-imbalance pairs by total load. At ½×, five draws missed the amplitude bar. Seed 2 at placement 29 (1×) and placement 47 (2×) missed the swap tolerance. Those misses were measured on the arrows, even though their directions were right.

This establishes pressure-cue transport on the fixture and exposes a loss of quantitative fidelity at ½×. A sole-pressure magnitude cannot tell whether an unload is deliberate or whether an available movement can restore support. The next comparison uses an actual toddler's two soles, including matched safe weight shift and accidental unload, and checks whether contact magnitude or contact distribution and outgoing motor copy provide the first timely distinction. See [the port and reaction plan](../../biped/TODDLER_SUPPORT.md) and [raw replay](../../biped/results/toddler_support_replay_20261212.json).
