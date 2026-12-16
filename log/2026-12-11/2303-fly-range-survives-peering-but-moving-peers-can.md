## 2026-12-11 23:03 — Fly range survives peering but moving peers can look identical

[Prediction](2300-prediction-for-visual-range-at-the-fly-rejoin.md). Ran `python fly/social_range_probe.py fly/results/social_range_20261211.json`. Used the flight toy's renderer, the existing fitted brightness transform and three frozen loom and bearing checkpoints at 1×. The renderer gained optional radius and contrast for this probe. No new training or checkpoint selection. The [22:10 bearing trial](2210-frozen-flight-board-follows-a-moving-neighbour.md) already established pursuit, and the [grasshopper](../2026-12-09/0042-grasshopper-range-school-and-pond-results.md) already established the cost of running a weak peering signal through an inaccurate relay. This probe held the endpoint views for 64 ms and used exact pose, sample storage and ray intersection to check the visual input before that storage link.

**Loom was saturated at the rejoin range.** The three frozen cruise outputs spanned only .071–.091 across 9.5–20.7 cm and six bearings at nominal contrast. At half contrast every case in that range produced the same output for each checkpoint (.964–.966), equal to the full occlusion output. At 13 cm and nominal contrast, halving target radius moved the median cruise signal to .962–.965, while increasing radius by half moved it to .846–.868. The existing loom cell's output reflects angular size and contrast.

**Bearing supported stationary peering.** The table shows median / 90th-percentile absolute range error at a 2 cm observer translation. Each row used 36 fixed cases per contrast across six bearings and six gaps. Pass required all 36 ranges to be valid and errors at or below 1 / 2 cm.

| Bearings supplied by | Nominal contrast | Half contrast |
|---|---:|---:|
| Exact directions | <0.001 / <0.001 cm | <0.001 / <0.001 cm |
| Frozen eye 1 | 0.12 / 0.26 cm | 0.35 / 2.24 cm |
| Frozen eye 2 | 0.07 / 0.31 cm | 0.07 / 1.55 cm |
| Frozen eye 3 | 0.50 / 1.69 cm | 0.11 / 1.77 cm |

Across all bearings, eyes 2 and 3 passed both contrasts at every tested baseline (0.5, 1, 2 cm). Eye 1 missed the dim p90 bar throughout. All 648 visual checkpoint × geometry trials returned a positive range. Longer baselines lowered the nominal-contrast pooled p90 for all three seeds. Facing the target closely still had mixed effects. At 2 cm the centred subset alone narrowly missed the bar for eye 3 at each contrast, through median error (1.016 cm) in the nominal case and p90 (2.236 cm) in the dim case. The exact geometric control recovered the same 13 cm through straight, one seam, two seams and swapped endpoint ordering. In the full-occlusion control all eyes returned unknown via an explicit blank-image check.

**A moving peer can remain ambiguous.** A 6 mm radius target at 9.5 cm and a 12 mm radius target at 19 cm on the same ray gave identical rings. The ideal urge inputs would differ by .475. Across 65 observer positions over a 2 cm translation, a stationary small target and a moving larger one matched to within 6.2 × 10⁻¹⁶ in both rings. For observer position O and stationary target A, the larger target follows 2A − O, so its relative displacement and its radius are both doubled. No deterministic history readout can use identical inputs to tell whether this pair calls for rejoining. This is a counterexample under the synthetic untextured renderer with size allowed to vary. It does not show that matched-size peers, binocular inputs or richer images are ambiguous in the same way.

Keep the ideal range scaffold in the live pair. Use the existing frozen eye as the bearing source in the next sensor comparison. Calibrate an apparent-size cue on known-size rendered peers and replay changes in silhouette and contrast, then compare it with simultaneous viewpoints if the size cue fails. The result here comes from stationary endpoint fixtures and a constructed moving alias. No live body, free-moving range estimate or deployable memory stage was evaluated.

The unmodified renderer settings matched the original formula exactly on 18 sampled views. A separate process reproduced the probe JSON byte for byte.

[Raw measurements](../../fly/results/social_range_20261211.json) · [Probe](../../fly/social_range_probe.py) · [Flight page](../../docs/fly/index.html#social-range)
