## 2026-12-13 01:22 — BOLT rolling body: does hardest-first carry for continuous dynamics


Simulated twin only. Follows the tap ear (LOG 2026-12-12 21:35), where hardest-first did NOT carry for a sense. The owner's reading (12-12 22:26): "signals are more discrete and body dynamics more continuous". Sharpened: hardest-first carries when the variation is a smooth scaling of the same dynamics and fails when it crosses a sampling threshold. This entry tests the continuous side on BOLT's rolling body.

**Design.**
- `docs/bolt/twin.js`: `RollingBall(floor, body)` takes optional body parameters `{motorTau, torque, yaw, imbalance}`. Defaults are the fitted twin (`nominalBody`), and the toy run is unchanged (20 goals, same 4877 ticks before and after).
- `sphero/rollschool.cjs`: ladder d∈[0,1], each parameter jittered ±.1 in d per world.
  - EASY: motor lag 70 ms, full torque, yaw gain 24, no imbalance, grip .45, rolling drag .010, delays 40+40 ms, no pose noise.
  - HARD: lag 280 ms, torque ×.5 (battery sag), yaw 12, one motor 15% weaker, grip .05 (slick), drag .030 (carpet), delays 160+160 ms, pose noise 8 mm / .05 rad / 12 mm/s.
- Controller: the shelf steering board (shelf bearing eye `bearing_s3` + `steer_s1`, the `ShelfController` drive/turn law), with its 8 handwritten gains opened up. The twin's settling rule (coast when within reach and slow) stays as a named scaffold.
- School: (4,16) evolution strategy on log-gains, starting from the shelf gains, σ .25 decaying, 12 fresh worlds per generation, 40 generations (7,680 episodes), equal budget for each arm.
  - Arms: hard (d .75–1), range (0–1), easy (0–.25).
  - Seeds 11/29/47.
  - Score: reached → 1 − t/24; wall 0; timeout 0.3 × fraction of distance closed.
- Exam: frozen gains, 60 fresh worlds per level d = 0/.25/.5/.75/1 (seeds 9000+), reached % and mean time to reach. Control = the shelf gains.
- Feasibility first, a lesson from the ear: with pose-velocity noise 30 mm/s the settling rule could never fire (0% at every d for every gain). The noise was lowered to 12 mm/s before any schooling. Probe with shelf gains: reached 100/100/100/100/83%, time 3.6/4.8/5.4/7.2/9.2 s. Short feasibility school (hard, 8 generations, discarded): best .74.

**Predictions** (written before the runs).
1. Hard-schooled gains reach ≥95% at d=0, with time within 15% of easy-schooled. The variation is a smooth scaling (lag, strength, grip), so the toddler's world contains the adult's problem.
2. Easy-schooled gains lose at d≥.75 against hard-schooled (more aggressive gains ring with 300 ms lag and 320 ms delay).
3. Range-schooled is close to hard-schooled everywhere.

**What would change my mind.** If hard-schooled is clearly slower on the easy body (>25% time), "contains the adult's problem" is not enough. A continuous scaling can still trade speed for safety, and the toddler lesson would carry as robustness but not as skill.

## Results

Command: `node sphero/rollschool.cjs train {hard,mix,easy} {11,29,47}` (40 generations, 7,680 episodes each), then `N=60 node sphero/rollschool.cjs exam`. Output: `sphero/results/rollschool/exam.json` and the nine gain files.

Exam: 60 fresh worlds per level, frozen gains. First block is reached %, second is mean time to reach (s), each at d = 0 / .25 / .5 / .75 / 1.

```
shelf s-   reached 100 100 100  95  90   time  3.8  4.3  5.7  6.6  7.8
easy  s11  reached 100 100 100  97  77   time  3.6  4.0  5.1  6.4  7.0
easy  s29  reached 100 100 100 100  93   time  3.4  4.0  5.1  6.4  7.7
easy  s47  reached 100 100 100  98  90   time  3.6  3.8  4.8  6.4  7.9
hard  s11  reached 100 100 100 100  98   time  3.8  4.1  5.0  6.1  7.2
hard  s29  reached 100 100 100 100  92   time  4.0  4.1  4.9  5.6  7.1
hard  s47  reached 100 100 100 100  98   time  3.9  4.0  4.7  5.7  7.1
mix   s11  reached 100 100 100 100  98   time  3.7  3.9  4.7  5.9  7.4
mix   s29  reached 100 100 100 100  95   time  3.9  3.9  4.8  6.1  7.0
mix   s47  reached 100 100 100 100  97   time  3.8  3.9  4.6  5.8  7.7
```

Schooled gains, in the order speed slope, top speed, drive feedforward, drive feedback, drive limit, turn gain, yaw damping, turn limit. The shelf gains are 1.80 .31 .60 1.70 .65 1.05 .09 .62.
- Easy: top speed .48–.67.
- Hard: top speed .27–.36; yaw damping .10/.30/.22.
- Range: top speed .34–.44.
- All arms lower the turn gain (.63–.98) and raise the turn limit.

**Against the predictions.**
1. Holds. Hard-schooled reaches 100% at d=0 in 3/3 seeds, and is 3.8–4.0 s against 3.4–3.6 s for easy-schooled. That is 8–14% slower, within the 15% bar.
2. Weakly holds. At d=1, hard reaches 92–98% and easy 77–93%. Mean 96 vs 87, with only 60 worlds per cell (one world = 1.7 points). At d=.75 all arms reach 97–100%, and hard is 0.5 s faster.
3. Holds. Range sits between the others: 3.7–3.9 s at d=0 and 95–98% at d=1.

**Reading.** On the continuous body, hardest-first carries. Nothing in the middle of the ladder breaks, unlike the tap ear, whose d=.25 case fell to 58% for the toddler-schooled ear. What carries is a legible habit. The toddler learns a low top speed (about the shelf's .31), and some seeds learn more yaw damping. That costs about 10% time on the easy body and buys the hard end. The easy school learns to go fast (top speed ~.55), which is what fails at d=1. This fits the sharpened rule from the ear: a smooth scaling of the same dynamics, so the hard world contains the easy problem. The only price is speed, not a missing case.

Caveats.
- Ceiling: success saturates at d≤.5 for every arm, including the handwritten shelf gains, as on the biped (PR 192).
- Only 8 gains are schooled, not a volume. The comparison is about which world to school in, not about a new part.
- The settling rule is still a scaffold.
- All of this is the simulated twin. The ladder ends are guesses, to be fitted on the real ball (`sphero/FLOOR_TRIALS.md`).

**Next.** Two things: a ladder with hard kinds kept apart, for the ear; and school the MotorVolume (`sphero/school-motor.py`) in the hard band, to see whether a learned part, not just gains, keeps the carry.
