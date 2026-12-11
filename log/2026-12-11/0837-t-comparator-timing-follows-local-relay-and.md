## 2026-12-11 08:37 — T comparator timing follows local relay and socket choices


[Fixed protocol](0836-pre-run-t-comparator-timing-through-relay-modes.md). Ran `/workspace/work/motor-venv/bin/python volumes/t_timing_probe.py` on twelve matched seed-density worlds. [Raw traces and linear state matrices](../../volumes/results/t_timing_20261211T073722053998Z.json).

| Simultaneous input timing | Changed-to-tie onset (408 fixtures) | Release from tie (408 fixtures) | Clean fine at tick 24 | Unequal reversal false pulses |
| --- | ---: | ---: | ---: | ---: |
| Baseline | 11 | 5 | 1020/1020 | 0/648 |
| Faster arm | 8 | 4 | 1020/1020 | 0/648 |
| Two stem sections | 12 | 5 | 1020/1020 | 0/648 |
| Faster arm and two stem sections | 9 | 4 | 1020/1020 | 0/648 |

The three-stage arm poles were 0.5 at baseline and 0.25 with the faster local rate. Adding a stem section repeated the 0.5 pole and changed onset by one tick without extending clean release on these fixtures. No arm had another reversal pulse for the extra stem section to filter. The eigenvalues identify the decay change; they do not predict the full readout timing by themselves. Threshold crossing uses the transient response through the cascade and nonlinear junction.

| Fixed six-tick arm skew | Recognized ties at tick 24 | Stable onset among recognized ties (range) | False pulses in skewed reversals |
| --- | ---: | ---: | ---: |
| Unmatched routes | 168/408 | 17–24 | 0/1296 |
| Extension on the earlier arm | 408/408 | 18 | 0/1296 |
| Same extension on the later arm | 24/408 | 23 | 0/1296 |
| Matched routes with faster arms | 408/408 | 15 | 0/1296 |

The extension delays value and presence together. It was wired differently in worlds with opposite fixed path skews. The circuit never detects the earlier arm or learns the match. The test did not cover moving skew, external clocking, noise or gain drift. Stable onset ticks count from the first source change.

The two timing controls could be useful at the neck of a leaky sorting funnel. See the [sorting plan](../../volumes/PLAN_sorting.md#leaky-funnel) for a local sorting proposal with an independent exposure and conservation test.
