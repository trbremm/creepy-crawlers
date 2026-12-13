## 2026-12-13 04:54 — BOLT held steering can use arrived packets at takeover

Parent audited 480 paired branches from 16 starts. Live and held command sequences always differed yet preserved the same 357 returns. Retry yielded 349 vs 333 with a second zero hold. Seven idle losses and one active loss against steering, 35 wrong retry ticks.

Challenge. Did the shared first steering command need exact current pose or mainly a goal and steering history? Verdict. Substituting arrived pose alone preserved all ideal crossing decisions in the prior and fresh comparisons. Using the controller as it stood at the earlier sample made much larger command changes and lost one fresh return. A previous equal-wheel request by itself lost two. This isolates a useful port, not a fully sensor-driven pilot.

Setup. Same aligned two-knock task, delivered and dropped first commands and 40 or 100 ms dispatch lag, no external shoves. Prior 16 eligible starts reproduced 64 earlier held and zero endpoints exactly. Fresh 24 starts at new angles, noise and strength yielded 16 eligible from seeds 1 and 3. Each supplies four correlated comparisons. Sensor sample tick 155 (3100 ms) is available for wheel execution at 157 or 160 with the old transport/compute/motor budget. Every choice is held five ticks, then normal pilot resumes. No variant can change the preceding trajectory.

Use the actual pinned ShelfController and original signed motor mapping. The pilot creates its new goal at tick 155. Goal, orientation choice and rest were verified identical at takeover. Thus stale-goal age cannot be isolated by merely replaying the old stored goal. Compare its original value to a separately reconstructed goal instead. Resetting to the pre-update shelf at tick 155 removes two or five subsequent update opportunities. Exact stale state and pose reproduced the pilot's native tick 155 command. Replaying all intermediate observations reproduced the current command. Both are privileged diagnostic arms.

Arrived estimates use 1 mm rounded location and 1 degree heading at 150 and 155, with finite differences for velocity and yaw rate. Pose-only changes the current observation but retains exact hidden pilot history. Both stale uses the estimated observation and fresh tick-155 shelf with the actual goal. Sensor-only holds the same reset state with a new handwritten .25 m retreat goal at the estimated position opposite the aligned 150 minus 145 acceleration difference. This arm assumes unit wakefulness, .65 gain and known retreat desire. Its held command has no true pose, hidden goal or channel label. The surrounding pilot still uses 20 ms sensing, ideal pose and persistent steering history before and after the hold. Simple command history repeats the requested first brake regardless of delivery.

| Held pair source | Prior returns / 64 | Fresh returns / 64 | Fresh wheel pairs changed vs ideal | Mean absolute change per wheel | Fresh mean retreat gain vs ideal, mm |
| --- | ---: | ---: | ---: | ---: | ---: |
| Ideal current | 44 | 43 | 0 | 0 | 0 |
| Arrived pose only | 44 | 43 | 56 | 1.48 | +.065 |
| Earlier shelf with exact current pose | 45 | 42 | 64 | 68.23 | -.102 |
| Earlier shelf with estimated pose | 45 | 42 | 64 | 57.86 | +.142 |
| Sensor-only held pair | 45 | 42 | 64 | 54.91 | +.507 |
| Repeat requested brake | 46 | 41 | 64 | 113.97 | -.126 |
| Zero | 41 | 40 | 64 | 113.97 | -6.778 |
| Earlier native command | 45 | 42 | 64 | 63.09 | +.075 |

World 182007 dropped, 100 ms. Ideal [160,-42] ended -.356 mm. Arrived pose with exact history [159,-43] ended -.345. Earlier shelf even with exact current pose [102,47] ended +.459. Reconstructed sensor pair [136,45] ended +.550. Repeating [100,100] also lost world 182023 delivered at 40 ms. The unmodified ordinary pilot without any brake scored 44 fresh and 48 prior across these repeated conditions. Holding the ideal command is a reference for substitution and does not establish a behavioral gain vs ordinary.

Run node volumes/bolt_pascal/arrived_steer.cjs NEW.json and node volumes/bolt_pascal/check_arrived_steer.cjs NEW_REPORT.json. The latter reads preserved results/arrived_steer.json. Saved checks in results/arrived_steer_check.json include lag and delivery groups. Exact prefix and shelf reconstruction assertions run inside the simulation. The heading and locator resolution and delays are synthetic, not device capability claims.

Next question. Does the earlier shelf simply need several recurrent updates on one arrived packet, or does it need the missing intermediate trajectory? Compare one update, two or five additional repeats of the same measured input and causal extrapolated updates from the same history on fresh starts. Respect compute budget and check whether the lost turn sign returns without ideal state. Keep ordinary no-brake results visible.
