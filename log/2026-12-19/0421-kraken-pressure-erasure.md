# Do the decisions agree because the memory disappeared?

Prediction before running. Reuse the [timing panel](0401-kraken-pressure-timing.md) with L231 and the [Historian swap witness](../2026-12-17/2157-swap-witness.md). Lookup had no direct erasure study. Pandora's registry recovery concerns tooling. In 11 of 12 corrupt worlds early and late shifts at the near-zero write agree on 193 unseen decisions after 141 practice trials. Compare the full floating point pressure vectors and the 32 leaf stores separately, including the native arrival. Treat positive and negative zero as equal. Record the first identical post-lesson state, the maximum residual among all sites and among leaves, and the number of different unit-input decisions on all 256 pairs. Include clean histories and far writes.

Challenge each saved fork with the 16 previously reserved within-component pairs in the same shuffled archive order, all truthful, without any accuracy-based selection. At each step compare ongoing decisions and after the block recheck the same 193 held-out probes. Compare separately to continuing the original practice order for 16 more lessons. Identical numerical states can share deterministic evaluations. The teacher returns correctness, so subsequent feedback can differ after a choice changes.

I expect clipping to erase many differences. Of the 11 matching early and late corrupt near pairs, I predict at least three will retain numerically distinct leaves and at least one will diverge in choice during or after the novel block. Failure on a finite continuation cannot establish erasure unless the state itself agrees. This is a fixed synthetic brain test without a body.

Prediction after the panel. In 203 the two shifts agree on all current decisions and all 16 challenge choices, yet disagree on 11 untouched probes afterward. Check the first challenge prefix that reveals a difference and every individual challenge lesson alone. Predict one lesson suffices, with differences confined to probes sharing one of its two addresses. Round all leaf pressures to 0.001 and empty transient sites to challenge the effect's precision. Then set every nonzero leaf to its sign and empty the transients. Expect survival at 0.001 and collapse under sign only if differing magnitudes matter. This world was selected after examining this panel.

## Results

[Phone chart](../../kraken/results/wave-v1/erasure.png) and [raw comparisons](../../kraken/results/wave-v1/erasure.json). Early versus late results after the original practice and before the additional challenge follow. Full equality means numerical equality at all 287 sites at a lesson boundary in this implementation.

| Teacher and write selection | Worlds with identical held-out choices | Worlds with identical pressure state |
|---|---:|---:|
| Corrupt, near zero | 11/12 | 0/12 |
| Corrupt, far | 12/12 | 5/12 |
| Clean, matched near addresses | 12/12 | 12/12 |
| Clean, matched far addresses | 12/12 | 12/12 |

All 11 matching near-zero worlds agreed on the complete 256-pair unit exam as well. Each kept a leaf difference. The largest difference per world ranged from about 4.9e-15 to 0.198. Some of these are close to numerical resolution. A distinct bit pattern alone is weak evidence of a readable memory.

One of those 11, seed 203, gave 11 different held-out answers after the 16 novel lessons despite agreeing on all 16 choices during those lessons. Continuing ordinary practice instead revealed one different training choice in seed 208, though its final held-out probes agreed. Seed 206 already disagreed before either continuation. Neither clean nor far condition revealed differences with these challenges. These statements compare the two timing shifts. The files retain the separate native control because both shifts can agree with each other while disagreeing with native timing.

### One shared lesson reveals the hidden magnitude

The original timing perturbation in 203 affected the return to right 4 at practice lesson 5 on (10,4). The challenge that revealed a later difference used neither of those addresses. The fifth novel lesson (3,9) worked alone and was the only one of 16 individual tests to do so. Both choices were positive, both feedback pulses negative. Left 3 moved from +0.869676 to -0.062174 in the early history and from +1.067979 to +0.136129 in the late history. The same change of about -0.932 pushed only one of them across zero. All 11 changed held-out answers shared left 3.

Removing all transient pressures and rounding the stored values to 0.001 preserved the split. Replacing the stores with their signs and removing transients erased it. The original, vent-only and rounded runs all first split after challenge 5 and retained the same 11 differences after challenge 16. The site and world were selected after the panel. This does not yet isolate the path from right 4 to left 3, or establish that a swimmer can recruit the trace unaided.

### Replay

    python -m cajal.grove_erasure
    python cajal/grove_erasure_plot.py

The plot uses Pillow and Windows Segoe UI. Each case lists early versus late, early versus native and late versus native, in that order. EqualAfter counts completed lessons after the shifted lesson. The runner verifies every pre-challenge held-out distance against the archived timing results. The original timing job replayed byte for byte, and adding the detailed 203 trace preserved the full comparison panel.

Next trace the first event that carries a difference from right 4 to left 3. Exchange only the relevant wave and ask whether it carries the later response to (3,9). The post-contact physical control remains open.
