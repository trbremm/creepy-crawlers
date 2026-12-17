# Spark II.1 and Spark II on Yin

Retrospective, one physical run each. Following L219 compare both light
encoders on identical inputs. L216 suggests holding out future frames
when probing sleep. Use python -m pandora.spark_ii1_compare OLD_JSONL
NEW_JSONL on the two completed window-01 files. The runs have different
durations, histories, sampling rates and lighting. Neither physical
position nor box motion is known. Raw inputs and states stay private.

| Measurement | II | II.1 |
| --- | ---: | ---: |
| Seconds | 872.91 | 1420.35 |
| Frames | 6623 | 9350 |
| Median speed in open mode, cm/s | 4.46 | 4.57 |
| Powered readings below 4 mm/s | 238/6608 | 314/9330 |
| Mean open command | 20.66 | 20.27 |
| Collision messages per minute | 41.31 | 41.44 |
| Longest frame gap, seconds | 0.50 | 3.98 |
| Saturated with fixed encoder | 6543 | 9253 |
| Saturated with adaptive encoder | 17 | 2 |

A duration-matched prefix of II.1 has 206 slow samples of 5824 powered,
4.51 cm/s median, 569 collision messages and a 4.15 m long-axis span.
The full span is 4.93 m vs 1.91 m on II. The new field applied 34 shifts.
On 593 retained addresses after at least ten seconds away, the II.1
map lost to the last 16 measurements on both normalized light
(.09461 vs .07370 MSE) and vertical acceleration (.31825 vs .22566).
The shared delay forecast beat a within-run signed running mean by
5.71% then 4.70%, excluding applied roll. No evidence of better navigation.

The longest slow span on II.1 started at 586 s. Commanded heading changed
from 171 to 0 to 150 degrees during it. A slow span is sampled evidence
only. Gaps of 3.51 and 3.98 s occurred in succession around 1366 s.

Run python -m pandora.spark_ii1_trace NEW_SESSION_DIRECTORY for a separate
frozen replay. Pooled map rest reduced loss from .22526 to .19285 on the
last 96 frames. With correction disabled the corresponding values were
.22526 and .19258. No rest happened during the real run. One tail
cannot establish that sleep helps generally or that a room was mapped.
