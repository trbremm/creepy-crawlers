## 2026-12-11 22:17 — Want gated reconsideration screen fails its accuracy bar

[Pre-run design and fixed body-replay protocol](2215-prediction-for-a-shared-desire-to-try-another.md). School: `python decide/another_way_school.py --seed 1` (and seeds 2 and 3), 600 updates each. Density-averaged [F,P,P] point cloud; first 100 batches 1x, then 0.5x/1x/2x/3x with 0.05 jitter. The two field coordinates are want and externally supplied failure history. The target is their product delayed one tick; no specific action is a target. Synthetic histories are independent of body traces. The labeled product and leaky history are provisional hand scaffolds, not a learned causal model or proof of understanding.

| Independent start | RMSE 1x / 2x / 3x | want-on minus want-off, settled high evidence at 1x | bar |
|---|---|---:|---|
| 1 | .156 / .159 / .160 | .487 | fail |
| 2 | .160 / .162 / .163 | .463 | fail |
| 3 | .193 / .197 / .197 | .378 | fail |

The predeclared RMSE bar was .12 at each density, high-evidence separation at least .4, and positive release. All three failed; no checkpoint is ready. At 0.5x RMSE was .208/.209/.273. These fixed synthetic evaluation histories are a screen, not an independent final test after model selection. No model was selected. Checkpoints and screen results are held under `decide/results/another_way_screen_s{1,2,3}_20261211.{pt,json}` and were not put on the shelf.

Body replay: `python decide/another_way_bug_trace.py` generated six fresh 8-second-maximum forward-only bug B runs, two each pocket, wedge and open tight; the two open runs ended at food after 115 and 162 physics ticks. `python decide/another_way_replay.py` then replayed all three frozen checkpoints on these six histories and on 24 existing far and 24 near tentacle starts. The reaction could not change either body during this replay. Bug progress used distance from the head to the target; tentacle progress used ball-to-mouth distance. Both are privileged simulator measurements, with separately hand-chosen normalization, fed into the same leaky history scaffold. Want is imposed as 0 or 1. No learned goal-progress sense, action memory, changed tactic, causal transfer or outcome improvement was tested.

| Fixed trace group | Mean final history | Want-on minus want-off by seed |
|---|---:|---|
| bug pocket, 2 | .783 | .507 / .472 / .368 |
| bug wedge, 2 | .864 | .501 / .468 / .372 |
| bug open tight, 2 | .121 | .474 / .470 / .347 |
| tentacle far, 24 | .589 | .505 / .475 / .360 |
| tentacle near, 24 | .101 | .030 / .026 / .023 |

The open bug histories show that the checkpoints retain a large want-dependent output even when evidence is low; seed 1's mean output was -.169 at want 0 and .305 at want 1. This violates the intended desire semantics, including nonnegative output. Tentacle near histories contain only 1–3 samples at the 0.2 s replay cadence and cannot serve as settled controls; their small differences are a warm-up artifact. The differential result on far traces alone does not establish a transferable reaction. [Raw body replay](../../decide/results/another_way_body_replay_20261211.json) · [Bug traces](../../decide/results/another_way_bug_trace_20261211.json).

Decision: hold all starts. The next comparison needs a more capable want × evidence port and a held-out test explicitly requiring both low-evidence and zero-want outputs near zero, with realistic timing and no negative urge; longer successful tentacle histories are also required. Only a part that passes these tests should be coupled to existing alternatives and tested live against neutral urge. Failure to pass does not imply the cognitive idea is wrong, only that these point-cloud starts and scaffolds did not implement it reliably.

