# A first physical choice

Use the verified exploration circuit with empty physical memory. Expect
the hive opening, two coverage choices, and ties before the first repeated
observation. Compare each next choice with the same memory minus progress.
If they agree throughout, do not claim that learning changed the behaviour.
The host supplies speed limits, timing and a stop check. Headings are
relative to the device. Rooms, compass bearings and lamp causes are unknown.

## Seven supervised choices

The local hive opened east with adaptation rate 0.5. The first six
decisions matched the same selector with the progress signal removed.
The physical host limited the field table's 30 units to 20 and requested
stop after 0.98 seconds plus callback delay. Each action began a separate
sensor session. East and north refer to local device headings 0 and 270.
Wait used passive observation. All five rolls ended with a returned stop
and four consecutive speed readings below 10 mm/s.

| Session | Choice | Peak mm | Light start | Light end | Without progress |
| --- | --- | ---: | ---: | ---: | --- |
| 12 | east | 36.2 | 49.62 | 52.41 | east |
| 13 | wait | 1.3 | 52.41 | 52.82 | wait |
| 14 | north | 20.0 | 50.39 | 50.26 | north |
| 15 | wait | 0.6 | 50.55 | 50.43 | wait |
| 16 | east | 52.5 | 50.16 | 54.56 | east |
| 17 | north | 39.8 | 49.11 | 50.02 | north |
| 18 | east | 52.0 | 49.81 | 62.84 | wait |

Of 48 readings per trial, the first 37 entered the learner. Start and end
average the first three and last four of that window. Each trial used its
own reference. The remaining samples include the final stop check.

After two visits each, the sampling allowance tied at 1/3. Progress added
+0.03024 to east, −0.00226 to wait and −0.00176 to north. East won. The
cut chose wait by menu order. This shows a causal effect on one decision.
The next east trace was harder to predict. Its RMS error was 7.39, up
from 3.93. Progress compares successive forecasts on the same incoming
trace. It does not imply falling absolute errors across different traces.
Light changes cannot identify a physical cause on their own.

Evidence is in spawn/local/first-body-1. Replaying all seven recorded
prefixes reproduced the choices, memory and unexecuted next proposal.
No compass, impact inference, original BOLT pilot or simulated memories
contributed. Movement direction and duration were bounded by the adapter.

