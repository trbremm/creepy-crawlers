## 2026-12-12 10:39 — BOLT need-to-change isolated reaction results

[Prediction and port acknowledgement](1037-bolt-need-to-change-reaction-prediction.md). This is an isolated comparison of supplied port histories. Three fixture seeds (11, 29, 47), no training, checkpoint selection or motor output.

Run `node sphero/check-bolt-need-reaction.mjs` from the repository root. Add an unused output path to save all input and output rows. The [archived trace](../../sphero/results/bolt-need-reaction-2026-12-12.jsonl) includes 12 runs, each with a 48-tick fresh factorial control and a separate 62-tick alternating history.

| Arm | Smallest matched need gap | Smallest matched cue gap | Highest quiet urge | First fresh transitions | Repeat holds | Reacquisitions |
|---|---:|---:|---:|---:|---:|---:|
| Threshold plus hold | .570 | .570 | .038 | 36/36 | 78/78 | 18/18 |
| Sensory only | .000 | .592 | .861 | 30/36 | 33/78 | 15/18 |
| Need only | .701 | .000 | .799 | 24/36 | 33/78 | 12/18 |
| Threshold without hold | .570 | .570 | .038 | 36/36 | 33/78 | 18/18 |

The threshold scaffold passed all declared bars on 3/3 draws. Its smallest active fresh-factorial urge was .570. At constant high need, fresh low evidence released the urge on the same consumer tick. At fixed strong evidence, falling need released on the same fresh tick and rising need recruited it again. The longest stale burst held the previous urge for 12 ticks (240 ms). The sensory-only control responded to strong evidence at either need. The need-only control responded at high need with either cue. The no-hold control matched the fresh factorial results and moved spuriously in stale bursts.

The reusable [reaction module](../../sphero/bolt-need-reaction.mjs) accepts the directional shortfall producer's `{evidence, fresh}` fields and an independently supplied `need`. The alternating history holds the fresh amplitude of the unchanged input fixed across a reversal. This variant explicitly holds the **output** on stale ticks, so changing need during a gap takes effect on the next fresh sample. A parallel candidate on `codex/bolt-need-reaction` holds sampled evidence and allows need to change the output during the gap. That timing distinction needs a replay with a need reversal during telemetry loss before the action consumer relies on either rule. These results establish the behavior of the reference on the supplied histories. They provide no estimate of real cue pickup, roaming state or recovery.
