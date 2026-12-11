## 2026-12-11 17:19 â€” Local BOLT recall switches on cue but misses early grip recovery


The [pre-run prediction](1716-prediction-for-learning-bolt-recall-on-a-curved.md) passed for the isolated replay school in three of three initializations. Generalization to a continuously rolling body depended on which direction grip changed.

| Held-out replay, 120 per seed | Stateful local learner | Same network, current only | Frozen Gaussian reference |
|---|---:|---:|---:|
| Correct after two fresh contradictory samples | 360/360 | 360/360 | 360/360 |
| Correct throughout the following six missing ticks | 360/360 | 0/360 | 0/360 |
| Opposite single cues followed by six identical missing ticks, both recalls correct | 360/360 | 0/360 | 0/360 |

Normalized activity of at least 0.75 at the correct receiving socket counted as confident. Every stateful run held the original memory across the first gap, switched on the first contradictory sample and passed the full second gap (120/120 for each seed). Both controls could identify the new memory from a present cue. Their loss of the old memory in the first gap also explains the zero score on the combined hold-then-switch metric in the archive. Tests of missing input extend from four training ticks to six exam ticks. Expiry over longer silence was outside this school.

Each branch runs the same eight-unit nonlinear matcher and learned update gate, receiving its own stored key, measured acceleration and presence. Local state carries its previous output. Training supervises branch identity using paired stroke episodes; the correct label during silence is the last delivered episode. It optimizes only the 43 shared coefficients of this input stage, on 320 sequences and 4,500 updates per start. The current-only control uses the same parameterization with its previous state reset at each tick. Frozen outcome records come from the earlier paired drive/coast experiment. A common sensor offset applied to both keys and readings tests recall across offsets. Acquisition powers, pool seeds and stream schedules change for the exam. Multiple streams draw from a common bank of sampled strokes; these are repeated exams of three independent fits.

The original tree transport, arena and motor are reused directly. Reversing the key order reversed receiving activities exactly on every tested tick. Following the final silent interval, the frozen motor in 360/360 stateful replays was closer to the reference for the newly recalled outcome than the stale reference. Swapping the two outcomes after an identical motor warmup moved all 360 closer to the opposite reference. Pose was fixed to isolate the motor port; the rolling transfer below scores the observer with open-loop drive.

| Continuous BOLT floor transition | Correct before and within two post-change samples | Correct on final delivered sample |
|---|---:|---:|
| Firm to slick | 72/72 | 72/72 |
| Slick to firm | 0/72 | 55/72 (15, 19, 21 of 24 by seed) |

Here the floor changes while the ball rolls, with independent noise, nine drive powers and eight transition times. The packet stream continues without a reset or explicit change cue. All 144 stateful runs had the correct old memory immediately before transition. Restored grip produced median forward accelerations of 4.29 and 4.28 m/s² on its first two new samples. The firm launch keys were about 0.93–0.96 m/s². Grip loss produced 0.18 and 0.17 m/s², close to the slick launch examples. The early recovery miss exposes a gap between learning the replay evidence and recognizing the real transient. A later school could explicitly teach recovery strokes and distinguish an unfamiliar transient from silence.

Run `node sphero/school-tree-recall.mjs` to fit the three seeds and execute both exams. Supply a fresh .json.gz path to save [weights and full exam traces](../../sphero/results/bolt-tree-recall-exams-2026-12-11.json.gz). [School implementation](../../sphero/school-tree-recall.mjs).
