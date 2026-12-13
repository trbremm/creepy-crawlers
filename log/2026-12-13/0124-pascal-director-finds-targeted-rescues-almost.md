## 2026-12-13 01:24 — Pascal director finds targeted rescues almost cancel across locations


[Prediction](0123-pascal-director-prediction-for-untargeted.md) held. python -B -m volumes.pascal_orient --out volumes/results/pascal_orient.json. Omit --out for replay. [Runner](../../volumes/pascal_orient.py), [alarms, locations and first changed decision per lane](../../volumes/results/pascal_orient.json). RNG 701 and new amplitude and onset grids in pascal_fault.source through pascal_widths.dataset. 30 matched input contexts including 270 patch cases and 810 disturbances each repeated over 13 fixed midpoint failures. 3510 patch and 10530 disturbance evaluations per route, not independent worlds. All were linear delay transport after frozen active-two support, diagnostic only. No change to BOLT.

All intact arms reproduced 215/270 timely alarms and no false alarms. Intact correct direction count was 200 except fixed pairs at 187. Across damaged lanes:

| Route | Hits | Rescues / harms vs straight | Exact intact tick and address preserved /2795 | Timely correct direction | Direction rescues / harms vs straight |
|---|---:|---|---:|---:|---|
| Straight | 2705 | 0 / 0 | 2580 | 2506 | 0 / 0 |
| Pascal | 2706 | 66 / 65 | 2284 | 2519 | 80 / 67 |
| Binomial before | 2696 | 70 / 79 | 1885 | 2507 | 84 / 83 |
| Binomial after | 2705 | 0 / 0 | 2580 | 2506 | 0 / 0 |
| Two copies | 2747 | 90 / 48 | 2365 | 2515 | 124 / 115 |
| Fixed pairs | 2699 | 66 / 72 | 0 | 2335 | 145 / 316 |

No false alarms. For fresh case 544 with lane 11 broken, Pascal would orient right at tick 15 while straight stays silent. For case 192 with lane 5 broken, straight would orient left at tick 15, Pascal stays silent. Removing only the neighbor path restored straight output exactly. Verified all midpoint masks via independent path distributions and first moments, then independently recounted hits, directional decisions and false alarms. The old targeted advantage largely cancels when other lanes can break. The four extra correct directions over copies are too small in these repeated conditions to justify extra spreading. Uniform fault placement is a diagnostic weighting, not a prediction about actual faults.

Decision. Park Pascal as an improvement for this task. Keep the demonstration of redundancy and location shifts. If practical transport becomes necessary, compare two copies against straight and an explicitly addressed duplicate that carries the original position to avoid centroid drift. Count extra wire and readout cost, and select a fault model tied to an actual body before a live test. Borrowed BOLT's causal removal and old-choice check only. BOLT's control-point elevation is a different operation.
