## 2026-12-12 22:55 ? Two ways a steady spot can spoil pursuit

[Predictions](2254-vision-check-prediction.md) and [frozen readout and replay](../../fly/rhythm_handoff/vision_check/README.md).

**Fresh live flights.** Six mirrored scene pairs across three flight boards, repeated at three contrast settings, three original and three tied readers. All 648 flights used b1 bearing, s1 cadence and the worker-01 pilot. Counts below are per detector start in seed order.

| Contrast | Original captures /12 | Original missed rises / scheduled | Tied captures /12 | Tied misses |
|---|---|---|---|---|
| Stock .65 or 1 | 12 each | 0/899 each | 12 each | 0/899 each |
| .45 | 9, 8, 9 | 163/928, 287/951, 190/928 | 12 each | 0/899 each |
| .43 | 6 each | 534/973 each | 12 each | 0/899 each |

No extra pulses. Every condition passed 12/12 reject, 12/12 sated and 36/36 safety. Stock scores and event lists matched exactly. Captures shorten light exposure so the denominators differ. At .43 only the six cluttered food flights failed with each original reader. Use tied p1 with b1 and s1 for this tested range. This result does not cover changing ambient light or multiple flashing targets.

**Matched interventions on the old failures.** Original p1 and b1 with its write threshold set to zero. Each cluttered flight reproduced its saved result exactly. The only scene change was removing the steady distractor.

| Scene | Closest with clutter (cm) | Clear capture (s) | First cue difference over 15 degrees (ms) |
|---|---:|---:|---:|
| 2 | 12.69 | 1.6015 | 332 |
| 3 | 12.85 | 1.6025 | 346 |
| 4 | 15.80 | 1.4650 | 293 |
| 5 | 15.56 | 1.4590 | 293 |
| 10 | 15.54 | 1.5700 | 276 |
| 11 | 16.17 | 1.5915 | 276 |

Pulse ticks agreed through each clear capture. All six steering disagreements preceded hunger. Removing the spot caused six rescues in these matched cases. Keep the learned bearing gate. A next test could freeze just the distractor's retinal image to separate its mere presence from its movement across columns.
