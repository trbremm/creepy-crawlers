## 2026-12-12 21:16 — Quiet neighbors recover the weak Pascal profile


Replay with python -B -S -m volumes.pascal_probe --summary or omit --summary for [all rows](../../volumes/results/pascal_quiet16.json). [Probe](../../volumes/pascal_probe.py) adds the quiet boundary and paired sign score. Checked all 384 earlier records against the new run, exact match. One frozen relay_avg_s3, deterministic first arrivals, no training or body.

At depth 16 for 1/8192, normalizing the positive minus negative row gave half L1 error 0.000120016 with missing inputs zero and 0.0000000908944 with missing inputs supplied by quiet relays. About 1320 times smaller, exceeding the predicted fivefold change. Single signs still have errors 0.00000454 and 0.00000436. Unit pulse paired error barely changed (0.18173 to 0.18168). The edge explains the tiny signal discrepancy but leaves strong broadening open.

The handwritten split and wiring already give the binomial profile with identity delays. The relay can amplify while approximately preserving it. Next isolate strong compression by attenuating only before each relay and undoing that attenuation on its quiet-subtracted output. Keep this a replay control.
