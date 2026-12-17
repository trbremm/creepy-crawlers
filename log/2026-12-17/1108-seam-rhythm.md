## 2026-12-17 11:08 — Does pressure need the current rhythm?

Prediction before running from b1bcab35. Intervenability. Lookup L233
points to the constant .5 comparator, L237 to longer delays. Reuse
the [return study](0910-seam-return.md) and its live boundary without
changing the law. This time keep both physical ports in place.

After 8192 ticks at period 16, change spacing to 8 or 32 with no cue.
Keep pulse height 4. Replay the old rhythm's return on the same board,
fast signs and noise, with the same pulse signs where times coincide.
Also hold return source at .5, or cut it. Keep adapting external loads
in every case. The primary check uses a reader fit on a separate history
at the old period. If current pressure specifically helps when surprised,
expect better 16-tick pulse squared correlation than both replay and
constant over the first 1024 ticks for each period on at least 5/6
paired assignments with mean advantage above .01 against each.
Otherwise withhold that claim. I expect near ties based on the previous
mismatch. Check whether refitting at the new spacing recovers late losses.
Keep fast capacity, 32-tick and known-time sign accuracy separate.

### The rhythm changed, the advantage barely moved

[Rows](../../chorus-arrow/rhythm.json) from [the experiment](../../pandora/chorus_rhythm.py).
Run from the root with OPENBLAS_NUM_THREADS=1, NumPy 2.5.4.

    python -m pandora.chorus_rhythm
    python -m pandora.chorus_rhythm_report
    python -m unittest pandora.test_chorus_rhythm pandora.test_chorus_return pandora.test_chorus_outer

Three fresh boards (111–113), two physical assignments each. Each draw
branches from one live checkpoint. All arms receive the same new signals
and noise. Only the return changes. The old tape retains the real fast
stream and common pulse events. It tests stale pulse timing specifically.
Replay of the unchanged schedule reproduced every recorded readout state
exactly in all 12 histories. The first additional pulse changed live gains
one tick later in the intervention test. Cutting pressure immediately
removes its offset too. The constant arm smooths .5 from the same
checkpoint. Pulse energy per tick changes with spacing, so compare within
a spacing. No hive, actor, task reward or reader feedback.

Early means ticks 1–1024 after the change. Late means 1025–8192.
Train a ridge reader on draw 1, ticks 1025–8192 of the original period.
Test it on draw 2. For refit, use the same number of draw 1 samples
after settling at the new period for that arm. Only the measuring
instrument changes on draw 2. Pulse scores are squared correlations
including silence at a fixed lag of 16 ticks. Fast sums 20 lags.

| New spacing | Return | Early | Late | Late refit | Late fast, original reader |
|---|---|---:|---:|---:|---:|
| 8 | Live | .3194 | .2742 | .5170 | 10.41 |
| 8 | Old rhythm | .3175 | .2708 | .5126 | 10.39 |
| 8 | Constant | .3164 | .2746 | .5231 | 10.34 |
| 8 | Cut | .1788 | .1496 | .4490 | 8.94 |
| 32 | Live | .1599 | .1365 | .3181 | 12.71 |
| 32 | Old rhythm | .1621 | .1375 | .3197 | 12.73 |
| 32 | Constant | .1626 | .1368 | .3250 | 12.69 |
| 32 | Cut | .1044 | .0839 | .2972 | 11.70 |

Live beat cut on the primary score in every pairing. It beat old and
constant 4/6 each at spacing 8, then 0/6 and 1/6 at spacing 32.
Neither met the predicted margin. After settling at 8, live beat old
6/6 by just .0033 on average, while constant edged live. No evidence
here that current timing is needed for the gain. This is no equivalence test.

### A signal that the original reader missed

On the exact same live test states, refitting lifted the late score by
.149–.342 in all twelve comparisons. Changing live to stale pressure
moved it by at most .006 with the original reader. At spacing 8, sign
accuracy at known event times rose from 82.1% to 98.8%. Seed 113, fast
port 0, went from 563 to 880 correct out of 896. At spacing 32, the
16-tick lag falls halfway between pulses. Known-time accuracy was already
99.7% and reached 100% despite the low all-tick correlation. At a full
32-tick lag, live reached only 79.2% after refit versus cut at 80.7%.

This is an isolated replay lead. A trained observer can recover much of
the signal. The volume has not learned to choose that observer. Next
fit one reader across mixed spacings and test on unseen irregular timing
without giving it a switch marker. That separates reliance on a specific
rhythm from usable information about individual events.
