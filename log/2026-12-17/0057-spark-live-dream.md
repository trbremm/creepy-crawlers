# One dream from the first adaptive run

L216 suggested comparing equal replay budgets and testing a timing change.
Reuse spark_rest.batch and the native recall sheet. Expect priority to help
recent predictions. Losing to uniform on older traces argues against promoting
the fork. This is a private checkpoint audit on fixed inputs.

Run python -m pandora.spark_live_dream RUN_DIR EARLIER_JSONL BOX_JSONL with
the fresh-sheet first session and the two preceding partner recordings in
chronological order. Raw files and child stay private. Verify a fresh worker
reload, unchanged ticks and equal budgets. Reconnect with empty transient
history and freeze writes. Score each forecast against the next available
signed sensor changes, skipping missing targets and applied roll. These are
fixed end-state forecasts, unlike the earlier online learning score.

| Frames | Targets | No rest MSE | Uniform MSE | Priority MSE |
| --- | --- | --- | --- | --- |
| 3138 | 62780 | .07704393 | .07700862 | .07703358 |
| final 65 | 1280 | .04478262 | .04460990 | .04468081 |
| 4903 | 98072 | .05149784 | .05131704 | .05172383 |
| 469 | 9400 | .08543468 | .08540326 | .08555411 |

The 64-entry buffer contained only the end of the run. Priority chose ticks
3113, 3076, 3077, 3106, 3097, 3126, 3112 and 3137, all within 8.49 sensor
seconds of the end. Replay changed forecast weighting, advanced no sensor
ticks and consumed the buffer on the fork. The earlier bursts were unavailable.
Uniform narrowly won these comparisons. The tail overlaps training and the
full recording. Neither older recording is a fresh physical trial. No
conclusion about future movement or general benefit from one checkpoint.
