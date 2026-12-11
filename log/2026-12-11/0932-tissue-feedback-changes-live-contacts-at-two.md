## 2026-12-11 09:32 — Tissue feedback changes live contacts at two body sizes


[Fixed protocol](0930-pre-run-live-spatial-reflex-with-matched-tissue.md). Ran `node walk/tentacle_toy/multi/spatial_probe.mjs all tissue 4` and the corresponding `all tissue 8` on separate cloud CPU workers. The portable tissue readout returned the earlier Python continuous and local-seam activity traces to a maximum absolute difference of 4.44e-16 across the three previous input recordings. Continuous, seam and rewired layouts have equal edge counts and equal per-patch weighted degrees at both body sizes.

[Raw four-arm runs](../../walk/results/tentacle_tissue_live_4_20261211T083435790Z_103-127-149.json.gz). Local seams reduced combined reported arm-arm contact impulse relative to continuous tissue in zero of three worlds. Seeds 103 and 149 had identical per-tick force and reflex metrics in those two modes despite different tissue gain extrema. Seed 127 had 551 versus 536 segment-side force units integrated over time, and two deliveries versus zero. Thus some changes in the tissue field made no observable change to the live reflex on this attachment. The stock four-arm seed 11 benchmark still matched its archived row exactly when replayed. Chromium verified the unmodified stock toy, plus the earlier open-loop contact replay.

[Raw eight-arm runs](../../walk/results/tentacle_tissue_live_8_20261211T083627649Z_103-127-149.json.gz). For seed 103 the continuous→seam change increased combined impulse from 6604 to 8763 and reduced deliveries from four to one. For seed 127 it increased impulse from 7241 to 9611 with two→three deliveries. For seed 149 it reduced impulse from 11079 to 6476 with three→two deliveries. Seams therefore reduced the measured impulse in only one of three eight-arm worlds and also missed the per-world delivery guard. This attachment misses the bar at both sizes.

| Physical arms | Layout | Combined arm contact impulse | Time between arms | Time in self contact | Pulses / accepted | No-current-contact pulses | Delivered |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 4 | Stock buffered | 4058 | 7.82 s | 8.86 s | 579 / 411 | 287 | 6 |
| 4 | Local only | 3082 | 6.40 s | 5.02 s | 286 / 235 | 126 | 7 |
| 4 | Continuous | 2869 | 6.00 s | 2.52 s | 297 / 221 | 132 | 0 |
| 4 | Local seams | 2884 | 6.02 s | 3.32 s | 304 / 224 | 139 | 2 |
| 4 | Rewired seams | 2546 | 6.20 s | 6.64 s | 427 / 330 | 212 | 4 |
| 8 | Stock buffered | 20433 | 31.56 s | 15.62 s | 1652 / 1259 | 815 | 11 |
| 8 | Local only | 21884 | 37.72 s | 12.90 s | 1652 / 1211 | 779 | 11 |
| 8 | Continuous | 24924 | 41.58 s | 15.22 s | 2051 / 1517 | 961 | 9 |
| 8 | Local seams | 24851 | 38.50 s | 16.20 s | 1783 / 1387 | 771 | 6 |
| 8 | Rewired seams | 22100 | 38.48 s | 12.96 s | 1990 / 1492 | 907 | 10 |

Each row totals three fresh 24-second worlds and 24 offered objects. Impulse is the time integral of the toy's reported segment-side force channel, including both sides of arm-arm contacts. The live control couples tissue only through a magnitude gate before the existing buffered depth reflex. It has no separate route that can carry the identity or sign of a remote source. Local-only tissue matched or exceeded stock delivery totals at both sizes and had less measured impulse at four arms but more at eight. These are exploratory runs of a single attachment. The results show that both the local history and, in some worlds, which other patches contribute to the local activity can alter the trajectory. The reduced overlap found in open-loop replay did not yield consistent lower contact impulse in this live attachment.

Verification: counted 1,200 observations and eight arrivals in each of 30 worlds, and reconciled tick-level pulse, acceptance and relief counts with the existing reflex totals. All seven exact engine checks and the Chromium stock-tentacle smoke check passed. The bench adapter is available to the headless probe, and no experimental control was added to the live toy.
