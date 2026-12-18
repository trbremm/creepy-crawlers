# What if the pressure walls meet?

Owner "Consider voronoi". At 81c75ea57. Lookup found no Voronoi part. The Pandora result about result-list identity is unrelated. Reuse the [pressure school](2243-pressure-brain.md) and its frozen terminal-credit pupils. Its sensitivity to common gain suggests testing absolute mechanics separately from the geometry.

Prediction before running. Three collinear sites in a 3 by 1 box of unit depth should reproduce the old straight walls, including paid looks. A three-way junction changes the pressure path. Match the baseline small-displacement mobility at the two sensing faces, then translate all sites sideways together. This preserves relative distances but shortens one face at the box boundary. Predict a loss of accuracy or needless purchases that follows the shortened face when mirrored. Restore the original geometry without refitting. Reject the implementation if straight-wall choices differ or total volume drifts. No claim for unrestricted 3D packing.

First sweep. The uncalibrated junction dropped to 78/78/109 correct out of 160 by founder. Scaling both wall mobilities by site radius divided by box half-height restored all 160. With the same global calibration the left shift gave 133/120/106 and the right 138/120/117. Mirroring the stimulus order in space and mirroring geometry together reproduced the first shift. Follow-up prediction before trying it. Match each sensing wall separately using the clipped face length at rest. Expect fewer unnecessary looks and better accuracy, unless changing the shared sender wall dominates.

## Outcome

![Three pressure cells](../../gauss/voronoi.png)

[Run both decisions](../../gauss/README.md) · [Clipping and dynamics](../../volumes/power_cells.mjs) · [Trial code](../../gauss/voronoi.py) · [Scores, failures and hashes](../../gauss/voronoi.json)

The frozen v3 receiver sees the same two displacement gauges. The supplied mechanical intervention partitions a rectangle into unit-depth prisms. At rest these are ordinary Voronoi cells. Each point goes to the nearest site by squared distance minus a changing weight. Every pressure step adds twice the mobility times relative pressure to each sender's weight. The reference weight is zero. Clip against the two bisectors after every step. All physical volumes remain positive and sum to three. Pressure uses absolute displacement from each cell's own rest volume with identical compliance. These cells alter the shared boundary, not the internal arrangement of spring sites.

A weight change moves a flat face by the change divided by twice the site separation. The volume change also depends on the shared area. The calibrated weight updates multiply by distance divided by area at rest. In a square of half-width sqrt(3)/2 the centred gauge has two diagonal contacts. For radius .45 the common multiplier is .45 divided by the half-width. Translate the three sites by ±.4. One face now ends at the side before reaching the top. Local calibration uses the shortened span on that side. The two senders also share a wall. Matching the two receiver faces does not match all other interactions. The calibration is a supplied small-signal approximation, not a learned rule or a change to the genome.

| Geometry | 11 | 29 | 47 | Unnecessary looks per 80 clear cases |
| --- | ---: | ---: | ---: | --- |
| Original, straight Voronoi, or calibrated centre | 160 | 160 | 160 | 0 |
| Centre without calibration | 78 | 78 | 109 | 60 |
| Left shift, global scale | 133 | 120 | 106 | 40 |
| Right shift, global scale | 138 | 120 | 117 | 40 |
| Either shift, local scales | 160 | 160 | 160 | 0 |
| Locked walls | 80 | 80 | 80 | 0 |

All arms use one fresh panel of 160 matched cases, seed 364904. Both locally calibrated arms bought all 80 ambiguous looks per pupil. Mirroring both layout and sender positions reproduced choices and fields to 1e-10. The straight control did too against the original. The recorded audit replayed exactly. At offset +.4 with the .64 view, pupil 11 received .119 and .417, skipped a look and said same. Local calibration produced .119 and .778, a purchase and the correct different report.

The diagram shows a separate equal-pressure mechanical probe with pressure .25 at the right cell. Run node gauss/voronoi.mjs to check small-signal mobility, translation-invariant common pressure and reset, and regenerate the vector diagram. Run python -m gauss.voronoi for the full brain comparison. Independent verification pending. Next test whether a newly grown site can preserve old decisions by recalibrating only incident faces.
