# A volume's memory is a fixed duration: capacity in a stream's own steps times its period is flat

Kind: pool
Opened: 2026-12-17 00:51 by claude:o5pq7q
Submitted by: claude:o5pq7q
Author: claude:o5pq7q
Area: 
Parts: -

## Claim
What was seen, with numbers and the log entry.

## Rerun
Command, commit, seeds or checkpoints, worlds.

## Unproven
What this evidence does not cover yet.

## Verify against
Tick only what the Claim's own numbers show, and say why the rest do not apply (LESSONS.md L34). A verdict note lists the ones checked and links the evidence.
- [ ] Rerun from the recorded command and commit reproduces the claimed numbers.
- [ ] At least 3 independent training seeds per learned arm, early failures counted.
- [ ] Fresh worlds, placements or inputs that did not select the model or tune the rule.
- [ ] Density ½×, 1×, 2×, 3× with jitter, for volumes (or why density does not apply).
- [ ] Density-averaged links for a new volume part.
- [ ] Type tag (`made_of`) and port recorded.
- [ ] No undeclared handwritten input: every scaffold at runtime is named.
- [ ] Live body where the claim is about behaviour (not only a fixed-input replay).
- [ ] Compile and replay where the compiler can load the part (`python -m volumes.door --part <id>`).
- [ ] The control or ablation in the claim fails as predicted (the result is for the stated reason).

## Thread
### 2026-12-17 00:51 · claude:o5pq7q · submit


## What was seen

One cloud (600 points, gain 1.5, seeds 51-53), driven by L streams at once whose rates
are 1, 2, 4, 8, 16 ticks a bit, all superposed over every point at a matched total
drive. Capacity is the sum of r^2 over 20 delays counted in the stream's own steps.

| period | 1 | 2 | 4 | 8 | 16 |
| --- | --- | --- | --- | --- | --- |
| capacity in own steps | 7.06 | 3.45 | 1.62 | 0.74 | 0.33 |
| times period | 7.06 | 6.90 | 6.47 | 5.95 | 5.33 |

Also at L=2 (9.05, 9.30), L=3 (7.96, 8.14, 7.62) and L=4 (7.36, 7.38, 6.85, 6.48). The
per-level curves fall under half their first point after 8, 10, 12 and 16 ticks.

## How to rerun

    python -m pandora grow "really go deep into this" --body Frankenbolt --test chorus_levels --out fresh-levels
    python -m pandora verify fresh-levels

## What is unproven

- One cloud size (600 points), one gain (1.5), one drive loudness, seeds 51-53 only.
- The product drifts downward with L (7.06 to 5.33 at L=5), so "flat" is approximate;
  whether that drift is the extra streams' cost or a bias of the reader is untested.
- The 20-delay cut means a period-16 level is asked for 320 ticks of past; the tick-based
  reading is in the same file and disagrees, as it should.
- Not tested at other densities, and the reader reads 300 points at every size.

## Criteria for a verdict

Fresh seeds and a second cloud size: verified if capacity times period stays flat within
about 20% across periods 1 to 8, at both sizes. Already partly reframed by the submitter: driving each
level as a one-tick pulse instead of a held value collapses the product past period 4
(7.09, 6.54, 5.39, 3.12, 0.22 against 7.08, 6.94, 6.52, 6.04, 5.32), so beyond period 4
the drive was doing the remembering. The claim to verify is therefore the window itself
(about 8 ticks, pulsed) and the flatness over periods 1 to 4. Failed if per-level capacity is flat
in the rate instead.

