## 2026-12-13 01:19 — Pascal director finds two active neighbors beat spatial spreading


[Predictions](0117-pascal-director-prediction-for-widths-and.md) held. Ran python -B -m volumes.pascal_widths --out volumes/results/pascal_widths.json. Omit --out for replay. [Experiment](../../volumes/pascal_widths.py), [scores, thresholds and alarms](../../volumes/results/pascal_widths.json), [independent checks](../../volumes/check_pascal_widths.py) via python -B -m volumes.check_pascal_widths. Fresh RNG 601, 30 matched noise and sign contexts across three widths and three dropout patterns. 270 sustained targets and 810 disturbances, correlated within context. Same four ticks and transport lag, one first alarm. Existing thresholds frozen. Support thresholds from identical original intact training cases only. Sensor signals can exceed unit magnitude under equal-total single faults. Only shelf-ready averaged relay_avg_s3 tested here with aligned quiet reference. Seed 1 failed school and seed 2 remains held.

| Operation | Hits /270 | False same peak /270 | False equal total /270 | False tap clusters /270 | Balanced accuracy |
|---|---:|---:|---:|---:|---:|
| Raw | 225 | 216 | 270 | 0 | 61.67% |
| Two active | 212 | 0 | 0 | 0 | 89.26% |
| Three active | 166 | 0 | 0 | 0 | 80.74% |
| Uniform 3 | 71 | 0 | 108 | 0 | 56.48% |
| Uniform 5 | 105 | 0 | 111 | 0 | 62.59% |
| Linear Pascal | 70 | 0 | 120 | 0 | 55.56% |
| Straight relay | 174 | 153 | 259 | 0 | 56.79% |
| Pascal relay | 70 | 0 | 119 | 0 | 55.62% |
| Straight then binomial | 70 | 0 | 35 | 0 | 60.80% |

Two active means at least two absolute inputs above 0.0732078 in the same five-site window for four consecutive ticks. The active sites may change. Hits by intact / center dead / edge dead out of 30 each were 21/20/20 at width 3, 25/24/25 at width 5, 26/25/26 at width 7. All its misses came from strengths 0.065 or 0.09. Requiring three active missed every three-wide target after dropout. All arms rejected the tap clusters, so that behavior is consistent with the shared temporal observer. Zero false alarms on this constructed set does not establish reliability against multiple faulty lanes or correlated noise.

Verified first crossings across 9720 streams, direct active counts and run lengths for both support tests, equal noiseless total via observed lane sums, future perturbation invariance and linear Pascal equality with its direct binomial kernel. The useful discriminator in this task is distributed support before mixing. Pascal supplies a known spreading kernel. These trials show no detection advantage over simple alternatives, including when an input is missing before the split.

Next decision. Can that spreading carry a localized contact across an internal broken link? Put the identical single-lane pulse on intact input and knock out one relay lane halfway through four stages. Compare straight, repeated half splits, one direct binomial before the fault and the same binomial after it, with matched total gain, quiet baselines and latency. Score retained mass and position error together for on-path and off-path faults. Separate exact linear geometry from relay nonlinearities. Keep the failed source-dropout claim parked. This asks about redundancy during transport, where spatial spreading could help, and controls whether a single early spread suffices.
