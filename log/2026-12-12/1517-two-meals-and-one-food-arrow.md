## 2026-12-12 15:17 — Two meals and one food arrow


[Prediction](1512-prediction-for-a-listening-meadow-bug.md) · [Play](https://trbremm.github.io/creepy-crawlers/decide/?listen=1) · [Per-start measurements](../../decide/food_attention_fresh.jsonl)

Base ce8ec613. Run node decide/check_food_attention.cjs --eye for the fixed probe or node decide/check_food_attention.cjs 21 12 for both the probe and live starts. Check the original router with python ribbon/tree/check_listening.py in a Playwright environment with Chrome.

## Where the directions merge

At 2 m, 24 rotations on each of three boards, 40 repeated frames each. Raw ring peaks locate the single food and both paired foods within 15 degrees in every case. The calibrated frozen food vector points within 15 degrees of the single food in 72/72. With meals at plus and minus 65 degrees it points near either in 0/72. These are repeated orientations of a symmetric scene. The arrow cannot tell the body about two separate choices. This probe cannot distinguish loss in the recurrent eye from loss in its final vector sum. The world still supplies separate food and danger rings.

## Live starts on three dial boards

Days 21 through 32 per board, effort ground, same initial conditions across eyes. Movement changes the next retinal input. Later random draws can diverge. First meal within 60 ticks out of 36 starts. Each cell gives successful starts / total meals. Blink hides the food signal on the last three ticks in ten.

| Scene | Full | Instant | Phase only | Tree |
| --- | --- | --- | --- | --- |
| Fork blinking | 36 / 42 | 20 / 21 | 30 / 35 | 35 / 36 |
| Fork steady | 36 / 39 | 34 / 39 | 32 / 37 | 34 / 37 |
| Ordinary blinking | 31 / 45 | 17 / 22 | 23 / 31 | 26 / 38 |
| Ordinary steady | 35 / 51 | 31 / 41 | 26 / 33 | 28 / 35 |

On blinking forks the tree took the first bite sooner than full in 32/36 pairs. Median time to first bite was 2.1 s versus 3.0 s with misses ordered last. Full still ate more. Keep the tree optional. No whole-day survival or general vision claim.

## What supplies the behavior

One seven-hop traversal per body tick. The actual arriving leaf opens a 60-degree world window on the 24 food columns using the exact heading. The frozen router and counter are the firefly toy's first pair across all boards. Brightness above .15 ticks the counter up. Below .03 relay level the scan advances 49 leaves. Instant bypasses the counter. Phase only keeps the direction but blanks misses. Tree also stores the last glimpse and rotates it by whole columns through misses. This handwritten snapshot compensates for yaw and ignores translation. A learned replacement must take only retinal signals and turn information, retain short glints appropriately, release stale views and match or improve live feeding across both scene types. The danger ring, brain and motor ports are unchanged.

The independent reviewer checked default behavior against the base on 3,143 ticks and found a floating-point boundary issue in the new aperture. Including both endpoints consistently passed 24 rotation checks. The live results were identical after the fix. Chrome verified four modes and the dark sample. The original listening tree retained its 402-tick and 316-sample matches.

## Follow-up before the vector sum

Reconstructed the 24 mirror-averaged column outputs from the frozen eye states and subtracted a matching empty ring at frame 40. Score the strongest positive local peak for one meal or the strongest two for pairs, requiring a peak within 15 degrees of each bearing. The number of meals is supplied for scoring. The isolated probe locates 72/72 single meals at 2 m, 72/72 pairs at 2 and 2 m, 72/72 at 2 and 3 m, and 24/72 at 2 and 4 m. A single arrow discards recoverable information on the equal fork. The weak target can already lose its place before that sum. This diagnostic uses known counts and fixed frames and does not drive the bug.
