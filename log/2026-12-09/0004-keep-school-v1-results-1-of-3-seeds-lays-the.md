## 2026-12-09 00:04 — KEEP school v1 results: 1 of 3 seeds lays the spiral (8/10 at 1x); v2 started


Follows LOG 2026-12-08 23:39 (design and predictions). Cloud container, 4 cores.

**Run.** `SEED=1..3 STEPS=3000 python spider/keep_school.py` (3 rounds x 3,000 steps; 12 frames per round; round 0 by the teacher with
steer noise 0.04, rounds 1-2 by the part). About 9 minutes per seed. Then
`PARTS=hand|keep_avg_s1|s2|s3 python spider/keep_eval.py` (frames 500-509, fresh; radii identical across arms; spiral at density
0.5, 1, 2, 3 with jitter 0.05) and `python spider/keep_summary.py` -> `spider/results/keep_summary.json`.
A **good web**: >= 4 laps (reaches the hub zone), no self-crossing, every spacing on a radius >= 0.2 m.

Code changes on the way: windows need sequences longer than the window (the first run crashed in its final 300-tick test and lost
the parts; the parts are now saved before the test, and the test uses 100-tick windows). Note: a `git stash -u` during the runs
deleted the open log files, so the per-step loss lines are only in the result JSONs' `hist`.

**Numbers.**

| keeper | RMSE to teacher (late 1) | good webs 1x | 0.5x | 2x | 3x | spacing (full webs, 1x) |
|---|---|---|---|---|---|---|
| hand rule | 0 | 10/10 | - | - | - | 0.48-0.51 m, CV 0.05-0.11, 0 crossings |
| keep_avg_s1 | 0.19 | 2/10 | 0/10 | 0/10 | 1/10 | 0.46 |
| keep_avg_s2 | 0.10 | **8/10** | 2/10 | 5/10 | 6/10 | 0.45-0.51, CV 0.05-0.38 |
| keep_avg_s3 | 0.18 | 2/10 | 1/10 | 0/10 | 0/10 | 0.51-0.52 |

**Against the predictions.** RMSE <= 0.10 in 3/3: no (0.10 / 0.18 / 0.19). Webs >= 9/10 in 2 of 3 seeds: no, 0 of 3 (s2 8/10).
2-3x within 20% of 1x: only s2 comes near (5-6 of its 8). 0.5x worse: yes. So the cell is like the averaged seek cell: it learns the
shape of the rule but not precisely enough, and a spiral is unforgiving, because each lap follows the last one, errors are copied inward.
Failure mode (s1, s3): the spiral ends after a few glue points; the spider crosses the frame on the first lap (steers right too hard
where the frame turns) or crosses its own last turn.

**Odd.** The DAgger rounds by the part produce little data: rollouts end when the spider leaves the frame, which for s1 happened in
7 of 8 frames of round 1 (data grew 8 -> 9 spirals). DAgger never saw much of its own mistakes.

**Next (running): v2**, `VER=_v2 ROUNDS=4`, teacher-mixed DAgger: the part always runs, but on a share 0.5 / 0.25 / 0.1 of the ticks
(rounds 1-3) the teacher's steer is acted on, so the part's errors are visited without the rollout ending at the frame. Seeds 1-4.
Prediction: more seeds reach >= 9/10 at 1x (2 of 4), RMSE still 0.10-0.15.
