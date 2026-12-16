# Can a point grow a valve if it feels being heard?

Owner 2026-12-17 00:28-00:33 Amsterdam: "Can't this be used for valves?", "But yes, run
your experiment", then two uses: inhibiting a reflex while walking, and polarizing flow.

Replay:

    python -m pandora grow "But yes, run your experiment" --body Frankenbolt --test chorus_valve --out chorus-valve
    python -m pandora verify chorus-valve --test chorus_valve

600 points, 3 seeds an arm (31-33), 20 growth episodes, 9,000 scoring ticks.

| arm | links | one-way | polarity | walk2 | score of 40 | own stream | other stream |
| --- | --- | --- | --- | --- | --- | --- | --- |
| directed | 5664 | 33.3% | 0.055 | -1.32 | 17.41 +- 0.23 | 8.95 | 6.44 |
| echo | 5463 | 33.7% | 0.049 | -3.87 | 17.03 +- 0.21 | 9.13 | 6.33 |
| random | 5789 | 32.9% | 0.043 | -9.28 | 16.70 +- 0.16 | 9.05 | 6.57 |
| none | 3600 | 20.3% | 0.042 | -1.38 | 13.56 +- 0.66 | 8.31 | 5.47 |
| full | 7200 | 17.4% | 0.077 | -10.80 | 15.61 +- 0.39 | 9.05 | 6.43 |

`directed` is the two-sense rule: grow towards the least listened-to candidate, and cut a
reciprocal link before a one-way one. `echo` is the one-sense rule of chorus-growth (nearest
free candidate, weakest link). `random` makes the same number of moves on random points and
random candidates. `none` is the sparse start, `full` every candidate open.

## What it shows

- The rule makes valves (19 to 55 an episode, by cutting loops) and the share of one-way
  links does not move: 33.3% against 33.7% for the blind rule and 32.9% for random, which
  makes none. The share belongs to the candidate geometry, not to any rule.
- Growth undoes pruning. The echo is a loop detector, so a quiet point's cure is always a
  return path; cutting a loop this episode means growing one next. A pruner that prefers
  valves cannot win against a grower that wants echoes.
- Polarity 0.055: the valves point every which way. No axis appears on its own.
- Random does not match the echo rule after all. It matches the count but never settles:
  145 opening and 149 closing at episode 20, against 30 and 21 for the echo rule. The
  self-stopping is the rule's, and the chorus-growth entry overstated the tie.
- On two halves hearing independent streams, the own-stream capacity is flat across every
  grown arm (8.95 to 9.13), so a valve bought nothing in this world.

## Predictions

P1 (more one-way links) failed, P2 (fewer short loops) failed except for walk2, P3 (better
own-stream recovery) failed, P4 held, P5 (it stops itself) held. See the prediction entry
of 2026-12-17 00:31.
