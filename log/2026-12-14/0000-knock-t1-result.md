# Knock Twice · T1 timing held

[Prediction](0000-knock-t1-prediction.md) · [Runbook](../../sphero/KNOCK.md)

The original 99e4e9e9 pilot, archived seeds, axial and planar fixtures
passed their full reruns. In the 35 degree nominal arena, seed 1 ended
121.1 mm toward a single knock when hungry and 97.2 mm away when fed.
Two knocks 720 ms apart gave −91.9 mm, or +175.6 mm with history off.
These are simulated projections, not floor distances.

T1 was stationary, battery OK at 3.81–3.82 V. The direct host requested
locator, velocity, attitude, acceleration and gyroscope. No motor commands
were sent. All four pilot recordings contained zero detected knocks.

| Requested ms | Samples | Delivered Hz | Gaps >30 ms | Longest ms |
| --- | ---: | ---: | ---: | ---: |
| 20 | 201 | 39.56 | 56 | 32.10 |
| 20 | 199 | 39.52 | 55 | 46.81 |
| 20 | 199 | 39.52 | 55 | 44.57 |
| 15 | 251 | 49.46 | 13 | 43.61 |

The first run raised the host's short-recording exception. The table
uses its retained timestamps. Later runs report the missed gate normally.
With no pilot or worker, the 20 ms request averaged 25.30 ms and the
15 ms request averaged 20.20 ms with a 43.94 ms maximum. Removing the
pilot did not remove the gaps. The measurements do not localize them
to the device, Bluetooth, SDK dispatch or OS scheduling. The next check
is to compare timestamps at packet arrival and after SDK listener dispatch
on the same packets. Preserve the original timing criterion.

All live knock and wheel tests are pending. The simulated decision split
and passive observation path do not establish physical behaviour.
