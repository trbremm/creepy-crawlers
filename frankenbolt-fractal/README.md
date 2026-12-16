# The stem at the present

[Prediction](../log/2026-12-16/0000-t1-fractal.md) | [Genome reader](../mendel/fractal_t1.py) | [Volume](../volumes/fractal.mjs) | [Results](results.json)

    earlier                                             later
    8 <- 4 <- 2 <- 1  ---- shared junction ----  1 -> 2 -> 4 -> 8
                                 |
                                stem

This experiment interprets the two directions as time. Half a second on either side of the present, three levels of forks on each side. Each half uses its own learned 48-site prediction field and plastic curved router. The stem receives their mean at the next tick alongside the original immediate forecast. The stem's own delivered motor copy starts the future side. The most recent previous motor copy starts the past side. Both receive sensed acceleration and internally integrated velocity. No velocity sensor is wired in.

The first step estimates a neighbor in time. Successive forks turn the imagined motor copy by plus or minus 45, 22.5 and 11.25 degrees. Each edge holds that copy for eight 20 ms predictions, advancing the estimate with the later endpoint acceleration and the appropriate time sign. Each fork mixes its own estimate equally with the mean of its children. The same field is reused down a side. Only real experience updates its weights. The angles and branching pattern are supplied by the genome. No branch is selected as a plan.

## Three noisy ten-second lives

All 57 pulses produced eight distinct terminal vectors per side. All 114 root routes arrived. In a four-tick replay from each pulse, hold the sensations and motor copies fixed. Removing either side changed a motor request every time. Median peak changes were 0.106 mm/s for the past and 0.126 mm/s for the future. Keeping only the two one-step roots changed all 57 too, by a median peak of 0.099 mm/s. Restoring both signals reproduced every tested request exactly.

Peak position separations from the previous single-tree twin were 0.080, 0.305 and 0.153 mm on seeds 11, 29 and 47. That comparison also changes the imagined action sequences. It cannot isolate the effect of depth on a live trajectory.

Pooled one-step acceleration vector RMSE was 0.0455 m/s^2 backward and 0.0390 forward. Repeating the current sensation gave 0.0943. The reverse prediction was scored before learning its target, using an estimate that already contains integrated history. The tips are hypothetical alternatives. Their accuracy and any benefit from ranking branches remain open.

All midpoint reloads and fresh runs matched with the hive disconnected. Simulation only. Each compressed trace holds all forks, motor probes, sensor history and final states.

    python -m pandora grow "Grow the imagination like a fractal in both directions. The stem connects to the middle" --body Frankenbolt --test fractal_t1 --out frankenbolt-fractal-fresh
    python -m pandora verify frankenbolt-fractal
