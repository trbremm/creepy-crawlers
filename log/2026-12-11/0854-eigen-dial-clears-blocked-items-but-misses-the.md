## 2026-12-11 08:54 — Eigen dial clears blocked items but misses the training gate


[Fixed protocol](0852-pre-run-eigen-dial-sweep-and-frozen-transfer.md). Ran `/workspace/work/motor-venv/bin/python volumes/eigen_dial_probe.py sweep`. [Raw sweep](../../volumes/results/eigen_dial_sweep_20261211T075416485103Z.json) contains 270 dial runs, 60 controls and 108 controlled pulse cases. No pole passed the joint gate.

Before diagnosis: take each wrong release from seed 47's nominal combined-stress stream at rho 0.60 and freeze just the payload transfer at the release tick. Continue feeding the same input and preexisting noise sequence to a copy of that contact state for eight more ticks, and record lane-majority votes. This is a counterfactual on those two events, not a controller change or another attempt at the training gate. Predict both wrong leads will reverse under continued contact.

| Setting | Sustained lead ticks | False pulse trials | Mismatch nominal drained | Skew nominal live completed / wrong | Combined nominal live completed / wrong |
| --- | ---: | ---: | ---: | ---: | ---: |
| Fixed delay | — | — | 216 | 216 / 7 | 216 / 5 |
| rho .30–.40 | 2 | 6/12 each | 216 | 216 / 54 | 216 / 52 |
| rho .45–.55 | 3 | 0/12 each | 216 | 216 / 18 | 216 / 16 |
| rho .60–.65 | 4 | 0/12 each | 216 | 216 / 0 | 216 / 2 |
| rho .70 | 5 | 0/12 | 216 | 206 / 0 | 205 / 0 |
| rho .75 | 6 | 0/12 | 216 | 177 / 0 | 175 / 0 |

All settings unblocked seeds 11 and 47 in nominal mismatch-only conditions and fully drained those streams. The old magnitude leak completed only 79/216 there. The four-tick settings drained all nominal streams, and had fewer wrong exits in aggregate than fixed delay, but missed the per-seed primary bar in seed 47 (two wrong vs one). The five-tick setting had zero wrong releases but completed 68 or 67 items against 72 for fixed delay in some stress streams at cutoff, below the 95% threshold. For the six-tick setting, several nominal skew/combined worlds remained incomplete even after drain.

The [counterfactual replay](../../volumes/results/eigen_dial_wrong_lead_20261211T075453729069Z.json) held both misrouted payloads in the same contacts after their original release. Each had value 0.4921875. Both lost the wrong lead on the very next tick, and the correct side gained a majority one and two ticks later, respectively. The diagnostic used the same saved per-item noise draw by rebuilding the seed and copying relay state after each original wrong release. Four-tick wrong runs genuinely occur in the contact stream even though the one- and two-tick pulses are filtered reliably.

The eligibility gate stayed closed, so no pole was trained and the independent transfer seeds were untouched. Within this motif, rho picks a discrete dwell because a unit majority and hard loss-of-lead reset produce a fixed number of consecutive lead ticks. To separate a four-tick stale lead from a four-tick correct lead, another local signal would be needed. One candidate is a value-arrival confirmation at the receiving seam, analogous to the earlier matched-path and actuator confirmation tests.

Verification: [the sweep rerun](../../volumes/results/eigen_dial_sweep_20261211T075535525417Z.json) reproduced the first JSON byte for byte. The original sorting benchmark also reproduced byte for byte after sharing the neck implementation. All seven exact engine checks passed. The training command returned the expected gate failure before generating any training or held-out trials.
