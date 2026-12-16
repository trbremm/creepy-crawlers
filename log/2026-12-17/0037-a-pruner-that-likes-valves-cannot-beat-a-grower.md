## 2026-12-17 00:37 — A pruner that likes valves cannot beat a grower that wants echoes

<!-- Lookup for this title (python lookup.py <words> for more):
  reflex L117 (you changed added line matches ~grow|molt|prune) At growth, carry what the small self learned only where it differs from the grown genome, then practise: in the live bug (½x → 1x leg) that gate reached the learned-at-1x ceiling i
  reflex L208 (you changed pandora/chorus_valve.py) A walking toddler bypassed its intended brain. **Do:** swap the hive choice, cut communication in the developed genome and disconnect the field. Check delivered motor forces and po
  reflex L233 (you changed volumes/chorus_valve.py) Being at the edge did not keep information: in a quiet/loud world one steady gain beat 12 harmonic and homeostatic gain schemes at 1k-16k points; moving moiré removed the switch di
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


Predictions: `log/2026-12-17/0031-prediction-can-a-point-grow-a-valve-if-it-feels.md`.
Evidence: `chorus-valve/README.md`, `chorus-valve/valve.json`.

    python -m pandora grow "But yes, run your experiment" --body Frankenbolt --test chorus_valve --out chorus-valve
    python -m pandora verify chorus-valve     # reproduced 5

600 points, seeds 31-33 an arm, 20 growth episodes, 9,000 scoring ticks, no reader and
nothing outside inside the growth loop.

## The second sense

A point already feels its own echo, `diag(J^n)`, as the autocorrelation of its state
while babbling. That counts round trips, so a link it only sends on is invisible to it.
The new reading is `heard[i]`, the total open weight leaving i, which lives on its own
sending side and needs no loop and no other point's state. With it:

- echo too quiet -> open the free candidate that is **least listened to**;
- echo too loud -> close, among the weakest, a **reciprocal** link before a one-way one,
  which turns a two-loop into a valve.

`volumes/chorus_valve.py`, `mendel/chorus_valve.py`, `pandora/chorus_valve.py`.

## Results

| arm | links | one-way | polarity | walk2 | score of 40 | own stream | other stream |
| --- | --- | --- | --- | --- | --- | --- | --- |
| directed | 5664 | 33.3% | 0.055 | -1.32 | 17.41 +- 0.23 | 8.95 | 6.44 |
| echo | 5463 | 33.7% | 0.049 | -3.87 | 17.03 +- 0.21 | 9.13 | 6.33 |
| random | 5789 | 32.9% | 0.043 | -9.28 | 16.70 +- 0.16 | 9.05 | 6.57 |
| none | 3600 | 20.3% | 0.042 | -1.38 | 13.56 +- 0.66 | 8.31 | 5.47 |
| full | 7200 | 17.4% | 0.077 | -10.80 | 15.61 +- 0.39 | 9.05 | 6.43 |

Per episode, `directed`: 385 grew / 56 pruned / 55 valves made at episode 1, down to
30 / 21 / 19 at episode 20. `echo`: 385 / 56 then 35 / 18. `random`: 385 / 56 then
**145 / 149**, still churning.

## What it says

**P1 failed, and that is the result.** The rule does make valves, dozens an episode, and
the share of one-way links is the same as in the arms that make none. The share is a
property of the candidate graph (a point's 12 nearest neighbours do not nominate it back),
not of the rule. Growth undoes pruning: the echo is a loop detector, so a quiet point's
only cure is a return path, and cutting a loop this episode means growing one next. A
pruner that prefers valves cannot win against a grower that wants echoes. To polarize,
the **grower** must prefer direction.

**P3 failed.** On two halves hearing independent bit streams, own-stream capacity is flat
across every grown arm (8.95 to 9.13 of 24) and cross-talk is flat too. A valve bought
nothing in a world this simple. P2 held only for walks of length 2.

**Polarity is zero** (0.055, where 0 is every which way and 1 is an axis). The valves the
rule does make point in no common direction, so the heading of PR 428 does not grow by
itself from local listening.

**A correction to the chorus-growth entry.** I wrote there that matched random growth tied
the echo rule. It matches the link count, not the behaviour: random never settles (145 and
149 moves at episode 20 against 30 and 21), so the self-stopping belongs to the rule. On
the score the three arms are 17.41 / 17.03 / 16.70 with spreads of about 0.2, so `directed`
is ahead of `random` by about three spreads on 3 seeds; I am calling that a lead, not a
result, because nothing structural distinguishes the arms.

## Next

The owner's two uses both need the grower to carry direction, not the pruner: a reflex gate
(the rhythm must reach the reflex and not the other way round) and polarized flow. The
cheapest version is a growth drive that is not the echo at all, for instance growing where a
point's input is **predictable but absent**, which a one-way link can satisfy. The owner also
asked for overlapping rather than independent streams, which is the world where keeping two
things apart by direction could pay.
