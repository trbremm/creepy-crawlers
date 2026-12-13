## 2026-12-13 01:23 — Pascal director sees midpoint rescues and neighboring losses


[Prediction](0122-pascal-director-prediction-for-an-internal.md) held. python -B -m volumes.pascal_fault --out volumes/results/pascal_fault.json. Omit --out for replay. [Geometry runner](../../volumes/pascal_fault.py) and [all alarm times, addresses and first changes](../../volumes/results/pascal_fault.json). Replayed all 1080 old streams from 30 contexts, including 270 sustained contacts. Detector scores match the previous frozen two-active readout exactly. It supplies the best support score every tick before thresholding. Only the winning site carries that value at each tick. Four one-tick linear transports, no retraining. Site centroid is a new proxy for an orienting target. The fault is one erased midpoint lane, fixed across the stream, deliberately aimed using the intact output or its neighbor. No detector sees that information.

| Route | Intact hits | Hits center fault | Rescues / harms vs damaged straight | Exact time and address preserved out of 212 | Hits -1 / +1 fault |
|---|---:|---:|---:|---:|---:|
| Straight | 212 | 98 | 0 / 0 | 0 | 212 / 212 |
| Pascal | 212 | 169 | 86 / 15 | 133 | 188 / 190 |
| Binomial before | 212 | 173 | 90 / 15 | 155 | 186 / 183 |
| Binomial after | 212 | 98 | 0 / 0 | 0 | 212 / 212 |
| Two symmetric copies | 212 | 212 | 114 / 0 | 212 | 184 / 183 |
| Fixed pair average | 212 | 171 | 86 / 13 | 0 | 187 / 196 |

No false alarms. Pascal lost 43 old detections with the central fault. Its retained mass at old alarm time was 50%, versus 0% straight and 100% copies. Mean absolute center error on detected patches with that fault was 0.347 lanes Pascal, 0.735 straight, 0.274 copies. A left or right neighboring fault shifted Pascal centroids even when an alarm survived. Equal nominal cost fixed pairs use two adjacent taps per stage and the same width and latency as Pascal, but shift intact centroids by a half lane. Symmetric copies use one split then straight propagation. Switching off the Pascal neighbor path by replacing the neighbor with self restored straight traces exactly for every fault condition.

First Pascal rescue at zero-based case 540, width 3, onset 7, center 9, strength -0.255. At tick 14 Pascal asks for lane 9 on the right while straight, rollback and late-only smoothing remain silent through tick 79. Cheap copies rescue it too. At case 360 Pascal stays silent while damaged straight alarms at tick 16. It can catch a later change of winning site. All cases are matched replay. The BOLT lesson is the matched removal and preservation check. No memory control growth or live BOLT behavior was tested.
