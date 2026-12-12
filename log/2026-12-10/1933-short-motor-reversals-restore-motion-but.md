## 2026-12-10 19:33 — Short motor reversals restore motion but repeats cost more

Protocol: [pre-run entry](1608-pre-run-protocol-for-short-motor-reversals.md). Cloud CPU run on base `7767cc555f05b97964597b3d8258271a2a1ecdf6`, Python 3.12.14, NumPy 2.3.5, PyTorch 2.15.0+cpu. Command:

```sh
BEND=leaky FOLLOW=follow_chain_avg_s3 /workspace/work/motor-venv/bin/python library/motor_reverse_probe.py --workers 2
```

[Raw per-world rows and bout records](../../library/results/reverse/motor_probe_20261210T151001250443Z.json), SHA-256 `433b857b65e0b41465a27a46910f2775900a4076d2a40c17f2271d58d20322f6`. The new runner uses the stock `reverse.Bug`, stock scene geometry, and trained ruler gear. Its four hand arms share the same 1.5 s straight pulse. No gait, steer, fixture or shelf part was edited.

**72 matched fresh starts, 360 arm-worlds.** The shared forward prelude yielded 36 initial stalls: four push stalls (A/B/C: 0/3/1) and 32 turn stalls (12/10/10). The wall yielded 0 push and 3 turns, pocket 2 push and 13 turns, wedge 2 push and 16 turns, and open tight 0 of either. The wall usually turned before a sustained stall. The fixed arm's 3/4 push recoveries met the point prediction with very little data. Its 24/32 turn recoveries exceeded the prediction of fewer than half. Coverage for an across-variant push claim failed.

| Arm | Push | Turn | Any recovery | Mean time among recoveries (s) | Mean time with failures capped at observed end (s) | Open reverse starts / worlds | Food / all worlds |
|---|---:|---:|---:|---:|---:|---:|---:|
| Shelf gear | 4/4 | 0/32 | 4/36 | 9.375 | 12.622 | 0/18 | 60/72 |
| Fixed | 3/4 | 24/32 | 27/36 | 3.167 | 5.996 | 0/18 | 36/72 |
| Fading | 3/4 | 24/32 | 27/36 | 3.833 | 6.496 | 0/18 | 37/72 |
| Dopamine | 3/4 | 26/32 | 29/36 | 4.000 | 5.954 | 0/18 | 36/72 |
| Both | 3/4 | 24/32 | 27/36 | 3.685 | 6.385 | 0/18 | 37/72 |

| Arm | Wall | Pocket | Wedge | Bug A | Bug B | Bug C |
|---|---:|---:|---:|---:|---:|---:|
| Shelf gear | 0/3 | 2/15 | 2/18 | 0/12 | 3/13 | 1/11 |
| Fixed | 2/3 | 7/15 | 18/18 | 8/12 | 9/13 | 10/11 |
| Fading | 2/3 | 9/15 | 16/18 | 10/12 | 10/13 | 7/11 |
| Dopamine | 2/3 | 9/15 | 18/18 | 10/12 | 10/13 | 9/11 |
| Both | 2/3 | 9/15 | 16/18 | 10/12 | 10/13 | 7/11 |

Mean motor seconds per induced-stall world, counted after intervention release:

| Arm | Stalled forward | Reverse | Failed reverse | Unscored reverse | Stalled + failed reverse |
|---|---:|---:|---:|---:|---:|
| Shelf gear | 0.083 | 8.292 | — | 8.292 | — |
| Fixed | 4.292 | 5.792 | 3.375 | 0.417 | 7.667 |
| Fading | 5.389 | 5.069 | 2.583 | 0.403 | 7.972 |
| Dopamine | 4.792 | 5.417 | 3.000 | 0.375 | 7.792 |
| Both | 5.514 | 5.056 | 2.542 | 0.472 | 8.056 |

Shelf bouts never supplied the two full forward windows with an identified preceding stall required by the correction score. All 159 shelf bouts are unscored by that rule (121 began without stall evidence from the last completed window); treat the shelf's failed-reverse metric as unavailable. Mixed-direction 0.5 s blocks also do not count as stalled forward. All hand arms had zero starts without stall evidence and all arms reached food on 18/18 open starts. On pocket plus wedge, the shelf reached 24/36 food targets and the hand arms reached 0, 1, 0 and 1 of 36.

**Repeat decisions.** On induced starts, repeat bout counts were shelf 107, fixed 106, fading 91, dopamine 98 and both 88, where a repeat is any bout after the first in the world. Across all worlds, 89 fixed, 68 fading, 79 dopamine and 67 combined bouts were scored as unsuccessful. Signed updates were +53 / −70 / 7 zero for dopamine and +52 / −57 / 8 zero for both. Fading and signed feedback reduced reversing, as predicted, but the added stalled time raised the primary effort metric by 3.99%, 1.63% and 5.07% respectively. Fading and both improved wasted effort in zero of three variants; dopamine improved it only in B. None passed the pre-logged bar. Keeping the combined mechanism added 3.39% effort compared with the better single arm (dopamine) and lost two recoveries.

**Interpretation.** Recovery measures returning to productive forward motion or yaw for one second. It can happen while the animal remains trapped or later re-stalls. The short pulse has no guaranteed relationship to escaping the whole fixture. The comparison tests fading versus fixed retries without a recency trace, so the results cover the particular fading penalty tested here. A forward-only post-prelude arm would be needed to estimate how much of the observed recovery would happen without a pulse.

**Verification.** Cloud assertions checked trigger thresholds, signed yaw, the two-second trace half-life, and both signs of correction-only credit. Raw-data checks checked all 360 rows for matched starts, the same first short bout across hand arms, elapsed-time bounds and per-bout prediction/update arithmetic. Twenty independent arm-world replays (all five arms, one seed from each of the four fixtures) matched the saved rows exactly. The journal and reverse page report the result.
