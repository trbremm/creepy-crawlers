## Can an existing phase-marked seam qualify a frozen forecast?

Prediction before running. The frozen projection gets the wrong direction for a short window after a reversal. Try the paired-rail phase marker from the receiving seam on main. Send a polarity on the same path as the inputs and carry it through two frozen copies of the arrow adder. Their mean supplies the projection, and their difference supplies the phase cue. Compare immediate acceptance and a two-tick wait with paired and deliberately split paths. When waiting, keep the observed position. Measure wrong-direction releases, first-release age, transition error, and steady-state error. An advantage should persist with an added two or four input ticks. If the split marker works just as well, the experiment has not isolated the value of carrying phase beside payload.

Replayed 864 fixed cases, crossing 32 reversals, three angle seeds, three field-adder seeds and three input delays. Every arm saw the same cases. No parts were trained or rescaled. The paired and split arms use the receiving seam's 0.25 phase amplitude and 0.10 boundary. The split arm bypasses the common input path but writes through its own identically weighted pair of adders.

| Extra input lag | First release pointing backwards, immediate | Two-tick wait | Matched phase | Split phase |
|---|---:|---:|---:|---:|
| 0 ticks | 288/288 | 0/288 | 0/288 | 288/288 |
| 2 ticks | 288/288 | 288/288 | 0/288 | 288/288 |
| 4 ticks | 288/288 | 288/288 | 0/288 | 288/288 |

Matched phase released at about 2, 4 and 6 ticks, tracking the input lag. The first-eight-tick error at extra lag 4 fell from 0.325 with immediate release to 0.167 with matched phase. The silent marker released zero forecasts. The phase gate confirms a fresh write rather than predicting the reversal sooner. The bench provides a write marker and a separate observed-position fallback. It tests one abrupt reversal per replay. Continuous streams, overlapping writes and independent loss are outside this result.

Run `node volumes/frozen-anticipation-timing.cjs /tmp/frozen-timing.json`. [Raw inputs, phase and errors](../../volumes/results/frozen-anticipation-timing-2026-12-11.json.gz).
