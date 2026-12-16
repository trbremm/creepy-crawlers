## 2026-12-13 01:05 — Pascal director finds simple spatial averaging wins on a missing lane


The [prediction](0103-pascal-director-prediction-for-a-missing-lane.md) narrowly missed. python -B -m volumes.pascal_patch --out volumes/results/pascal_patch.json. Omit --out for replay. [Runner](../../volumes/pascal_patch.py) and [all detector scores and alarms](../../volumes/results/pascal_patch.json). Synthetic 13-lane skin with two quiet pads either side. Static [0.7,0.9,1,0.9,0.7] patch vs single neighboring disturbance of identical peak and duration. Six fresh starts x eight strengths and matched sensor noise. In missing runs the same lane goes silent before processing. Threshold from 24 intact calibration pairs frozen. Same fixed-lane four-tick persistence and spatial maximum on every arm. Relays use synchronized quiet subtraction. No training, live creature or independent test of the observer itself.

| Spatial operation | Intact correct /96 | Dead correct /96 | Dead patch hits /48 | Dead false alarms /48 |
|---|---:|---:|---:|---:|
| Raw delay | 51 | 49 | 44 | 43 |
| Uniform 3 | 66 | 60 | 12 | 0 |
| Uniform 5 | 78 | 72 | 24 | 0 |
| Linear Pascal | 64 | 58 | 12 | 2 |
| Seed 3 straight | 47 | 46 | 35 | 37 |
| Seed 3 Pascal | 65 | 60 | 12 | 0 |
| Seed 3 straight then binomial | 66 | 60 | 12 | 0 |

Linear Pascal gained 9/96 or 9.375 points over raw delay on missing cases, below 10. It matched direct [1,4,6,4,1]/16 convolution within 1e-12. Pascal relays reduced false alarms while missing many patches. Applying the same smoothing after straight relays matched or slightly exceeded that result. Seed 1 failed its school and seed 2 was held. Their diagnostic missing totals in Pascal / straight / post order were 60/45/62 and 60/48/60. Uniform five performed best but the target width was five too. Losing the center cost six hits for both uniform five and linear Pascal. Evidence favors spatial averaging for distinguishing distributed touch, without special resilience to a missing lane or demonstrated benefit of splitting inside the network.

Checked causal invariance through tick 33 for altered inputs starting at 30, independent first crossing and all 2496 fresh alarm outcomes. Four-tick persistence was chosen after the [cluster comparison](0103-pascal-director-finds-tap-clusters-fool-four-in.md). Threshold selection trades hits against false alarms across strengths.

Next useful question. Is the uniform average only winning because its width matches? Freeze the spatial detectors and compare widths 3, 5 and 7, missing lane at center or edge and equal-total single-lane disturbances. Include a simple spatial support count (second or third strongest lane within a local window) to separate number of active neighbors from total signal. Keep temporal observer and timing matched. Prefer the simplest useful geometry. Fine offset work stays parked.
