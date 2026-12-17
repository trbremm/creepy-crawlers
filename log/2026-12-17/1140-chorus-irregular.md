## 2026-12-17 11:40 — Chorus without a rhythm cue (#608)

Prediction before running from 83267501. Intervenability. Lookup L233
and L164 suggest holding activity fixed and changing the reader. Reuse
the rhythm replay's live Boundary, ridge and targets. Fly rhythm expects
events, which are forbidden here. I expect pooled regular training
(8, 16, 32) to beat period 16 alone on irregular gaps at lag 16.
Require mean squared correlation gain above .01 and wins on at least
5/6 port assignments. Apply the same rule separately at lag 32.
Credit local history at either lag only if it clears that bar against
pooled, frozen and shuffled at that lag. Expect little gain.
Report fast cost and known-event signs separately.

Fresh boards 121–123, both port assignments. Fit per board as before,
with equal training ticks. Hold out draw 9 with gaps uniform 7–12
and 23–35 in alternating 1024-tick blocks after a regular prefix.
Try a local running mean of absolute activity (64 ticks), multiplying
each site's activity by its prior trace as an extra ridge feature.
Freeze at the last prefix trace or permute test trace rows together.
Check exact continuation across the change. This tests a supplied
receiver rule on replay. No learned plasticity or creature claim.

### Pooling helped at 16 ticks. History missed the margin.

| Reader | All ticks 16 | All ticks 32 | Sign 16 | Sign 32 | Fast |
|---|---:|---:|---:|---:|---:|
| Original | .13146 | .00301 | 92.03% | 56.98% | 11.998 |
| Pooled | .18879 | .00260 | 96.00% | 57.36% | 12.038 |
| Local history | .19821 | .00597 | 95.91% | 61.47% | 12.164 |
| Frozen | .17082 | .00126 | 93.81% | 53.12% | 11.789 |
| Shuffled | .16452 | .00148 | 93.99% | 54.85% | 11.604 |

Pooling gained .05734 at lag 16 (6/6) and lost .00041 at 32 (2/6 wins).
Local history beat frozen and shuffled at 16 by .02739 and .03368
(6/6 each). Against pooled it gained .00942 (5/6) and .00337 (6/6)
at 16 and 32. Neither clears .01. Withhold online adaptation credit.
Fast capacity rose .040 with pooling and another .126 with history.
All six restarts matched exactly. These are paired replays on three
boards, with two wirings each. No live creature or independent verdict.

### Reproduce

From the repository root with NumPy 2.5.4 and OPENBLAS_NUM_THREADS=1

    python -m pandora.chorus_irregular
    python -m pandora.chorus_irregular_report
    python -m unittest pandora.test_chorus_irregular pandora.test_chorus_rhythm pandora.test_chorus_return

[Runner](../../pandora/chorus_irregular.py) and [paired counts](../../chorus-arrow/irregular.json).
Mendel grows the same 600-site board per seed. Pandora runs live
pressure with amplitude 4 pulses. Each fit gets 7168 ticks after
discarding at least 1024. Original uses draw 1 at 16. Pooled and
adaptive use 2390 ticks there plus 2389 each from draws 4 and 5
at 8 and 32. The extra draws could themselves help. Next compare
three period-16 draws with the same allocation. Board-specific fits
test new streams on fresh boards, without transferring weights across
boards. Gap bounds depend on the block where each gap starts. The
first test pulse is at the boundary. Pulse energy per tick varies.

Score all 8192 ticks after the 8192-tick prefix, retaining delayed
prefix targets. Average squared Pearson correlations across assignments.
Fast sums delays 1–20. Sign percentages pool correct counts only at
known delayed events. They cannot establish event detection.
Shuffling uses the whole test tape offline as a destructive control.
Freezing and shuffling retain adaptive weights. The adaptive fit has
twice the features. Its 64-tick trace is supplied by hand, with no
switch, labels, schedule, hive or feedback during replay. Restore
checks serialized Boundary and trace state 37 ticks before the switch,
using identical external inputs, noise, recipe and fixed weights.
