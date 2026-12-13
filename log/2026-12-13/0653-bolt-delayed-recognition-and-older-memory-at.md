## 2026-12-13 06:53 — BOLT delayed recognition and older memory at the edge

Parent reproduced all 48 original spike and true stock trace differences in acceleration with matching pulses, memory outputs and wheels, all 48 true and biphasic ties through 151, 40 to 38 true returns on waiting, zero spike and delayed true retreats with checking, 38 biphasic mistakes, 44 true and 44 biphasic retreats with hold. This was discrimination of synthetic stimuli only.

Challenge. Does the cost of waiting come from lost steering time or forgetting? On 24 new hungry starts across three seeds and two floors, each tested at three spacings, keep the same motion through a 40 ms decision delay. At peak time a copied frozen Memory consumes the proposed pulse. Save only the prior bit that Brain would have used then. At delayed release supply this bit via previous to the ordinary prior OR. Here it was one on every candidate. All other updates continue. This diagnostic is effectively also a forced prior in this set. It does not establish that a memory copy beats a timestamp or a latch. True variable tails had peak .154-.236 g followed by -.19 to -.33 and +.06 to +.15 relative to peak. Four fixed variants covary with angle. This is a paired live simulation with synthetic injected acceleration and no physical tap impulse.

| Gap in ticks | Stock returns | +20 signed | +40 unconditional | +40 saved prior | +40 ordinary prior with approved hold |
|---|---:|---:|---:|---:|---:|
|45|20|20|19|19|20|
|48|19|19|0|16|0|
|49|19|0|0|16|0|

After 40 ms all 24 first knocks were still recognized at gap 45 and none at 48 or 49. In the first gap-48 case the first nonzero motor at tick 160 was +56, or -80 with the saved bit. Stock was -81 at 158. Saving the bit recovered 32 returns and lost none versus delayed release, leaving seven losses and no gains versus stock across 72 branches. This residual includes motion and internal timing changes. Negative projection 80 ticks after the peak scores as return.

Signed projection below -.10 in either packet, compared with using only the first at the same deadline. Counts out of 72 per row are accepted events. A missing voter sample abstains, so first-only also models missing second. The pilot itself keeps all packets.

| Shape | First | Second alone | Either | Body norm | Either with saved prior, negative endpoints |
|---|---:|---:|---:|---:|---:|
|True|72|0|72|72|51|
|Delayed rebound|1|72|72|72|51|
|Isolated peak|1|4|4|8|2|
|Same sign|0|0|0|71|0|
|Biphasic interference|72|4|72|72|51|

Both missing means skip, no negative endpoints. Clean singles stayed positive in all 72 checks, sharing starts. The body norm uses the magnitude of the change from the pre-peak body sample relative to the peak change. No heading in that check, though the pilot uses ideal yaw for onset and steering. The signed rule admits interference. Memory expiry hid its four false spike admissions, and restoring memory exposed two wrong retreats. A +40 ms local decision would permit an extra brake at +60 ms, held for 100 ms before ordinary takeover. On the aligned phase-zero 100 ms host only 16 of 24 gap-45 canonical trials met the two sampled onset and progress conditions and none at 48 or 49 did. One extra gap-45 rescue also means one extra false biphasic retreat. This requires hypothetical local approval outside that host stream. No hardware evidence.

Ambiguity. Replaying full true packets as interference matched all 72 saved-prior results exactly. For opposite desired signs the larger of the two wrong-side distances for a given pair is absolute endpoint projection. Means were 45.86 mm stock, 39.29 saved prior, 109.48 with rejected pulse and continued approach, 107.83 with rejection and five zero wheel commands beginning at +60 ms. The latter still approached in all 72. Its maximum error was 152.09 mm versus 96.93 saved. A short coast leaves the old approach goal active. Each nonzero endpoint can satisfy just one of these two labels. This loss measure is a diagnostic choice, not a measured cost of a physical mistake.

Verdict. Capture prior at onset when testing any latency. Do not select more tail templates from these cases. Next test an explicitly neutral target at the original start versus partial retreat and continued approach. Can available relative displacement reduce the worse directional error on identical observations while keeping decisive actions on unambiguous controls? Separate ideal localization from rounded arrived odometry.

Reproduction with prepared 99e4e9e9 snapshot. Run node volumes/bolt_pascal/expiry.cjs NEW.json and node volumes/bolt_pascal/ambiguous.cjs NEW_PAIRS.json. The latter reads preserved results/expiry.json. Run node volumes/bolt_pascal/check_expiry.cjs for independent ratios, paired counts and full-tail replay checks on both preserved files. Matched branches are selected from identical sensory prefixes up to release. Only the voter masks a missing packet. No pilot or snapshot files changed.
