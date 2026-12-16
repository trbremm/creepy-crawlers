## 2026-12-12 18:06 — Meadow attention gates and the high scoring fear miss


[Design](1759-prediction-for-four-meadow-gate-architectures.md) · [Frozen switch prediction](1802-prediction-for-switching-the-frozen-gate.md) · [Reproduction and interfaces](../../decide/ATTENTION_GATES.md) · [Training](../../decide/results/attention_gates/training.json) · [Replay and live scores](../../decide/results/attention_gates/evaluation.json) · [Bias probe](../../decide/results/attention_gates/bias_probe.json)

![Flee curves](../../decide/results/attention_gates/fear.svg)

Four architectures, starts 11, 29, 47. Identical 1,200 batches per start, frozen final weights. Existing ES volume pairs 1-3 are separate references. Each evaluation start sees 64 meadow windows from 48 new recordings and 64 synthetic sequences. One nominal placement and three placements each at half, double and triple density. Pass requires both gates and sources at every placement from 1 to 3 times nominal, RMSE at most .08 and agreement at least .95 outside .4-.6. Listed errors are mean nominal RMSE per gate, pooling sources inside each start then averaging starts. Times are median microseconds per 32-body selector step. Live points average both body seeds, all starts, the same 32 worlds and 120 seconds per world.

| Gate | Flee / rest error | Pass | Microseconds | Points | Caught / starved of 192 |
| --- | --- | --- | --- | --- | --- |
| New volume | .098 / .238 | 0/3 | 511 | 7.484 | 34 / 54 |
| Dense MLP | .013 / .008 | 3/3 | 87 | 8.641 | 23 / 43 |
| Plain attention | .043 / .053 | 2/3 | 336 | 8.177 | 27 / 43 |
| Spatial attention | .137 / .048 | 1/3 | 321 | 8.734 | 44 / 31 |
| Existing ES volume | .047 / .141 | 0/3 | 529 | 7.526 | 28 / 54 |

Half density worst RMSE reached .619 for new and .546 for existing volumes. Only field density varies for fixed-width alternatives. Their field round trip was effectively identity, so density invariance there is geometric. Cutting the fear wire raised mean flee error to .474, .464, .460, .414 and .472 in table order. This does not measure internal lesion resistance. The short school does not establish a general ranking of architectures.

Spatial seed 29 hardly changed its flee output when fear was removed (mean absolute change .0000043), although the rest output changed by .233. In a 2,662-state grid, turning off the distance penalty with weights frozen left flee RMSE at .531 instead of approaching matched plain .065. The runtime explanation failed. With hunger .5, fatigue .9 and held 1, flee stayed near .354 as fear rose from zero to one. The distance rule places the fear field farther from the flee readout.

That checkpoint led both live boards with 10.625 and 10.500 points. Across 64 paired runs it ate 816 items, was caught 23 times and starved 5 times. Matching plain attention ate 675, was caught 12 times and starved 14 times. Food minus five per death rewards this trade. Both gates changed, so the faint fear response alone cannot be credited. Next cross just the two flee outputs with the two rest outputs on fresh worlds. Keep this failure for comparison.

Only the dense model clears the replay requirement across all starts. Preserve the existing shelf. The live board used frozen gates with the existing sensors, latch and motor blend. Four tests passed including running with the teacher disabled. A pre-existing ResourceWarning appeared in library/lib.py when reading hold metadata. No replacement or training in play.
