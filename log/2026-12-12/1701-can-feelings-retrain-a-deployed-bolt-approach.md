## 2026-12-12 17:01 — Can feelings retrain a deployed BOLT approach?

Base 6b7d3b01. The axis school compares paired simulator outcomes and merges mirrored approaches with equal forward projection. A weaker left motor may make those mirrors feel different. Try a local preference over body-relative angle, range and motion. Start from the trained axis. Collect only consequences of actions actually taken. Time, modeled drive, wall and stone contacts, relief on arrival and exhaustion shape a scalar cost. Stop the trace at a reflex detour. Keep the trained axis on reflex goals and leave the reflex circuits alone.

Prediction: after both choices on repeated short trips, preferred approaches will lower median cost on new seeds relative to school and reversed feelings, without sacrificing arrivals. Look separately at weak left, weak right and ordinary bodies. If reversed feelings do as well, inspect whether mere exploration explains the result. Probe 12 headings at .23 m, then shift the headings slightly. No motor output.

First pass with 15-degree sectors and three test seeds 71,93,127. Totals for trained / preferred / inverted on 36 familiar headings per body were 127.42 / 116.44 / 134.16 balanced, 132.75 / 129.74 / 147.78 weak left, 131.19 / 130.37 / 144.30 weak right. At +4 degrees those became 126.20 / 136.89 / 129.21, 129.45 / 129.33 / 140.45 and 128.93 / 131.61 / 136.08. All arrived. The median prediction failed on transfer. Split into 3-degree sectors and tighten range to 5 cm. Expect fallback at -4 degrees. Check whether +1 still hurts on new seeds 151,173,197. Also check identical contact recovery and exhaustion. This is a conservative boundary picked after the first surprise.

## A preference formed on the floor

In Chrome, disable stones, select Learn from trips and place a target at (.73, 1.18). Repeat twice. The original frame took 3.62 s and 1.43 J. Trying the other end took 2.98 s and 1.50 J. It chose that end again at 3.00 s and 1.51 J. This preference trades a little energy for time.

The [local learner](../../docs/bolt/recall/feelings.js) updates a table over signed bearing, range and forward speed. A handwritten cost adds seconds, .4 per modeled joule, 4 per impact and 12 for interruption. Compare two experienced costs, keep school within .1, revisit the alternative every eight lessons and give new evidence 40% weight. The first decision uses school and the second probes the untried end. Only a completed approach, depletion or reflex handoff pays the trace. Recovery stays with the school. Lessons are session-local and separate from map, startle and drive adaptation. These signals and thresholds are scaffolding.

Run node sphero/check-feelings.mjs. Each body starts fresh, trains twice per heading (11,23) then freezes the preference for evaluation. Each row has 12 headings by 3 fresh sensor seeds in closed loop. Inversion exchanges the experienced costs. All arrived. Scores below are totals, followed by medians in parentheses.

| Body and heading | School | Recall | Inverted |
| --- | --- | --- | --- |
| Balanced familiar | 126.55 (3.534) | 116.77 (3.518) | 133.66 (3.772) |
| Weak left familiar | 132.32 (3.614) | 129.38 (3.614) | 148.18 (4.118) |
| Weak right familiar | 130.33 (3.637) | 129.83 (3.596) | 145.34 (4.048) |
| Balanced +1 | 125.96 (3.463) | 120.19 (3.542) | 128.11 (3.740) |
| Weak left +1 | 128.54 (3.555) | 128.18 (3.450) | 140.59 (4.060) |
| Weak right +1 | 129.14 (3.576) | 132.18 (3.589) | 136.91 (3.990) |

At -4 degrees every decision fell back to school. At +1 weak right still regressed. The improvement in total cost on familiar headings excludes exploration and does not establish a general median advantage. One brush and stone recovery matched commands, midroll counts, retreat, detour and end selection across 429 sampled frames with the same initial choice. A depleted budget also paid once. No physical deployment. Next test whether continuous signed traces shared with pace can predict when a preference should change without disturbing recovery.
