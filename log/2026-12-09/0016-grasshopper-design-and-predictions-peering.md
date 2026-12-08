## 2026-12-09 00:16 — Grasshopper: design and predictions (peering range school, jump board)


Owner's request (thread "Build a jumping grasshopper", 12-08 23:08): "A grasshopper!". Its signature skill is the aimed jump. Code in `hopper/`.

**How a real grasshopper aims a jump.** Locusts and grasshoppers judge the distance of a landing target by **peering**: they sway the
head from side to side and use the motion parallax (Wallace 1959; Collett 1978; Sobel 1990). The jump itself is a catapult: the hind-leg
extensor loads a spring while the flexor holds the tibia (co-contraction), and a trigger relaxes the flexor. The stored energy sets the
range; the take-off angle is near 45 deg. At 45 deg the range is v²/g, so **range is proportional to stored energy**: charging is linear.

**Probe of the shelf eye under sway (done before this entry, /tmp probes, not kept):** mirror-paired bearing eye `chi_mirpair_s1..3`,
N = 24 columns, target blob (0.4 m leaf) at 2-10 m, head swaying +-0.6 m sideways. Read the arrow's y at the two sway extremes. With a
fast sway (16-24 eye ticks a period) the eye lags and the reading depends on where the blob sits between columns. With 72 eye ticks a
period the y-difference is monotonic in distance in 3/3 seeds; the best 1-D map from |y difference| to distance (fit on 150 random
scenes, offsets +-0.25 rad) has median error 0.51 / 0.25 / 0.35 m (90th percentile 1.6 / 1.0 / 1.1 m) for seeds 1 / 2 / 3. N = 32 was
worse (0.95 / 0.31 / 0.39). So: N = 24, sway period 72 physics steps (1.44 s), y difference. That is the floor a range part can reach
from one reading.

### The board (all frozen shelf parts except one new school)

| Stage | Parts | New? |
|---|---|---|
| walk + steer | the library bug at 3 segments (6 legs): clock ring, wave chain, cord relay, leg cells, Seer (bearing + steer) | shelf |
| peer: eye | `chi_mirpair_s<k>` bearing eye, N = 24, stepped every physics step (20 ms) | shelf |
| peer: memory | `relay_avg_s3` chain as a **delay line** (bearing y enters the head, comes out half a sway later), brain tick = 3 physics steps, sway = 24 brain ticks | shelf part, new use |
| peer: parallax | arrow adder `sum_avg_s1` with a half-turn seam: Δ = y(now) − y(half a sway ago) | shelf |
| **range** | **new cell [F(Δ, 0), P, P]**: arrow x = range code c = (d − 6 m) / 5 m, read at the sway extremes | **new school** |
| charge | arrow adder: c(range) − c(spring) → extensor drive; trigger when ≤ 0 | shelf |
| catapult, ballistics, sway motor, shore stop, turn-in-place | hand physics / hand sequencer (probe for a later "decide" school) | hand |

**The range school** (`hopper/range_school.py`). Its inputs are what the board gives: scenes rendered for the frozen eye seed k, run
through the frozen relay and adder (density 1 and 2 upstream), Δ sequences cached; the range cell is schooled with averaged links at
density ½×–3× (300 steps at 1× first), loss only within ±2 brain ticks of the sway extremes, target one tick late. Range part seed k
stands on eye seed k (like the medulla on its lamina). Distances 2-10 m, offsets ±0.25 rad. 3 seeds (k = 1, 2, 3).
Bar: median absolute range error ≤ 0.6 m and 90th percentile ≤ 1.5 m at 1×-3× (island radius 2.5 m: a jump within 1.5 m lands).

**The world** (`hopper/pond.py`): a pond with 7 islands (discs of ground, radius 2.5 m) whose edges are 1-6 m apart; one leaf at a time
on another island (20% on the same one); 90 s per world. Walking off an island = splash (5 s lost, back to the shore). Score: leaves eaten,
jumps, splashes, landing error.

Arms: **hand range** (true distance, exact sums), **parts** (eye -> relay -> adder -> range -> adder; 3 seeds), **no peering**
(always the mean jump, 6 m), **walker** (never jumps).

**Predictions** (written before running):
1. Range school: 2 of 3 seeds meet the bar (cells lost precision under averaging before; the adder did not). Seed 1's eye is the worst.
2. In the pond: parts eat ≥ 70% of the hand-range arm's leaves, splash in ≤ 25% of jumps (hand range ≤ 10%); no-peering splashes
   in ≥ 40%; the walker eats only same-island leaves (≤ 20% of the hand arm).
3. ½× density will fail (as in every eye part).
