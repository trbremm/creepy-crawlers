# Tentacle branch log

Entries written on branch `tentacle` between 2026-12-03 and 2026-12-06 (the reviewer's cloud sessions), kept apart from `LOG.md` when the branch was merged into `main` on 2026-12-06. Unchanged text.

# Parallel line of work: Claude project thread "Plan lobe integration and tentacle creature" (branch `tentacle`, from main 0775fcb)

## 2026-12-03 ~16:00–16:10 local (UTC+1): Stage 0 one-sidedness check of every skill brain; MuJoCo hanging tentacle built and checked (owner: "yes" to Stage 0 + tentacle physics; "tentacles fixed on a ceiling, side view, dangling to gravity ... grab food that passes beneath"; "leverage from simple physics engines")

### One-sidedness check (`walk/sidecheck.py` → `walk/results/sidecheck.json`; no training; dot body; 200 test worlds, each run as is and mirrored left↔right)
A left-right symmetric brain gives exactly the mirrored path in the mirrored world, so every difference within a pair comes from the brain.
Columns: score; left/right = mean score with the thing starting on the left / right (± s.e. of the paired gap); drift = mean heading change over a pair (0 for a symmetric brain, + = left).
Controls: the navigate brains made symmetric with main's `HEMI` formula give 0.0 on every measure (checked), so the test can see symmetry.

| part (seeds 1/2/3) | score | left − right gap (m) | drift (deg) | reading |
|---|---|---|---|---|
| seek (`_cur`) | 27.0–27.4 | −0.8 / +1.2 / +0.2 (±0.2) | −17 / +33 / +17 | nearly symmetric in behaviour |
| flee | 9.8–10.0 | +0.8 / −0.3 / +0.8 (±0.1) | −11 / −1 / −1 | symmetric enough |
| listen (`_cur`) | 22.7–23.7 | −1.0 / −1.8 / +1.4 (±0.3–0.6) | −1 / +6 / +16 | small |
| trail | 25.0–26.1 | +0.6 / +0.1 / +0.5 | −13 / −2 / −5 | symmetric enough |
| climb | 10.7–11.0 | −1.1 / +0.9 / −0.7 (±0.2) | −41 / +34 / −23 | small gap, but each spirals one way |
| navigate (brain.py, goal field) | 23.6–27.9 | −0.2 / −0.9 / +1.3 | −6 / +1 / +35 | small here; main's wall test is the sharper one |
| avoid | 26.3–26.4 | (no single side) | **−42 / −16 / −50** | all three veer right through obstacle fields |
| bump | 24.2–24.4 | (no single side) | −14 / −8 / −24 | all three veer right |
| contour | 6.2–8.3 | **−5.4 / −3.0 / −4.0** (±0.3–0.5) | −94 / −130 / −89 | all three only do well with the hill on their right |
| hug | 9.2–10.3 | **+6.8 / +7.5 / +6.4** (±0.5) | +178 to +221 | wall on the left scores twice the wall on the right; brains 1 and 3 always go round clockwise (100% of pairs), brain 2 mixed |
| orbit | 17.9–18.8 | +2.5 / +2.6 / +1.5 (±0.2) | +81 to +102 | **always counter-clockwise, 3 of 3** (198 of 198 pairs) |
| warm | 11.7–12.8 | **+5.0 / −3.9 / −9.2** (±0.3) | +162 / −148 / −200 | must be one-sided: one sensor with no direction, so it searches by circling one way |

- **One-sided by construction or by habit: hug, orbit, contour, warm (all seeds), and avoid/bump drift (all seeds).** These are the parts that a tentacle (or any creature reaching both ways) would inherit as handedness. Seek, flee, listen and trail are close to symmetric in what they do.
- Warm cannot be made symmetric as it stands (a feedforward brain with one directionless sensor must pick a side to search); a `HEMI` version would go straight. Orbit and hug with `HEMI` would have to pick the direction from the start geometry, which is the question main's two-hemisphere runs answer for navigate.
- Main's `HEMI` formula applied afterwards to the navigate brains raises touching in obstacle fields from 2% to 4–13% (this test; main saw 8–18%), the same finding as main's: symmetry has to be trained in.
- Not covered: forage, feel_thump (needs the lag organ mirrored foot by foot), face_and_go, the arena gates. Policy measure (|u(x)+u(mirror x)|/|u(x)|) is in the JSON but is hard to read for saturating brains; the behavioural columns above are the ones to use.

### Hanging tentacle in MuJoCo (`walk/tentacle.py`; `python tentacle.py check` → `walk/results/tentacle_check.json`; `python tentacle.py show` → `walk/results/tentacle_show.gif`)
- **Engine:** MuJoCo 4.1.0 (`pip install mujoco`, Windows wheels exist). Chosen over pymunk (no suckers, long chains stretch) and Box2D (awkward Python install on Windows). Nothing trained yet.
- **Body:** 1.6 m tentacle hung from a ceiling at 2.2 m, side view (x–z plane), n segments of 1.6/n m (more segments = finer, not longer), radius tapering 5 → 1.8 cm, density of water (8.05 kg). Every joint, including the one at the ceiling, is a hinge across the plane, range ±1.2 rad. Per joint: a torque motor (ctrl −1..1), passive bending stiffness and damping. All three scale with the load the joint carries ("hold" = torque to hold everything below it out horizontally): motor 1.5 × hold, stiffness 0.3 × hold per rad, damping 0.25 × hold per rad/s, so the tip is weaker and softer than the base. Per segment a **sucker** (MuJoCo adhesion actuator, ctrl 0..1) of 3 × the weight hanging from that segment. Segments do not hit each other; they hit the ceiling, the floor, posts and food. Built by `xml(n)` for any n, so a shared segment cell can be tried on 8, 16, 32.
- **Senses per segment (for the coming cell):** bend and bend speed of its joint, its angle from straight down (sin, cos), touch (contact force), sucker state.

**Checks:**
| check | result |
|---|---|
| one segment as a physical pendulum, small swing: period vs 2π√(I/mgd) | 0.81885 s vs 0.81872 s (0.016%) |
| same at 60° amplitude vs the series formula | 0.87863 vs 0.87861 s (0.003%) |
| energy, 8 segments, no damping, 10 s of chaotic swinging (energy released from the start pose: 18.6 J) | RK4 0.5 ms: drift 9e-7 J; RK4 2 ms: 7e-5 J; implicitfast 2 ms: 5.4 J (29%) |
| training integrator (implicitfast 2 ms) vs RK4 0.2 ms, with damping: hanging release | tip within 3 mm at 1, 2, 3, 5, 10 s; hangs straight (tip z 0.6005 vs 0.6000) by 10 s |
| same, random torques changing every 0.1 s for 5 s (tip travels 6.3 m) | tip error mean 3.5 mm, max 8.9 mm |
| stability, random torques every 20 ms + random suckers, 10 s, 5 seeds | 0 of 5 unstable at n = 8, 12, 16, 24, 32, 48 (implicitfast 2 ms) |
| ball (0.1 kg) on a post under the tip, slow curl from 1 s | sucker off: the tip leaves it, it falls off the post; **sucker on: carried up, 0.69 m at most** |
| speed, one process | 8 segments: 320 simulated s per s; 16: 200; 24: 136; 32: 69 |

- **Choice made on the way, stated plainly:** with this much damping, RK4 at 2 ms is NOT stable: it sat in a hidden high-frequency jitter (joint speeds 36 rad/s while the shape looked still) and blew up at 32+ segments of 0.2 m. implicitfast treats damping implicitly and is stable; it loses energy accuracy only when there is no damping (the 29% above), which never happens in training. So: RK4 for the conservation checks, implicitfast for everything else, with the agreement measured above.
- Two of my bugs, caught by the checks: joint ranges were read as degrees (MuJoCo's default; the tentacle could bend only ±1.2°), fixed with `<compiler angle="radian"/>`; and the ball could not touch the floor (collision masks).
- Equal torque on every joint mostly swings the tentacle from its base (the torques cancel along the chain); curling needs a gradient of torque along the tentacle, which is what a cell has to learn.

**Next (not started):** the shared segment cell and its schools (hang still, curl / uncurl on command, point the tip at a spot below, grab and lift), then food passing beneath.

## 2026-12-03 ~16:40–17:50 local (UTC+1): shared segment cell on the hanging tentacle: hangs still 6 of 6; curls on command only when every cell hears the command (3 of 3), not when the command must travel down cell by cell (0 of 3) (owner: "yes" to the cell's first two lessons)

**Code:** `walk/tentcell.py` (new). One cell, the same 217 numbers in every segment (13 inputs × 10 + 10 + 7 × 10 + 7). Every 0.02 s each segment's cell sees its bend, bend speed, angle from straight down (sin, cos) and touch, plus 3 numbers from the segment above and 3 from the one below (sent on the last tick), and gives its joint torque and 3 numbers up and 3 down. Two ways the command reaches the tentacle: `VAR=bcast`, every cell hears it (like a hormone); `VAR=msg`, only the top cell hears it, as the first number of its "message from above", so it must be passed down. Suckers off in these lessons.
**Lesson:** 6 s episodes from a random bent, moving pose; the command changes every 2 s: 0 (hang still) with probability 1/3, else uniform in [−1, 1]; target = uniform curl, every joint at c × 2.5 rad / n (the same shape for any n). Score = − mean |bend − target| − 0.02 × mean torque². Evolution as in `skills.py` (POP 64, K 4, 200 generations, about 55 min per run, 6 runs on the 4-core cloud machine). **Runs:** `SEED={1,2,3} VAR={msg,bcast} GENS=200 python tentcell.py` → `results/tcell_<var>_<seed>.json`, weights `runs/tcell_<var>_<seed>.npz`, logs `results/logs/tcell_*.log`. **Baselines:** `python tentcell.py baselines` → `results/tcell_baselines.json`: passive tentacle (no torque), and a hand PD controller per joint (knows its target angle; gains tuned on a 4 × 3 grid: kp 4, kd 0.1).
Errors are mean |bend − target| in radians per joint (scaled to 8-segment units for n = 12, 16). Tests: 40 hang-still episodes from a bent pose, 10 episodes per held command, 40 with random commands, fixed seeds.

| | hang still: error 1st s | time to error < 0.05 | hold c = −1 / −0.5 / +0.5 / +1 (last 2 s) | random commands | 12 segments, random | 16 segments, random |
|---|---|---|---|---|---|---|
| passive | 0.096 | 0.78 s | 0.31 / 0.16 / 0.16 / 0.31 | 0.121 | | |
| hand PD | 0.070 | 0.22 s | 0.14 / 0.08 / 0.08 / 0.14 | 0.082 | 0.094 | 0.102 |
| cell, command to all, seed 1 | 0.059 | 0.22 s | 0.15 / 0.08 / 0.07 / 0.13 | **0.070** | 0.084 | 0.111 (fails at ±1: 0.61–0.63) |
| seed 2 | 0.057 | 0.19 s | 0.06 / 0.04 / 0.07 / 0.09 | **0.072** | 0.091 (fails at −1: 0.56) | 0.118 (fails at ±1) |
| seed 3 | 0.057 | 0.22 s | 0.16 / 0.08 / 0.07 / 0.12 | **0.069** | **0.078** | **0.094** (holds ±1: 0.13–0.16) |
| cell, command passed down, seeds 1/2/3 | 0.061 / 0.059 / 0.063 | 0.25 / 0.27 / 0.21 s | 0.31 / 0.15 / 0.16 / 0.32 (all three) | 0.116–0.117 | 0.116–0.118 | 0.118–0.119 |

- **Hang still: 6 of 6.** Every trained cell damps the swing faster than the passive tentacle (0.19–0.27 s against 0.78 s to get under 0.05) and as fast as the hand PD; its error in the first second is lower than the PD's (0.057–0.063 against 0.070).
- **Curl on command, command heard by every cell: 3 of 3.** Over random commands all three beat the tuned hand PD (0.069–0.072 against 0.082), which has no gravity compensation and sags short of a strong curl. Seed 2 holds strong curls best (0.06–0.09 at ±1). Some asymmetry: seeds 1 and 3 hold −1 worse than +1 by 0.015–0.04; seed 2 the other way. In the animation the cells bend more near the base than a uniform curl, and are slower than the PD to reach −0.6 in that one episode, so the shape is not the PD's.
- **Command passed down cell by cell: 0 of 3 learned to curl.** The errors for held commands equal the passive tentacle's (0.31 at ±1): the tentacle ignores the command entirely; evolution found only "hang still". The plain reading: a command that reaches the 8th cell only after 7 learned relays gives no reward for any partial relay at the start, so there is nothing to climb. The same set-up with the command at every cell finds it in all three runs. Not yet tested: a curriculum (start with the command at every cell and fade it), or the command entering at the top AND the top cell's reward weighted more.
- **More segments, untrained (the volume-scaling question):** seed 3 works on 12 and 16 segments with no retraining (0.078 and 0.094 against the PD's 0.094 and 0.102); seeds 1 and 2 keep working for half commands but fail to hold full curls on 16 segments (one fails on 12). So 1 of 3 scales cleanly to twice the segments.
- Sizes: the cell has 217 numbers for any length; the PD needs to be told each joint's target, the cell is told only c.

**Animations** (`results/`): `tcell_compare_n8.gif` (passive, hand PD, command-to-all seed 3, passed-down seed 1; same start, commands 0 → +1 → −0.6; dashed line = target shape); `tcell_bcast_3_n16.gif` (hand PD and seed 3 on 16 segments).
**Next (not started):** fix the passed-down command (curriculum), then the tip-pointing and grab-and-lift lessons with the suckers.

## 2026-12-03 23:35 – 2026-12-04 ~01:50 local (UTC+1): tentacle skills with a "nerve" to every cell: reach 3 of 3 (but worse than a hand controller); grab and lift 0 of 6 (owner: "we don't need too much passing down ... we can mimic an effective nerve system, let's go to skills")

**Code:** `walk/tentskill.py` (new). One socket layout for every tentacle skill, so cells can be swapped and started from each other. Each segment's cell sees its own 6 senses (bend, bend speed, angle from straight down as sin/cos, touch, own sucker), 3 numbers from each neighbour, a **nerve** that is the same for every cell (target position from the base, tip minus target, grab command), and the target as seen from the end of its own segment (along / across). It gives the joint torque, its sucker (on/off) and 3 numbers each way. 356 numbers for any length. Evolution as before (POP 64, K 3, 150 generations; reach about 58 min per run, grab about 95 min, several in parallel on the 4-core cloud machine; one machine restart, runs resumed from their 10-generation checkpoints).
**Baselines** (`python tentskill.py baselines` → `results/tskill_baselines.json`): passive; and a **hand controller that knows the physics**: gravity and stiffness compensation from MuJoCo + a spring from the tip to the target through the tip's Jacobian + tip damping (gains tuned on a 4 × 3 grid). For grab it turns all suckers on at the first touch and then aims 0.5 m above where the ball started.

### Reach (target moves every 2 s; `SKILL=reach SEED={1,2,3}` → `results/tskill_reach_<seed>.json`; 40 test episodes = 120 targets)
| | tip distance at the end of each 2 s (cm) | within 10 cm | within 5 cm | time to 10 cm | 16 segments untrained: distance / within 10 cm |
|---|---|---|---|---|---|
| passive | 78 | 8% | 1% | | |
| hand controller (kp 40, kd 10) | **8** | **78%** | **55%** | 0.68 s | 54 cm / 3% (gains tuned for 8) |
| cell seed 1 / 2 / 3 | 16.2 / 15.3 / 15.0 | 25 / 26 / 43% | 3 / 3 / 7% | 0.52 / 0.44 / 0.56 s | 17.8 / 16.3 / 15.8 cm, 10 / 11 / 21% |
- **3 of 3 learned to point the tip** at a moving target (78 → 15–16 cm) and get there quickly, but **all three are about twice as far off as the hand controller** at the end, which knows the gravity load exactly. The cells hold a zig-zag posture (neighbouring joints bent opposite ways; see the GIF), and their suckers flicker, which costs nothing in this lesson.
- **All three work on 16 segments untrained** at nearly the same accuracy (16–18 cm), where the hand controller with its 8-segment gains falls apart (54 cm). Same pattern as the curl lesson: the shared cell carries over to a finer tentacle.

### Grab and lift (ball on a post at a random reachable place; `SKILL=grab SEED={1,2,3}`, and the same started from each reach cell: `INIT=runs/tskill_reach_<seed>.npz TAG=_fromreach`)
| | touched the ball | lifted ≥ 15 cm | knocked it off the post | score |
|---|---|---|---|---|
| passive | 18% | 0% | 15% | −0.236 |
| hand controller (kp 5, kd 10) | 38% | **10%** | 12% | −0.070 |
| cell from scratch, seeds 1 / 2 / 3 | 20 / 43 / 13% | 0 / 0 / 0% | 18 / 35 / 13% | −0.17 / −0.28 / −0.14 |
| cell from reach, seeds 1 / 2 / 3 | 18 / 38 / 25% | 0 / 0 / 0% | 18 / 20 / 25% | −0.20 / −0.17 / −0.22 |
- **0 of 6 lift the ball.** The best cells score better than passive only by moving near the ball without knocking it off; in the animation they hover a few cm from it and never close in. Starting from a reach cell did not help (it lost most of its reach on the way).
- The lesson is hard as posed: even the hand controller lifts in only 10% (it tends to push the ball off the post with the tip). Touching is risky (the ball falls and the score drops below zero), and the lift reward comes only after touching, sucking and curling all line up, so evolution sees no gradient towards it. The same kind of failure as the command passed down cell by cell.
- Next, not started: split it into smaller schools, as main did for memory: (1) **hold and lift** — the ball starts stuck to the tip, the lesson is suckers on and curl up (the physics check showed it can be done); (2) **touch gently** — reach the ball and stop on contact without knocking it; then put them together. Or replace the post with food that drifts by slowly (the owner's eventual scene), where knocking it costs nothing.

Animations (`results/`): `tskill_reach.gif` (passive, hand, cell seed 3 on 8 and on 16 segments; green × = target; purple segments = sucker on); `tskill_grab.gif` (passive, hand, grab cell from scratch seed 3, from reach seed 2; a world where the hand controller lifts the ball 21 cm).

## 2026-12-04 ~02:00–09:45 local (UTC+1): grab split into smaller lessons (lift 1 of 3, touch 0 of 3, combined from the lifter keeps lifting but cannot grab); antagonist muscle pairs remove the zig-zag and make reach more accurate, 3 of 3 (owner: "Start" to the split; then "the zig zag ... must involve commands of relaxation paired with tension" and "Yes" to muscle pairs + retraining reach)

**Code:** `walk/tentskill.py` gains `SKILL=lift` (ball starts stuck against the tip on its post), `SKILL=touch` (reach the ball and stay in contact without knocking it off: score = −0.5·mean surface distance/L + share of the last 3 s in contact − 2 if it fell), `SKILL=grabmix` (half lift starts, half grab starts), `MUSC=1` and `python tentskill.py baselines2`. `walk/tentacle.py` gains `muscles=True`: each joint gets two MuJoCo general actuators (gaintype affine), torque = k·0.6·(aR − aL) − k·(aR + aL)·q − c·(aR + aL)·q̇, activations in [0, 1]. The difference bends; the sum stiffens and damps (co-contraction). Check (`results/tentacle_muscle_check.json`): no activation leaves it straight; aR = 1, aL = 0 curls 1.78 rad; a 5 N tip push bends it 1.08 rad relaxed, 0.83 at half co-contraction, 0.66 at full; 5 random-activation runs finite with no warnings. `walk/zz.py` (new): zig-zag statistics over 20 reach episodes.

### Lift (ball stuck to the tip; 40 test episodes)
| | lifted ≥ 15 cm | dropped | rise at the end |
|---|---|---|---|
| passive | 0% | 73% | −36 cm |
| hand controller (best of 12 gains) | 0% | 100% | −49 cm |
| open-loop rule (all suckers on, equal curl torque rising to 0.4) | 98% (16 segments 100%) | 0% | +19 cm |
| cell seeds 1 / 2 / 3 | 0 / **100** / 0% | 70 / 0 / 70% | −35 / **+34** / −35 cm |
- **1 of 3 learned to hold and lift**; seed 2 lifts 34 cm in every test, 95% on 16 segments untrained, and 0% with its suckers switched off (it really holds). Seeds 1 and 3 stayed at passive. The hand controller fails because it aims the tip, not the ball's support.

### Touch gently (started from the reach cells; 40 tests)
- **0 of 3.** Touched 25 / 25 / 35% (passive 18%, hand 38%), stayed in contact over the last 3 s 0–3%, knocked the ball off 23–33%. Touching and staying is harder than it looks: the ball sits on a post and any push rolls it off.

### Combined grab from the lifting cell (`SKILL=grabmix INIT=runs/tskill_lift_2.npz TAG=_fromlift2`, 2 ES seeds, 120 generations)
| | on the mixed lesson: lifted / dropped | on grab alone: touched / lifted | on lift alone: lifted |
|---|---|---|---|
| ES seed 1 | 63% / 30% | 88% / **0%** | 100% |
| ES seed 2 | 63% / 8% | 13% / **0%** | 100% |
- Both keep lifting (100%); the 63% on the mixed lesson is the lift half plus a few grab starts where the ball was already close. In the animation it runs the lift routine (all suckers on, curl up) whether or not it holds the ball. **Neither ever grabs a ball it has to reach for** (0 of 80 grab tests). Grab from reach is still 0 of 8 cells in all.
- Side note: both seeds logged exactly 0.086 at generation 30; they share the same evaluation worlds and the start, and the score is coarse (few lift/drop events), so this looks like a coincidence, not a bug (generations 10, 20, 40… differ).

### Muscle pairs and the zig-zag (reach, 3 seeds, 150 generations, otherwise identical to the motor cells; `results/tskill_reach_<seed>_musc.json`, `results/zz_motor.json`, `results/zz_musc.json`)
| | tip distance at end of each 2 s | within 10 cm | within 5 cm | 16 segments untrained: within 10 cm | neighbour joints bent opposite ways | total bend / net bend (rad) |
|---|---|---|---|---|---|---|
| hand controller | 8 cm | 78% | 55% | 3% | 12% | 1.68 / 1.19 |
| motor cell seeds 1 / 2 / 3 | 16.2 / 15.3 / 15.0 | 25 / 26 / 43% | 3 / 3 / 7% | 10 / 11 / 21% | 77 / 66 / 88% | 4.6 / 4.2 / 4.0 vs 0.5 / 0.8 / 0.7 |
| **muscle cell** seeds 1 / 2 / 3 | **12.7 / 14.1 / 14.0** | **60 / 62 / 58%** | 16 / 23 / 13% | 20 / **74** / 44% | **4 / 17 / 1%** | **0.9 / 1.4 / 0.9** vs 0.8 / 0.7 / 0.8 |
- **The zig-zag is gone in 3 of 3.** Neighbouring joints bend opposite ways 1–17% of the time (motor cells 66–88%, hand 12%), and the tentacle no longer winds 4+ rad of bend to get 0.5–0.8 rad net: it bends about as much as it needs. Reach within 10 cm more than doubles on average (25–43% → 58–62%); still short of the hand controller (78%, 8 cm).
- The cells keep the muscles about 65% co-contracted on average (mean (aR + aL)/2 = 0.63–0.69), so they hold the tentacle stiff and steer with the difference.
- **Caveat on the cause:** the muscle actuator itself pulls each joint toward its own equilibrium and adds stiffness with activation, so a zig-zag now has to be commanded joint by joint against that pull, where a torque motor got it for free. So this supports "structure matters" (tension paired with relaxation, built into the actuator), not a claim about fibres in real tentacles. Not tested: the same stiffness without antagonism, which would separate "stiffer joints" from "paired muscles".

Animations (`results/`): `tskill_reach_musc.gif` (hand controller, motor cell seed 1, muscle cell seed 1, same targets); `tskill_grabmix_grab.gif` (combined cell, seed 2, on a grab world: it switches all suckers on and curls up and away, the lift routine, without going to the ball).

## 2026-12-04 ~10:10–12:40 local (UTC+1): orchestration hubs along the tentacle: no gain on reach or grab over a flat cell of the same size, 3 seeds each (owner: "Maybe we need some layers of different scale of that control. Maybe some orchestration hubs along the tentacle?"; chose "Start hubs vs flat, 3 seeds each")

**Code:** `walk/tentskill.py` gains `HUB` and `H`. `HUB=1`: a hub every 4 segments, all hubs one shared net (18 in → 8 hidden → 8 out, 224 numbers), updated every 5 ticks (0.1 s, five times slower than the cells). It reads the mean senses of its 4 segments, the target seen from its last segment, 2 numbers from the hub above and 2 from below, and the nerve; it sends its 4 segments a 4-number command, which takes the nerve's place in their input (cells no longer hear the nerve directly; they still see the target from their own segment). 581 numbers in all. `HUB=2`: blind hubs, the same with the summary of their segments zeroed (control for "more numbers" against "local orchestration"). `H=19`: a flat cell grown to the same size (579 numbers). All with muscle pairs (`MUSC=1`). Run names `tskill_<skill>_<seed>_musc_{hub,hubblind,h19}[_fromreach]`. `anim()` takes (label, npz, n, musc, hub, H) to mix kinds in one GIF; balls are now drawn for every ball skill.

### Reach (150 generations, POP 64, K 3; 40 test episodes = 120 targets)
| | within 10 cm, seeds 1 / 2 / 3 | within 5 cm | tip distance (cm) | 16 segments untrained, within 10 cm | neighbours bent opposite ways |
|---|---|---|---|---|---|
| flat cell, 369 numbers (previous entry) | 60 / 62 / 58% | 16 / 23 / 13% | 12.7 / 14.1 / 14.0 | 20 / 74 / 44% | 4 / 17 / 1% |
| flat cell, 579 numbers | 50 / 43 / 53% | 15 / 12 / 18% | 13.9 / 14.3 / 14.3 | 68 / 50 / 59% | 9 / 17 / 10% |
| hubs | 39 / 61 / 62% | 5 / 26 / 32% | 15.2 / 14.1 / 12.0 | 54 / 7 / 80% | 5 / 4 / 5% |
| blind hubs | 64 / 51 / 43% | 28 / 14 / 10% | 12.9 / 16.0 / 13.4 | 36 / 48 / 32% | |
- **No clear difference.** The spread between seeds is larger than any gap between kinds. Blind hubs do as well as seeing hubs, so on reach the hubs add nothing that local orchestration explains. The hand controller is still best (78%). Hub tentacles bend the most evenly (4–5% of neighbours bent opposite ways in all 3), the only consistent difference, and a small one.
- Probably reach is the wrong test for hubs: every segment already sees the target from where it is, so there is little for a middle level to coordinate.

### Grab (combined lesson, half the episodes start with the ball stuck to the tip; started from each kind's reach cells; 120 generations)
| | lift a stuck ball ≥ 15 cm (lift alone), seeds 1 / 2 / 3 | grab a ball on its post: touched / lifted | 16 segments, mixed lesson: lifted |
|---|---|---|---|
| flat cell, 579 numbers | 65 / 0 / 82% | 48 / 22 / 45% touched; **0 / 0 / 2%** lifted | 0 / 0 / 0% |
| hubs | 38 / 98 / 95% | 48 / 30 / 52% touched; **0 / 0 / 0%** lifted | 0 / 0 / 0% |
- **Hubs no better at grabbing.** Grab from the post: 1 lift in 240 tests across all 6 (the first non-zero ever, flat seed 3, 1 of 40). Hold-and-lift was learned by 5 of 6 (hubs 3 of 3, flat 2 of 3), and with suckers off all drop the ball, so they really hold it.
- Compared with the motor cells of the previous entry (lift from scratch 1 of 3; grab cells that hovered or curled away), these muscle cells, started from reach, learn lifting more often and **now go to the ball and touch it** (22–52% against 13–43%) but sit on top of it and do not pick it off the post: the GIF shows the tip pressing the ball from above. Not separated: muscles against starting from reach against the mixed lesson.
- **Nothing carries to 16 segments in grab** (0 of 6 lift), for hubs (4 hubs instead of 2) as for flat cells. In reach, 16 segments works for most cells.
- The hub cell keeps the top segments' suckers off and the lower ones on (visible in the GIF), i.e. it does use its hubs to split the tentacle into regions, just not to better effect.

Animations (`results/`): `tskill_hub_lift.gif`, `tskill_hub_grab.gif` (hub seed 2 against flat seed 3; purple = sucker on), `tskill_hub_reach_n16.gif` (hub seed 3 and flat seed 1, on 16 segments, untrained).
Next, not started: give the hubs something only a middle level can do: grab that needs wrapping round the ball (food drifting by, no post), or one sense the cells lack (e.g. a hub "eye" that sees the ball while the segments only feel touch).

## 2026-12-04 ~12:45–16:00 local (UTC+1): hubs as the tentacle's eyes: segments only feel, hubs see; small edge for hubs on reach (3 of 3 seed pairs), none on grab (owner: "Yes!" to a test only a hub can do)

**Code:** `walk/tentskill.py` gains `EYE=1`: the cells' "target seen from this segment" sockets are zeroed, so segments feel only their own body, touch and suckers. Hubs (`HUB=1`) see the target from their last segment plus the nerve; `HUB=2` keeps the hub's eye but zeroes the summary of its segments; the flat cell (`HUB=0 H=19`, 579 numbers) gets only the nerve (an eye at the base). Muscle pairs on. Names `..._eye`.

### Reach (150 generations, 3 seeds each; 40 tests = 120 targets)
| | within 10 cm, seeds 1 / 2 / 3 | within 5 cm | tip distance (cm) | 16 segments, within 10 cm |
|---|---|---|---|---|
| flat, eye at the base | 43 / 48 / 58% | 17 / 18 / 18% | 15.5 / 15.7 / 13.5 | 33 / 23 / 31% |
| hubs that see | **65 / 64 / 67%** | 25 / 23 / 22% | 13.1 / 13.6 / 12.3 | 32 / 11 / 12% |
| hubs that see but don't feel their segments | 62 / 42 / 64% | 23 / 3 / 32% | 12.5 / 22.0 / 11.5 | 8 / 22 / 65% |
- **Hubs ahead in all 3 seed pairs** (+7 to +22 points within 10 cm), and as good as the earlier cells where every segment saw the target (58–62%). Small sample: 3 against 3, but the first consistent hub effect.
- Body-blind hubs do about as well on 2 of 3 seeds: what helps is **seeing from along the tentacle**, more than gathering what the segments feel.
- Hub cells do not carry over to 16 segments (11–32%), unlike the earlier cells.

### Grab (combined lesson from each reach cell, 120 generations; hubs against flat, 3 seeds each)
| | lift a stuck ball (lift alone), seeds 1 / 2 / 3 | grab from the post: touched / lifted | mixed lesson on 16 segments: lifted |
|---|---|---|---|
| flat, eye at the base | 0 / 0 / 98% | 35 / 25 / 60% touched; 0 / 0 / 0% | 0 / 0 / 0% |
| hubs that see | 0 / **98** / 78% | 12 / 22 / 20% touched; 0 / 0 / 0% | 0 / **45** / 0% |
- **Grab from the post: 0 of 240 again.** Hold and lift: hubs 2 of 3, flat 1 of 3. Flat seed 1 learned to hold the ball without dropping it (0% dropped) but not to lift it.
- Hub seed 2 is the first grab-lesson cell to work on 16 segments at all (45% lifted on the mixed lesson); in the GIF world it drops it.
- Hub cells touch the ball less (12–22% against 25–60%).

Animations (`results/`): `tskill_eye_reach.gif` (hub eyes against the eye at the base, seed 3 each), `tskill_eye_lift.gif` (hub seed 2 on 8 and on 16 segments).
Reading across the three hub entries: hubs pay off only where they hold information the segments lack (here, where the target is), and then modestly; grabbing a ball off the post fails in every brain tried (20 cells trained on grab or the mixed lesson; 1 lift in 800 grab tests), so the obstacle there is the lesson, not the wiring.

## 2026-12-04 ~16:20–18:15 local (UTC+1): richer touch on grab: no change; the cells do not use it (owner: "maybe a more sensitive and capable touch feedback?")

**Code:** `walk/tentskill.py` gains `RT=1`: 6 more own senses per segment from its contacts (MuJoCo contact forces turned into the segment's frame): ball push across the segment (signed, so which side; tanh(F/5)), ball push along it, where along the segment the ball touches (0 base … 1 end), slip (ball sliding along the segment relative to the contact point, signed, tanh(v/0.2)), push from anything else (post, floor), ball contact (0/1). Hubs see the mean of these too. `pad_rt()` gives an old cell zero weights for the new sockets, so it starts out identical: checked, same scores to every digit on 2 test worlds, and the same generation-0 scores as the plain-touch runs. Names `..._rt`. `walk/abl_rt.py`: test a cell on lift with the rich senses switched off.
Runs: the combined grab lesson from the same reach cells and with the same seeds as the plain-touch runs of the hub entry (muscles, flat 579 numbers and hubs, 3 seeds each, 120 generations), so rich touch is the only difference.

| | lift a stuck ball (lift alone), seeds 1 / 2 / 3 | grab from the post: touched / lifted | mixed lesson on 16 segments: lifted |
|---|---|---|---|
| flat, plain touch (hub entry) | 65 / 0 / 82% | 48 / 22 / 45%; 0 / 0 / 2% | 0 / 0 / 0% |
| flat, rich touch | **100** / 0 / **100%** | 35 / 35 / 38%; 0 / 0 / 2% | 18 / 0 / 0% |
| hubs, plain touch (hub entry) | 38 / 98 / 95% | 48 / 30 / 52%; 0 / 0 / 0% | 0 / 0 / 0% |
| hubs, rich touch | 0 / 95 / 0% | 48 / 22 / 20%; 0 / 0 / 0% | 0 / 2 / 0% |
- **Grab from the post: 1 of 240, the same as plain touch.** Hold and lift: 3 of 6 against 5 of 6 (flat cells cleaner, hubs worse); within the seed spread.
- **The cells don't use the new touch.** Switching it off in the three lifting cells changes nothing (lift 100 → 100%, 100 → 100%, 95 → 98%). Lifting doesn't need it (the open-loop rule lifts 98%), and in grab nothing ever happens that the new senses could tell apart, because no cell ever gets under the ball. Rich touch only helps once a lucky cradle is followed by reward, and that never happens here.
- GIF: the plain and rich flat cells (seed 3) on the same grab world: both press the ball from above, pixel for pixel nearly the same.
- So after 4 brain changes (muscles, hubs, hub eyes, rich touch), grab from a post stays at about 0 (2 lifts in 1,040 tests across 26 cells). The obstacle is the lesson: the reward gives no step between "touch the ball" and "lift it". Candidates: food that drifts or falls past (no post to press against; a curl at the right moment catches it), or a shaped reward for contact from below / the ball between two segments.

Animation: `results/tskill_rt_grab.gif`.

## 2026-12-04 21:10 local (UTC+1): PREDICTION, written before the runs: curiosity ladder stage 1, "notice" (owner's ladder, 20:47–21:00; chose "Ladder stage 1 first")

Built `walk/tentlad.py` (see its docstring): 0–3 loose objects drift slowly past the arm (gravity-compensated, pushed but never dropped, light or heavy, 4–8 cm), a plain wall beside it in 60% of worlds, nothing in 20%. Reward = time in contact with an object, worn down per object by familiarity (novelty fades with a 1.5 s time constant while touched); wall and self pay nothing; small pull towards what the eye at the base flags; small effort cost. Each segment also gets a fading trace of object contact (2 s) and the whole arm's touch map (touch × position pooled over all segments). Starts from the eye-at-the-base reach cells, padded with zero weights. Before training (reach cell seed 1, 6 worlds): on objects 1–7% of the time.
Runs, starting when the grab schools finish: 3 seeds, 100 generations; control: the same without habituation (`NOHAB=1`), 3 seeds.
**Predictions:**
1. Time on objects (worlds with objects) rises at least 3-fold over the start cell, 3 of 3.
2. Share of contact on objects rather than the wall ≥ 70%, 3 of 3.
3. With nothing present the arm moves less than with objects present, 3 of 3.
4. With habituation, more of the objects present get touched than without (objects touched per world), 2 of 3 seed pairs.

## 2026-12-04 ~18:40–21:45 local (UTC+1): grab schools (land, wrap, lift from any hold, then the post): land 2 of 3, wrap 0 of 3, lift-from-any-hold partly; school 4 stopped early (owner: "We need to break this down into simple schools again" / "just reward the brain that achieves each"; 21:43 "Worth to stop. Go to the ladder ones")

**Code** (`walk/tentskill.py`): skills `land` (ball fixed in place; score = tip region touching it with a sucker on + touching), `wrap` (ball fixed; score = 2+ segments touching at once), `alift` (ball starts stuck at the tip or beside the last segment, bent pose, spread `ALS` = 0.12; a fixed "suckers on, curl" rule lifts only 18–20% here), mixes `s2` = land+wrap, `s3` = +alift, `s4` = +grab (one sub-lesson per episode, so each school keeps practising the earlier ones). `school_chain.sh` runs reach → land → s2 → s3 → s4 (60 generations each) per seed; control: the same reach cells straight to `s4` for 240 generations. All flat cells with muscle pairs (369 numbers), 3 seeds. New test metrics: tip attached (tip region on the ball with a sucker on, share of the last 3 s), two segments on the ball. Note: land and wrap use the same test worlds, so their metrics are the same numbers.

| school (after it) | seed 1 | seed 2 | seed 3 |
|---|---|---|---|
| 1 land: tip on the ball with a sucker on | 2% | **88%** | **80%** |
| 2 wrap: 2+ segments on the ball | 1% | 7% | 8% |
| 3 lift from any hold: lifted ≥ 15 cm / dropped | 0 / 95% | **10** / 38% | 0 / **10%** (holds, does not raise) |
| 4 (stopped at gen 20–30 of 60): grab lifted / dropped | 0 / 65% | 0 / 65% | 0 / 60% |
| control, straight to s4 (stopped at gen 200–210 of 240): grab lifted / dropped; land; alift lifted | 0 / 48%; 60%; 12% | 0 / 55%; 61%; 0% | 0 / 90%; 0%; 0% |
- **Land works** (2 of 3), and carries to 16 segments untrained (39–72%). **Wrap fails** (0 of 3): "two segments at once" is a goal with no signal leading to it, the silent plateau of the 20:35 "clap for trying" note.
- **Grab from the post is still 0** for every cell (6 cells, 240 tests). The schools did not beat the plain mixed lesson: the control learned landing (2 of 3) and some lifting (1 of 3) just as well, in the same total time.
- After school 4 (gen 20) seed 2 lifts 30% from any hold and lands 85%: the best combined cell so far, but it still knocks the posted ball off.
- Stopped checkpoints tested: `results/tskill_s4_stopped.json`. Videos: `results/school1_land.gif`, `school2_wrap.gif`, `school3_alift.gif`.

## 2026-12-04 22:05 local (UTC+1): PREDICTION, written before the runs: body first, then aiming (owner 21:59 "Yes" to the bugs' recipe)

Built `walk/tentbody.py` (see its docstring). Body school: a fresh muscle-pair cell (369 numbers, segments blind to the target) turns a 2-number command (curl of every joint after the first, up to ±0.4 rad each; lean of the first joint, up to ±0.5 rad; new command every 2 s) into shapes, scored on joint-angle error, no target; 150 generations. Aiming school: a 66-number brain sees the target (from the base and from the tip) and outputs the command, body cell frozen; 100 generations. 3 seeds each, run after ladder stage 1. Compared on the tentskill reach test worlds with near / far targets (split at the median distance from the base) against the single cells: muscle cells that see the target at every segment (`tskill_reach_<s>_musc`) and eye-at-the-base cells (`..._h19_eye`).
**Predictions:**
1. The body cell follows commands to within 0.1 rad mean joint error, 3 of 3, and on 16 segments untrained to within 0.15, 2 of 3.
2. Body + aiming reaches within 10 cm at least as often as the eye-at-the-base single cells, 2 of 3 seed pairs.
3. The gain is on far targets (where the arm must curl or lean hard): far within-10-cm higher than the single cells' far, 2 of 3; near about the same.
4. Body + aiming does not beat the hand controller (78% within 10 cm).

**Revision, 22:25, before any run** (owner shared notes from a small laptop run: the body learned shapes but the same command landed the tip 27–29 cm apart depending on the previous shape, and every aimer failed). Changed: body score counts only the held last 1 s of each command; body runs 300 generations; body test adds the pass bar (held joint error < 0.15 rad and tip spread < 10 cm for the same command from 3 earlier shapes); the aimer also sees its last command; aiming trains and tests on targets spread by radius (0.3–1.55 m, angle ±1.4 rad), reported at 0.4 / 0.8 / 1.2 / 1.45 m, alongside the single cells and the hand controller on the same targets. Already measured on the old reach test (before these runs): the single muscle cells are bad near and good far (near half within 10 cm 22–37%, far half 62–93%), so prediction 3 above (gain on far targets) is likely wrong in direction: the room to gain is near. Added prediction 5: the body cell passes the bar in at least 1 of 3 (the laptop's cell did not).

## 2026-12-04 ~21:45–23:05 local (UTC+1): ladder stage 1 "notice": learned 3 of 3; predictions 1 and 4 held, 2 and 3 held in 2 of 3

Runs as in the 21:10 prediction (`walk/tentlad.py`, 100 generations, 3 seeds, and 3 without habituation). Tests: 60 worlds (0–3 objects, wall in 60%).

| | objects touched (share of those present) | time on objects (worlds with objects) | contact on objects rather than wall | arm motion: objects / nothing |
|---|---|---|---|---|
| start cells (eye-at-base reach) | 41–82% | 3–7% | 26–43% | 0.27–0.65 / 1.1–1.9 |
| passive | 35% | 4% | | 0.02 / 0.02 |
| notice, seeds 1 / 2 / 3 | 71 / 85 / 86% | **50 / 64 / 52%** | 86 / 86 / 68% | 0.36 / 0.04; 0.33 / 0.84; 0.34 / 0.18 |
| no habituation, seeds 1 / 2 / 3 | 62 / 61 / 71% | 66 / 77 / 60% | 96 / 90 / 75% | 0.17 / 0.11; 0.22 / 0.13; 0.50 / 0.18 |
| notice on 16 segments, untrained | 88 / 88 / 88% | 32 / 39 / 27% | 77 / 75 / 56% | |
- Prediction 1 (time on objects ≥ 3× the start cell, 3 of 3): **held**, 7–20×.
- Prediction 2 (≥ 70% of contact on objects, 3 of 3): 2 of 3 (seed 3: 68%, it also leans on the wall).
- Prediction 3 (moves less when nothing is there, 3 of 3): 2 of 3 (seed 2 keeps moving with nothing present).
- Prediction 4 (habituation → more of the objects touched, 2 of 3): **held, 3 of 3** (71–86% against 61–71%). Without habituation the arm stays longer on one object (60–77% of the time on objects) and touches fewer of them: the habituation does what it was for.
- Both kinds carry to 16 segments untrained (objects touched 74–88%).
- In the GIF world (3 objects) the habituated cell still settles on one object for most of the episode (it turns pale: familiar); moving on to the next object is not yet strong.

Videos: `results/ladder1_notice.gif` (start cell against notice seed 2), `results/ladder1_notice_nohab.gif` (no habituation, seed 2, same world).
Next on the ladder (not started): stage 2, map the shape by touch (coverage reward, habituation per region, read-out test of the map).

## 2026-12-04 ~23:30–00:15 local (UTC+1): learned imagination, stage 1 "my own body": predicts its own 8-segment arm 1 s ahead to 7–8 cm (3 of 3); one rule for other lengths only partly (owner 23:01: "a learned imagination ... predicts the next moment from this moment plus what I'm doing")

No prediction was written before these runs (they were a first build, run while the reaching arms train). **Code:** `walk/tentimag.py` (new; PyTorch 2.15 CPU, installed in the venv). Data: motor babbling on the real tentacle with muscle pairs (each muscle's activation a slow random walk with held phases and jumps, varied co-contraction, suckers off, no objects), 300 episodes × 6 s = 90,000 ticks of (q, qd, aR, aL) → next (q, qd). Model: one shared segment rule (own angle, speed, absolute angle, its two activations, its radius; 3 rounds of 4-number messages each way along the chain; outputs its own change), 28k numbers; trained 3,000 batches on one-step changes, then 3,000 on 10-step roll-outs with its own predictions fed back. Test: 400 windows from 40 held-out babbling episodes per length; 1 s = 50 steps rolled out from one true state with the true muscle commands.

| | 1 step: joint error | 1 s roll-out: joint error / tip error |
|---|---|---|
| "nothing changes" | 0.007 rad | 0.134 rad / 32 cm (n8); 0.13–0.14 / 39–40 cm (n12–24) |
| "keeps its speed" | 0.0025 | 0.33–0.36 / 79–90 cm |
| trained on 8 segments, seeds 1 / 2 / 3: on 8 | 0.001 | **0.012–0.015 / 7.2–8.3 cm** |
| same, on 12 / 16 / 24 (untrained) | 0.0012–0.0018 | 0.05–0.11 / 26–70 cm; 0.11–0.35 / 57–105 cm; 0.32–0.78 / 83–127 cm |
| trained on 8 and 16, on 8 / 12 / 16 / 24 | 0.0012–0.0017 | 0.021–0.024 / 12–15 cm; 0.022–0.027 / 18–24 cm; 0.029–0.045 / 23–43 cm; 0.11–0.12 / 54–81 cm |
- **It learns its own body:** 1 s ahead the tip is off by 7–8 cm, a quarter of "nothing changes", 3 of 3 seeds. The one-step-only phase was not enough: before the roll-out training its 1 s roll-outs were worse than "nothing changes" (1.5–1.8 rad), so carrying the arm's state had to be trained explicitly, as the owner expected (the history problem).
- **One local rule for any length: partly.** Trained on 8 only, it fails on other lengths. Trained on 8 and 16, it works in between (12 segments, untrained: 18–24 cm against 39 for "nothing changes") and on 16 (joint error a third of "nothing changes"), but not beyond (24 segments fails). Unlike the brains here, which carry over from 8 to 16 untrained.
- Next stages, not started: things on their own (a drifting ball), touch (how a touched ball moves), then dreaming a skill in the learned head and testing it on the real arm.

## 2026-12-04 23:05 – 2026-12-05 ~02:30 local (UTC+1): body first then aiming, against a single cell on spread-out targets: no arm reaches near targets; the body vocabulary and the muscles cannot make those shapes (owner: "Yes" to the bugs' recipe; 22:25 laptop notes; 22:37 control arm)

**Body school (300 generations):** 12-unit cells pass both bars 3 of 3 (held joint error 0.063 / 0.064 / 0.068 rad; same command from 3 earlier shapes: tip spread 8.0 / 9.5 / 8.3 cm; 16 segments untrained 0.11–0.13 rad). 20-unit cells 1 of 3 (0.065–0.070 rad, spread 10.3 / 9.9 / 10.3 cm): **more capacity did not help** (owner's 22:25 question).
**Within 10 cm / end distance, targets at 0.4 / 0.8 / 1.2 / 1.45 m from the base (30 each, 8 segments):**
| arm | 0.4 m | 0.8 m | 1.2 m | 1.45 m |
|---|---|---|---|---|
| hand controller (motors) | 80% / 6 cm | 67% / 10 | 93% / 5 | 87% / 8 |
| single muscle cells, old (far-only) targets | 0% / 121–125 | 0% / 80–83 | 0% / 39–43 | 17–37% / 15–16 |
| single cell, spread-out targets, 400 gens (control) | 0% / 73–94 | 0% / 43–63 | 0–10% / 27–30 | 0–33% / 19–23 |
| body 12 + aimer (100 gens) | 0% / 102–114 | 0% / 66–76 | 0% / 39–40 | 0–3% / 27–31 |
| body 20 + aimer | 0% / 109–111 | 0% / 69–74 | 0% / 37–40 | 0–3% / 26–37 |
- **No muscle arm reaches near targets, whatever the recipe.** Body + aimer is no better than the single cell (worse at 1.45 m); training the single cell on spread-out targets brought the tip closer to near targets (73–94 cm against 121–125) but not within reach.
- **The cause is the body, not the brains, so this comparison does not test the recipe:**
  - The body vocabulary I chose (curl up to 0.4 rad per joint, lean 0.5) cannot form any shape whose tip is nearer than about 1.1 m to the base (an arc turning 2.8 rad in all). The laptop run had 0.9 rad per joint. My error: the "best of all commands" check from the laptop notes should have come first.
  - The muscle pairs bend each joint at most about 0.6 rad (MUSCTH) at zero load; fully curled under gravity the arm still ends 1.43 m from the base (motors with equal full torque: 1.51 m). The hand controller works with motors and the joint limit of 1.2 rad. So 0.4 m is out of reach for every muscle brain here.
- Files: `results/tbody_*.json`, `tbody_single_*.json`, `tbody_hand_radial.json`, `tskill_reach_*_musc_eye_radial_scratch.json`.

## 2026-12-05 — Fair rerun of body-then-aim, on the motor arm (started)
- **Why not stronger muscles:** I checked first. With MUSCTH 1.2, a hand controller mapped onto the muscles still ends 61 / 32 / 21 / 16 cm from targets at 0.4 / 0.8 / 1.2 / 1.45 m (0 / 0 / 33 / 7 % within 10 cm, 15 per bin). Muscle pull fades as a joint nears its set point, so near targets stay out of reach. With motors the same hand controller gets 80 / 67 / 93 / 87 %.
- **Setup:** motors (MUSC=0), body commands widened to curl 1.2 rad per joint and lean 1.2 (the shape check covers every bin to 3–6 cm). Same budgets as before: body 300 + aimer 100 generations (12 and 20 units), single-cell control 400 generations on spread-out targets. 3 seeds each, 9 runs, about 4–5 h. Script `walk/motor_queue.sh`, names end `_motor`.
- **Predictions (written before the runs):**
  1. Body cells pass the bars (held error < 0.15 rad, spread < 10 cm) in at least 2 of 3 seeds at 12 units. Holding a 1.2 rad curl with motors is harder than 0.4, so error will be higher than before (0.06).
  2. Some arm now gets within 10 cm at 0.4 m and 0.8 m in at least 1 seed (none could before).
  3. Body + aimer beats the single cell at 0.4 / 0.8 m in 2 of 3 seeds; at 1.45 m they tie. Low confidence: the aimer is a small net with 100 generations.
  4. Nobody reaches the hand controller's 80 % at 0.4 m.

## 2026-12-05 — Design phase: inverse kinematics for joints and muscles (owner: "correct the mechanical designs first")
- **Motor-arm rerun paused** at generation 10 of 300/400; the checkpoints are kept. Training is on hold until the body is settled.
- **Method:** 153 targets (0.3–1.55 m, ±1.4 rad). For each target and design, the least-strength pose (SLSQP, exact MuJoCo torques), then that pose driven in the full simulation with simple joint feedback. Full note: `walk/DESIGN_tentacle.md`, figure `results/tentdesign.png`.
- **Joint range:** ±0.9 rad is the minimum; ±0.6 cannot reach anything nearer than about 0.55 m. ±1.2 is fine.
- **Today's muscles (set point 0.6) are the flaw.**
  - 29% of targets cannot be held at any strength.
  - 16% can be held at today's strength, and none of those is nearer than 0.95 m.
  - In simulation: 12% within 10 cm.
- **Proposed muscles:** set point 2.4 (twice the joint limit), double strength (3.0), spring kept.
  - Statically: 99% of targets held at today's strength.
  - In simulation: 82% within 10 cm (by bin: 21 / 85 / 100 / 100%).
- **Motors** are strong enough statically (99% with 1.5× margin). My simple test controller does poorly with them because pure torque has no stiffness.
- **Not settled:** targets under 0.55 m. They can be held, but the simple controller rarely gets there (21% at best). Reaching them needs a coiling path, which is a control problem.
- **Bug found and fixed while doing this:** `tt.xml`'s `gear` default is bound when the module is imported, so changing `tt.GEARK` later has no effect unless `gear` is passed explicitly. Earlier runs never changed it, so they are unaffected.

## 2026-12-05 — More design: near targets and speed (owner chose "More design first")
- **Correction to the entry above.** My simulation check compensated gravity for the target pose, not the current pose. That made near targets look unreachable, and I wrongly said they need a coiling path. With proper compensation (computed torque at the current pose plus joint feedback), a straight path works.
- **Corrected, within 10 cm after 5 s, all 153 targets:**

  | Design | Strength 1.5 (today) | Strength 3.0 |
  |---|---|---|
  | Today's muscles (set point 0.6) | 12% | 34% |
  | Muscles, set point 1.2 | 35% | 90% |
  | Proposed muscles, set point 2.4 | 86% | 100% |
  | Set point 2.4, no spring | 97% | 100% |
  | Motors | 99% | 99% |

  Motors need a derivative gain of 0.1; at 0.5, the explicit feedback is unstable.
- **Prediction check (written in the first entry):** "near targets need a coiling path". Wrong, because of the controller bug above.
- **Speed (reference jumps in 0.2 s, strength 3.0):** median time until the tip stays within 10 cm, by distance bin:
  - Proposed muscles: 1.4 / 1.4 / 1.9 / 2.1 s
  - Motors: 1.3 / 1.6 / 3.0 / 3.5 s (far poses sway)

  Peak joint speeds used: about 2 rad/s for muscles, about 4 rad/s for motors. The reach task gives 2 s per target, which is tight.
- **Conclusion:** today's muscles (set point 0.6) were the body flaw. A set point of about twice the joint limit, plus double strength, makes every target reachable by a standard controller. Motors were already capable, so the earlier motor failures were the brains.
- Files: `walk/DESIGN_tentacle.md`, `results/tentdesign.png`, `results/tentdesign_hold_*.json`.

## 2026-12-05 — Rerun of body-then-aim on the redesigned muscles (owner: "Yes" to the coordinator's plan)
- **Body:**
  - Muscles at set point 2.4 and strength 3.0 hold (env `MUSCTH=2.4 MUSCG=3.0`).
  - Joint range ±1.2 and spring 0.3, unchanged.
  - 3 s per reach target, and 3 s per command in the body school (`TPER=3`).
- **Lesson from the cognition schools:** a shared rule in relative coordinates carries to new ranges.
  - The nerve now carries only tip-minus-target (`NREL=1`). The aimer therefore sees the error and its own last command, which makes it a feedback rule.
  - Practised distances are 0.55–1.3 m (`RMIN/RMAX`). The test also uses held-out bins 0.35 and 0.45 m (nearer than practised) and 1.45 and 1.55 m (farther).
- **Arms, 3 seeds each:**
  - body (12 units) + aimer
  - body (20 units) + aimer
  - single cell from scratch (eye at the base, same 400-generation budget)
  - reference: today's motors, body 12 + aimer, same task

  Commands go up to curl 1.2 and lean 1.2. Script: `walk/m24_queue.sh`. Names end in `_m24` / `_motor3s`. 12 runs on 4 cores, about 8–9 h.
- **Predictions (before running):**
  1. Muscle body cells pass the bars (held error < 0.15 rad, spread < 10 cm) in at least 2 of 3 seeds at 12 units. Motor body cells pass in at most 1 of 3, because they have no stiffness of their own.
  2. At the practised bins (0.8 and 1.2 m), at least one muscle arm gets 50% or more within 10 cm in at least 2 of 3 seeds. Before, it was 0% at 0.8 m.
  3. At the held-out bins, body + relative aimer keeps at least half of its practised-bin rate in 2 of 3 seeds. The single cell keeps less than half.
  4. Body + aimer on muscles beats the motor reference at the practised bins.
  5. No learned arm matches the design-phase controller (100% within 10 cm).

## 2026-12-05 — Results: body-then-aim on the redesigned muscles (12 runs, 3 seeds per arm)
- **Infrastructure:** this machine stops background jobs when I go idle. Runs now save every generation (atomic) and were trained in 9-minute foreground chunks (`walk/chunk.sh`), 56 chunks in all.
- **Body school** (held error / tip spread for the same command; bars are < 0.15 rad and < 10 cm):
  - Muscle 12 units: 0.185 / 18.0, 0.133 / 17.0, 0.150 / 5.4 (that last seed misses the error bar by 0.0003).
  - Muscle 20 units: 0.147 / 14.3, 0.181 / 19.0, 0.156 / 18.9.
  - Motors: 0.201 / 27.8, 0.151 / 21.9, 0.211 / 26.8.
  - 0 of 9 pass both bars. Muscles hold shapes better than motors.
- **Reach test, % within 10 cm (mean end distance in cm), 30 targets per bin.** Bins: 0.35 and 0.45 m are held-out near, 0.8 and 1.2 m are practised, 1.45 and 1.55 m are held-out far.

  | Arm | 0.35 | 0.45 | 0.8 | 1.2 | 1.45 | 1.55 |
  |---|---|---|---|---|---|---|
  | Single cell (control), seed 1 | 0 (17) | 30 (13) | **77 (8)** | 3 (19) | 3 (29) | 3 (34) |
  | Single cell, seed 2 | 0 (23) | 13 (16) | **50 (13)** | 27 (18) | 7 (25) | 0 (30) |
  | Single cell, seed 3 | 0 (16) | 23 (13) | **63 (10)** | 3 (19) | 0 (26) | 0 (32) |
  | Body 12 + aimer, seeds 1–3 | 0–37 | 0–27 | 0 (50–65) | 0 (44–89) | 0 | 0 |
  | Body 20 + aimer, seeds 1–3 | 0–30 | 0–23 | 0 (47–61) | 0 (67–88) | 0 | 0 |
  | Motor body + aimer, seeds 1–3 | 0–20 | 0–43 | 0 (42–83) | 0 (65–81) | 0 | 0 |

- **What happened:**
  - **The single cell now reaches at 0.8 m:** 50–77% within 10 cm, 3 of 3 seeds. With the old muscles it was 0%. The redesign made the body capable.
  - **Body + aimer failed in 9 of 9 runs.** The aimers learned to curl into a ball by the ceiling. That is why they "hit" some near held-out targets (0.35 / 0.45 m) and nothing else.
  - **Cause: my command range.** Curl up to 1.2 rad per joint means any curl above about 0.4 asks for a tight ball (seen in the mid-run videos). So the body school practised mostly balls, and the aimer found no useful shapes. The range was meant to cover near targets but should have been about 0.4–0.5 for curl, with lean widened.
  - **Relative inputs did not carry the single cell to held-out distances.** At 0.45 m it keeps 13–30% (under half of its 0.8 m rate in 3 of 3). At 0.35, 1.45 and 1.55 m it gets 0–7%. It is also weak at the practised 1.2 m (3–27%).
- **Predictions:**
  1. Failed for muscles (0 of 3 pass); held for motors (0 of 3).
  2. Held: the single cell reaches 50% or more at 0.8 m in 3 of 3, though not at 1.2 m.
  3. Body + aimer carrying to held-out distances: failed (0% even at the practised distances). The single cell keeping under half: held.
  4. Failed: muscles and motors tie at 0%.
  5. Held.
- Videos: `videos/final_m24_body3_cell1.gif` (body cell and single cell), `videos/final_m24_body1_aimer1.gif` (the aimer balls up).

## 2026-12-05 — Touch-only school (owner: "the tentacle doesn't move, only feels and tries to imagine what it is touching")
- **World** (`walk/tenttouch.py`): 8 segments hang still. An object is pressed in from one side at a chosen spot (segment, place along it, side): it approaches for 0.4 s, presses for 0.4 s and holds for 0.4 s.
  - Shapes: round (cylinder), square (box, any rotation), long (capsule lying in the plane, any rotation). Size 3–15 cm. Squeeze 4–25 mm.
- **Skin:** 16 pressure points per segment (8 along each side, 2.5 cm apart). Each reads how far the object squeezes a 1 cm elastic skin. I did not use MuJoCo contacts here: they give one point per touch, which hides the shape.
- **Brain:**
  - One shared cell per segment (a GRU, 48 units) reads its 16 points and messages from its two neighbours every 0.02 s. It never sees its own index.
  - Readouts:
    - where: which segment, where along it, which side;
    - what: shape, size, pressing force;
    - imagine: it draws the object's outline on a 24×24 grid (36 cm square) centred on the touch, in the arm's own frame.
  - Easy first: the first 3 of 30 epochs use only big, firm touches.
- **Training data:** 12,000 touches on segments 1–5 only.
- **Tests:**
  - new touches on segments 1–5;
  - segments never touched in training (0, 6, 7);
  - bigger objects (16–20 cm, never seen);
  - firmer presses (30–40 mm, never seen);
  - the same brain on a 12-segment tentacle.
- **Controls:**
  - untied: each segment has its own cell, so it knows where it is;
  - shuffled: each skin is paired with another touch's answers.
- **Runs:** 3 seeds each, 9 runs.
- **Predictions (before running):**
  1. Shared brain, new touches on trained segments: shape 85% or more (chance 33%), size within 1.5 cm, segment exact 90% or more, outline overlap (IoU) 0.6 or more, beating the "average outline" guess. In 3 of 3 seeds.
  2. On segments never touched, the shared brain keeps shape and size within 5 points / 0.5 cm of its trained-segment scores. The untied brain drops to near chance on where (segment), and by 20 points or more on shape. In 3 of 3 seeds.
  3. Bigger objects: shape holds within 10 points; size is underestimated (error above 2 cm), because answers saturate at the trained range.
  4. Firmer presses: shape and where hold; force is underestimated.
  5. 12 segments: where holds (over 80% within ±1 segment); shape drops by 10 points or more, because the spacing of pressure points changes.
  6. Shuffled: shape about 33%, segment about 20% (1 in 5), outline no better than the average guess.
- **Hardest part, as I expect it:** round vs long seen end-on look alike. With a single pressed point, curvature is the only cue.

## 2026-12-05 — Touch-only school: results (9 runs, 30 epochs, 3 seeds per variant)
Shared brain, range over 3 seeds. Shape chance is 33%. Size "guess" means always answering the training median; outline "guess" means always drawing the average outline.

| Test | Shape | Segment exact (±1) | Side | Size error | Force error | Outline IoU (guess) |
|---|---|---|---|---|---|---|
| Trained segments | 69% | 93% (98) | 98–99% | 2.5–2.6 cm (guess 3.0) | 9–10% | 0.60–0.62 (0.54) |
| Never-touched segments 0, 6, 7 | 48–50% | 57–64% (97) | 97–98% | 3.0–3.4 (2.9) | 30–43% | 0.50 (0.52) |
| Bigger (16–20 cm) | 68–70% | 74% (98) | 98% | 7.2–8.0 (9.0) | 9–11% | 0.59–0.63 (0.44) |
| Firmer (30–40 mm) | 61–66% | 97% (100) | 100% | 2.5–2.6 (2.9) | 16–24% | 0.56–0.58 (0.48) |
| 12-segment tentacle | 56–63% | 79–81% (98–99) | 99% | 3.0–3.3 (3.0) | 11–14% | 0.55–0.56 (0.54) |

- **Shape by class, trained segments, seed 1:** round 81%, square 87%, long 42%. Long is mostly mistaken for round, as expected.
- **Untied control** (each segment has its own cell):
  - Trained segments: shape 65–66%, segment 92–93%. About the same as shared.
  - Never-touched segments: segment exact 0%, ±1 56–62%, side 67–70%, shape 36–37% (chance), outline 0.44–0.45 (below the guess).
- **Shuffled control:** shape 30–36%, outline equal to the guess. There is no leak.
- **Predictions:**
  1. Failed. Shape is 69% against a predicted 85% or more, and size error 2.5 cm against 1.5. Where (93%) and outline (0.60 vs 0.54 guess) passed.
  2. Partly held:
     - Where carried to never-touched segments: ±1 segment 97%, side 97–98%, against the untied brain's 56–62% / 67–70%.
     - Shape did not carry: down 20 points to 48–50%. But it is still above the untied brain's chance level.
     - Untied near chance on where: held for exact segment (0%).
  3. Held: shape holds on bigger objects (68–70%), and size is underestimated (error 7–8 cm).
  4. Held: firmer presses keep shape and where; force is underestimated (16–24%).
  5. Held: 12 segments, ±1 segment 98–99%, shape down 6–13 points.
  6. Held.
- **Reading:**
  - The shared local rule carries where things touch to parts of the arm and arm lengths it never trained on, which the untied brain cannot do.
  - What the thing is (shape, size) is learned only weakly. Size barely beats guessing.
  - Possible reasons: depth and size are confounded on a single press (a small object pressed hard looks like a big one pressed lightly), pressure points are 2.5 cm apart, and losses were still falling at epoch 30.
  - The drawings are blurry average blobs placed in the right spot.
- Figure: `videos/touch_imagine.png`.

## 2026-12-05 — Touch school, double press (owner: "Do it", the coordinator's suggestion)
- **Change:** the object approaches, squeezes lightly (2–5 mm, never more than 80% of the final squeeze) over 0.3 s, holds 0.3 s, then presses on to the final squeeze and holds. 90 readings instead of 60. Everything else is unchanged: same sizes, shapes, segments and held-out sets (`PRESS=2`, files `touch2_*`, runs `ttouch2_*`).
- **Arm:** shared brain, 3 seeds, 30 epochs, compared against the single-press results above.
- **Predictions (before running):**
  1. Size error on trained segments drops from 2.5 cm to 1.8 cm or less, in 3 of 3 seeds.
  2. Shape rises by 5 points or more (from 69%), mostly on long objects.
  3. Force error stays about the same (around 10%), and where stays at 93% or more.
  4. Never-touched segments: shape stays about 20 points below trained segments, so the double press does not fix generalisation of "what".

## 2026-12-05 — Touch school, double press: results (shared brain, 3 seeds, 30 epochs)

| Test | Shape, double (single) | Segment exact | Size error | Force error | Outline IoU |
|---|---|---|---|---|---|
| Trained segments | **73–76%** (69%) | 91–92% (93) | 2.4–2.5 cm (2.5–2.6) | 8–13% (9–10) | 0.59–0.63 (0.60–0.62) |
| Never-touched segments | 52–53% (48–50) | 55–60% (57–64) | 3.1–3.4 (3.0–3.4) | 28–37% | 0.46–0.51 (0.50) |
| Bigger | 72–74% (68–70) | 76–77% | 7.7–8.3 (7.2–8.0) | 8–12% | 0.55–0.60 |
| Firmer | 66–69% (61–66) | 96–97% | 2.5–2.6 | 17–28% | 0.54–0.56 |
| 12 segments | 62–63% (56–63) | 79–80% | 3.1–3.2 | 10–15% | 0.55–0.56 |

- **Shape by class, trained segments** (round / square / long):
  - double press: 72–82 / 82–89 / 58–69%
  - single press: 73–81 / 87–89 / 40–48%
  - **The gain is all on long objects (+15 to +27 points).** Seeing the contact grow from light to firm tells a capsule's side from a cylinder.
- **Size did not improve** (2.4–2.5 cm against a 3.0 cm guess). So my explanation, that depth and size are confounded on a single press, was wrong or not the main limit. Remaining suspects: pressure points 2.5 cm apart, and the readout.
- **Predictions:**
  1. Size at 1.8 cm or less: failed.
  2. Shape up 5 points or more: held in 2 of 3 seeds (+6, +7; the third +4). It was mostly long objects, as predicted.
  3. Force held. Where (93% or more) failed slightly (91–92%).
  4. Held: unfelt segments still about 21 points lower on shape.

## 2026-12-05 — Touch then grab (owner: "Let's do 5 then", the coordinator's suggestion 5)
- **Question:** does the touch school's guess (where, side, shape, size) let the redesigned-muscle arm grab what it feels?
- **World** (`walk/tentfeel.py`): the touch school's double press, unchanged (segments 1–5, round / square / long, 3–15 cm), on the arm with the redesigned muscles (set point 2.4, strength 3.0).
  - The arm stays still while it feels (1.8 s). Then the hand keeps the object pressed 1 mm into the arm for 1 s while the arm acts.
  - Then the hand lets go: 2 s free. **Held** means the object's centre ends less than 10 cm below where it was let go. Mass 0.1 kg.
  - **Suckers are off.** With them on, one sucker on the touched segment holds 0.1 kg, and the plain contact sense already says which segment. So the arm must hold the object by its shape.
- **The touch school's weights were not in the bundle**, so I retrained it here: same data seeds, `PRESS=2`, shared brain, 3 seeds, 30 epochs.
  - Its own test: shape 73 / 75 / 76%, segment 91 / 92 / 91%, side 98%, size off by 2.45 / 2.44 / 2.38 cm. This matches the earlier runs.
  - On this task's 300 test touches: segment 90–92%, side 98–99%, shape 68–70%, size off by 2.7–2.8 cm.
- **Touch bank:** 2,000 touches for training and 300 for testing (new draws, seeds 77,000+), with each school seed's guesses (`runs/feel_bank.npz`, `runs/feel_guess_<s>.npz`).
- **Exact local rule first** (no learning). Every joint below the touched segment curls towards the touched side to the joint limit (1.2 rad). Joints above it stay straight. Each muscle pair is co-contracted, with gravity compensation (the design phase's GCOMP).
  - Settings were searched on 120 training touches told the true touch (`results/feel/feel_design.json`):
    - without gravity compensation: 0% held in every setting;
    - curling only 2–3 joints: 66% or less;
    - starting below the object's lowest point instead of right below the touched segment: worse;
    - straight arm: 0%;
    - the chosen rule (68% held) curled the wrong way: 2%.
  - A lean of the touched joint away from or towards the object, sized for small objects, did not help (ad hoc check on 150 touches, 33–75% against 77%).
- **Rule results, 300 test touches** (`results/feel/feel_rule.json`):

  | Rule fed with | Held | Round / square / long | Seg 1 / 2 / 3 / 4 / 5 |
  |---|---|---|---|
  | True touch | **72%** | 50 / 89 / 75 | 94 / 89 / 74 / 69 / 36 |
  | Touch school's guess, seeds 1 / 2 / 3 | **65 / 65 / 65%** | 50 / 79–81 / 64–65 | 87–91 / 77 / 68 / 56–62 / 36 |
  | No touch school (contact sense gives the segment, side a coin, median size) | **33%** | 29 / 42 / 29 | 38 / 37 / 41 / 33 / 17 |

  - The guess loses 7 points against the truth. Almost all of the loss is the wrong segment: when the guessed segment is wrong (8–10% of touches), 24% are held, against 69% when it is right. The side is wrong on 1–2% of touches, and those are 0% held.
  - **This rule uses only where and the side.** Shape and size do not enter it, and the one size-based variant I tried did not help.
- **Learned arm, now running:**
  - The m24 reach cell (`tskill_reach_<s>_musc_eye_radial_scratch_m24`) gets 6 new sockets with zero weights at the start: where the touch is relative to this segment, side, size, and shape (3).
  - The nerve's tip-minus-target points at the object's estimated centre.
  - Arms: `FEEL=guess`, `FEEL=true`, `FEEL=none` (sockets and target zero; the plain contact sense remains). 3 seeds each, ES with 200 generations, population 64, 4 touches per candidate.
  - Score: minus the mean drop after letting go (/ 0.5 m), plus 0.2 × segments touching (up to 3) / 3.
- **Predictions for the learned arm (written at generation 10, before any result):**
  1. The guess cell beats the no-touch control by 15 points or more held, in 3 of 3 seeds.
  2. The guess cell is within 10 points of the true-touch cell, in 2 of 3 seeds.
  3. Taking the feel input away from a trained guess cell drops it to the control's level or below, in 3 of 3 seeds.
  4. No learned cell beats the exact rule fed with the guess (65%); at most 1 of 3 seeds does.
  5. The no-touch control stays at 40% or below, because it cannot tell the side.

## 2026-12-06 — Touch then grab: results (rule, live retries, 9 learned cells)
- **Live learning (owner 2026-12-05 23:53: "The main branch has used live learning successfully before, should we?").**
  - The arm has no imagined copy of the object, so dreaming does not apply here. Instead: try, feel whether it held, and if not, rule out that guess and try the next most likely one.
  - The hand presents the same object again at the same spot. `python tentfeel.py live` → `results/feel/feel_live.json`.
  - guess: the touch school's top 3 (segment × side), ranked by P(segment) × P(side).
  - none: the contact segment with a coin side, then the other side, then the segment below.

  | Exact rule fed with | 1st try | by 2nd | by 3rd | Tries when held |
  |---|---|---|---|---|
  | Touch school's guess, seeds 1 / 2 / 3 | 65 / 65 / 65% | 73 / 73 / 73% | **76 / 75 / 75%** | 1.16–1.17 |
  | No touch | 33% | 67% | **70%** | 1.57 |
  | True touch, one try | 72% | | | |

  - Retries fix most wrong-segment guesses. After 2–3 tries the guess beats one try with the true touch.
  - Retries also close most of the no-touch gap, because its second try is just the other side. **Touch mainly buys getting it right the first time.**
- **Learned cells:** the m24 reach cell plus 6 feel sockets, ES for 200 generations. Tested on the 300 held-out touches (`python tentfeel.py eval` → `results/feel/tfeel_eval.json`; per-run files `results/feel/tfeel_<feel>_<seed>.json`).
  - **Held** means less than 10 cm below the release point.
  - **Caught** means still touching the arm at the end and less than 50 cm down. Caught is checked on the last frame only, so a bounce can make it read lower than held.

  | Cell | Held, seeds 1 / 2 / 3 | Caught | Feel input taken away | Fed the other source |
  |---|---|---|---|---|
  | No touch (control) | 44 / 47 / 61% | 40 / 43 / 45 | – | – |
  | Touch school's guess | **75 / 64 / 45%** | 65 / 59 / 67 | 43 / 3 / 43 | true: 75 / 61 / 39 |
  | True touch | **78 / 73 / 78%** | 72 / 69 / 82 | 19 / 3 / 1 | guess: 77 / 69 / 72 |
  | Reach cell before training (any arm) | 0–13% | | | |

  - By shape (round / square / long), true cells: 46–52 / 93–94 / 79–90%. Round objects are the hard case for both the rule and the cells.
  - **The cells found a different grab from the rule** (`videos/feel_grab.gif`, 3 test touches × 5 arms). The touch cells push the lower arm out sideways into a flat shelf under the object. The no-touch cells (seeds 1 and 3 seen) curl into a ball high up near the ceiling.
  - No-touch seed 3 is lopsided: 84% held when the object is on the + side, 40% on the − side. I have not checked how it does better than a coin.
  - Guess seed 3 catches 67% but holds only 45%: the object drops more than 10 cm into its shelf. Its weakness is not the school's errors, since fed the true touch it holds 39%.
  - True-touch cells lose only 1–6 points when fed the school's guess instead. **So the school's guess is nearly as good as the truth for the learned arm too.**
- **Predictions:**
  1. Guess beats the control by 15 points or more in 3 of 3: **failed**, 2 of 3 (+31, +17, −16; seed-matched).
  2. Guess within 10 points of true in 2 of 3: **held** (−3, −9, −33).
  3. Feel taken away drops the guess cell to the control's level or below in 3 of 3: **held** (43 vs 44, 3 vs 47, 43 vs 61).
  4. At most 1 of 3 guess cells beats the rule with the guess (65%): **held** (only seed 1, 75%). Not predicted: all 3 true-touch cells beat the rule with the true touch (73–78% against 72%).
  5. Control at 40% or below: **failed** (44 / 47 / 61%). Without being told, the learned cells beat the no-touch rule (33%) by 11–28 points.
- **Reading:**
  - Feeling where and which side is what a grab needs. Shape and size barely enter: the rule ignores them, and the school's size guess is poor anyway.
  - The exact rule shows this cleanly: 72 / 65 / 33% for true / guess / none.
  - The learned cells agree on average (true 76, guess 61, none 51), but with a large spread across seeds.
  - Live retries on the rule are the strongest arm here: 75% with the guess within 3 tries, at 1.2 tries on average.
- **Compute:** the cloud container (4 cores, no GPU), about 2 h for the 9 ES runs in parallel. The retrained touch-school weights are `walk/runs/ttouch2_shared_<s>.pt`.
- **Next ideas, not started:**
  - Give the learned cell retries (its own state carried over a drop).
  - A hook shaped for round objects.
  - Suckers back on with a heavier object, so that both shape and suckers are needed.

## 2026-12-06 — Touch then grab on a finer arm: 16 segments of 10 cm (owner: "Would it be too expensive to increase the resolution of the tentacles? More and shorter segments" → "Yes")
- **Same arm length (1.6 m), same muscle rule.** Muscle strength and stiffness scale with each joint's load, as always (`tentacle.xml(n)`). Touches land on the same stretch of arm, 0.2–1.2 m below the ceiling (segments 2–11 of 16).
- **Code:** `walk/tentfeel.py` takes `NSEG=16`; files carry `_n16`. `walk/tenttouch.py` takes `DSET=_n16` for its data files (data made with `n=16`, segments 2–11, same sizes, presses and seeds).
- **Cost** (cloud CPU, one process, no other load):
  - physics: 102,700 steps/s for 8 segments, 69,900 for 16 (1.5× slower, still 140× real time);
  - one 3 s grab episode with the rule: 52 ms vs 65 ms (1.25×);
  - touch-school training: 30 epochs took about 1,250 s against about 800 s (1.6×; 3 seeds in parallel each time).
- **Touch school on 16 segments** (3 seeds; 8 pressure points per side per segment, so 1.25 cm apart instead of 2.5; brain unchanged):
  - shape **80–82%** (8 segments: 73–76%); place along the arm off by **2.4 cm** (3.3–3.8);
  - side 99.9% (98%); size off by 2.3–2.5 cm (2.4, unchanged);
  - segment exact 82–83%, but the segments are half as long; within ±1 segment 99.4–99.6%.
  - On this task's 300 test touches: segment 85–86%, side 100%, shape 79–81%, size off by 2.4 cm.
- **Rule re-tuned** on 120 true training touches (`results/feel/feel_design_n16.json`):
  - The 8-segment rule (every joint below the touch to 1.2 rad) holds only 48% here. Every 10 cm segment turning 1.2 rad coils too tight.
  - Best: **the 4 joints below the touched segment curl 0.8 rad each** (73%). All joints at 0.8 gives 70%; 6 joints at 0.8 gives 68%.
  - Straight arm: 0%. The chosen rule curled the wrong way: 4%.
- **Rule on the 300 test touches** (`feel_rule_n16.json`, `feel_live_n16.json`; the runs with all joints at 0.8 are kept as `*_n16_m16.json`):

  | | 8 segments | 16 segments |
  |---|---|---|
  | True touch | 72% | **78%** |
  | Touch school's guess, seeds 1 / 2 / 3 | 65 / 65 / 65% | **76 / 76 / 76%** |
  | No touch (coin side) | 33% | 35% |
  | Guess, up to 3 tries (by try 1 / 2 / 3) | 65 → 73 → 75% | **76 → 85 → 88%** (1.16–1.18 tries) |
  | No touch, up to 3 tries | 33 → 67 → 70% | 35 → 73 → 78% (1.63 tries) |
  | Round / square / long, true touch | 50 / 89 / 75% | **76** / 79 / 79% |
  | Small (under 9 cm) / big, true touch | 58 / 86% | **83** / 73% |

  - **Round and small objects improve most** (+26 and +25 points). The shorter segments make a tighter hook. Big objects lose 13 points, because the 4-joint hook is only 40 cm long.
  - **The guess is now within 1–2 points of the truth** (7 points on 8 segments). A wrong segment is now only 10 cm off: those grabs hold 53–60%, against 24% on 8 segments.
  - Touches on the lowest segment (11) are weakest (42%), because only 4 short segments are left below it.
- **Learned cells on 16 segments:** the same 9 runs as before (none / guess / true × 3 seeds, the m24 reach cell plus 6 sockets, ES 200 generations), started 2026-12-06 ~05:10 UTC. Results to follow.

## 2026-12-06 — Touch then grab on 16 segments: learned cells, and a loophole in "held" fixed
- **Loophole.** Seed 2 of the 16-segment cells (all three arms) learned a catapult. During the hand-held second, the arm presses hard into the object; at let-go the object is flung up past the ceiling (up to 10 m). My first test of "held" only asked that the object end less than 10 cm *below* where it was let go, so a flung object counted as held. The 8-segment cells did not do this (above the ceiling in 0–1% of episodes).
- **Fix** (`walk/tentfeel.py`):
  - **held** now also needs the arm to touch the object in the last 0.2 s;
  - **launched** = the object went above the ceiling;
  - `SCORE2=1`: going up more than 50 cm costs like falling.
  - The old result files are kept as `*_v1heldbelow.json`.
- **Rechecked with the fixed test:**
  - Every rule result is unchanged: 8 and 16 segments, one try and retries.
  - The 8-segment cells move by 3 points or less (`tfeel_eval.json`): none 43 / 46 / 58%, guess 74 / 64 / 45%, true 78 / 73 / 78%. The earlier entry's numbers stand to within 3 points.
- **Seed 2 on 16 segments** was retrained with `SCORE2=1` (`TAG=_score2`, 3 runs). Seeds 1 and 3 were trained with the first score but never launched (0%), so they are kept.

| Learned cell, held, seeds 1 / 2 / 3 | 8 segments | 16 segments |
|---|---|---|
| No touch | 43 / 46 / 58% | 36 / 26* / 25% |
| Touch school's guess | 74 / 64 / 45% | **80** / 61 / 45% |
| True touch | 78 / 73 / 78% | 73 / **79 / 82%** |
| Round objects, true touch | 46 / 43 / 52% | **58 / 73 / 63%** |
| Round objects, guess | 45 / 34 / 22% | **61 / 49 / 33%** |

  \* none seed 2 still flings 23% of objects over the ceiling, even with `SCORE2`.
  - Feel taken away: the 16-segment guess and true cells drop to 0–4%. Fed the guess instead of the truth, true cells lose 1–2 points.
  - **Video:** `videos/feel_grab_n16.gif`. The 16-segment cells wrap a real curl around the object; the first-score seed 2 shows the catapult.
- **Reading, 8 → 16 segments:**
  - **The exact rule gains most:** guess 65 → 76%, with 3 tries 75 → 88%, round objects 50 → 76%.
  - The learned cells with touch gain on round objects (+15 to +30 points for true touch), but not on average. The seed spread is still large: guess 45–80%.
  - The no-touch cells get worse on 16 segments (25–36% against 43–58%). Without knowing the side, the finer arm's tighter curls miss more often.
  - Lesson: check how a success test can be gamed. The loophole was there on 8 segments too; those cells just never found it.

## 2026-12-06 — Grab by feel: train small, combine, apply big (owner: "I would still prefer to do the method of train small, combine and apply big")
- **Why:** the single learned cells swing from 45% to 80% across seeds, and the exact rule with retries beats them all.
- **Exact local rule first, made scale-free** (`walk/tentcomb.py rule`): a joint within 0.4 m below the touched segment curls towards the touched side by 8 rad/m × its segment length (capped at the joint limit), with gravity compensation.
  - True touch, 300 touches per arm (`results/feel/comb_rule.json`): **8 segments 68%, 12: 77%, 16: 83%, 24: 80%**; round objects 46 / 71 / 82 / 70%.
  - One rule, set in metres, works at every resolution. This is the target the small schools copy.
- **Small schools, trained on 8 and 12 segments only:**
  - **feel:** the touch school (unchanged).
  - **bend:** a fresh shared cell (16 units) copies the rule's muscle commands by gradient (behaviour cloning with DAgger, through its neighbour messages).
    - Its touch sockets are in metres: where the touch ends relative to this joint (/ 0.4 m), side, and its own segment length.
    - It must learn the gravity load from its own senses and messages; the rule reads it from MuJoCo.
  - "Hold on" is left out for now: the rule already holds once the hook is made.
- **Combine:** the touch school's guess goes into the bend cell's sockets, with no training together.
- **Apply big:** 16 and 24 segments, never trained on. On 24 segments the 16-segment touch school is used unchanged (its pressure points are then 0.83 cm apart, never seen).
- **Predictions (before the bend runs):**
  1. The bend cell with the true touch reaches 80% or more of the rule's held rate on 8 and 12 segments, in 2 of 3 seeds.
  2. On 16 and 24 segments, unchanged, it keeps 70% or more of the rule's held rate, in 2 of 3 seeds.
  3. Combined with the touch school's guess on 16 segments, it comes within 10 points of itself with the true touch, in 2 of 3 seeds.
  4. Without touch input it holds 10% or less.
  5. The seed spread is under 15 points on 16 segments, against 35 points for the single ES cells.

## 2026-12-06 — Train small, combine, apply big: results (bend school 3 seeds × 2 training sets; 300 test touches per arm size)
- **Bend school:** 8 rounds of DAgger, 40 episodes per arm size per round, 300 gradient steps per round. About 5 minutes per seed on one core, against about 2.5 h for one ES cell.
- **Trained on 8 and 12 segments** (`results/feel/comb_apply.json`), held, seeds 1 / 2 / 3:

  | Segments | Bend + true touch | Bend + touch school's guess | Bend, no touch | Exact rule, true / guess |
  |---|---|---|---|---|
  | 8 (trained) | 61 / 63 / 61% | 56 / 58 / 54% | 0–3% | 63 / 58% |
  | 12 (trained) | 75 / 81 / 81% | 68 / 76 / 73% | 0–2% | 80 / 71% |
  | **16 (new)** | 63 / 75 / 76% | **61 / 72 / 73%** | 0–7% | 82 / 77% |
  | **24 (new)** | 35 / 54 / 45% | 33 / 51 / 42% | 0–24% | 78 / 73% |

- **Trained on 8, 12 and 16 segments** (`comb_apply_8to16.json`), held, seeds 1 / 2 / 3:

  | Segments | Bend + true touch | Bend + guess | No touch | Rule, true / guess |
  |---|---|---|---|---|
  | 16 (trained) | 75 / 70 / 88% | 71 / 66 / 81% | 0% | 82 / 77% |
  | **24 (new)** | 76 / 59 / **93%** | 72 / 55 / **87%** | 0% | 78 / 73% |

- **Touch school on bigger arms:** the 16-segment school gets the side right 100% of the time on 24 segments (its pressure points closer than it ever felt), and the exact segment 75–77% (shorter segments).
- **Predictions:**
  1. At least 80% of the rule's rate on the trained sizes, 2 of 3: **held**, 3 of 3 (94–100%).
  2. At least 70% of the rule on the new sizes, 2 of 3: **held for 16** (77 / 92 / 93%), **failed for 24** (44 / 69 / 57%) when trained on 8 + 12 only. Trained on 8 + 12 + 16, 24 segments gets 97 / 76 / 119%.
  3. Guess within 10 points of true on 16, 2 of 3: **held** (−1, −3, −4).
  4. No touch at 10% or less: **held**, except one 24-segment seed at 24%.
  5. Seed spread under 15 points on 16: **held** (13 true, 12 guess; single ES cells: 35). On 24 the spread is large again (59–93).
- **Reading:**
  - Train small, combine, apply big works when "big" is up to about 1.5× the biggest trained size. From 12 to 16 segments the cell keeps 77–93% of the rule; from 12 to 24 it does not.
  - Adding 16 to the training makes 24 work, and one seed beats the exact rule there (93% against 78%).
  - The combination needs no joint training: the touch school's guess costs 3–6 points against the true touch.
  - Compared with the single ES cells on 16 segments (guess 80 / 61 / 45%), the combination is steadier (61 / 72 / 73%, or 71 / 66 / 81% when also trained on 16) and costs about 30× less compute. But it has not beaten the exact rule on average.
  - The cell copies a rule, so the rule is still its ceiling, except where it happens to do better (seed 3 on 24).
  - "Hold on" was not needed as a school: the copied rule keeps holding after let-go.
- **Next ideas:** retries for the combined cell (the rule gained 12 points from them on 16 segments); and ES fine-tuning from the copied cell with the anti-fling score, to go past the rule.


## 2026-12-06: reach, feel, grab as one arm (part 1: world, scaffold, predictions)

Owner: "2, but I want the glue layer to also be trained (if we can stay away from the manual rules towards the end. Scaffolding is fine)"; "Use all of our learned lessons, eigen dials, scaling, layering etc"; "Volume topology too, a la fruit fly". Branch `claude/reach-feel-grab`.

- **World** (`walk/tentrfg.py`): an object (round / square / long, 3–15 cm) sits 0.5–1.3 m from the base at up to ±1.2 rad from straight down, held in place until 5 s, then let go; the episode ends at 7 s. Held = the arm touches it in the last 0.2 s and it ends less than 10 cm below where it sat; launched = it went above the ceiling.
- **Bug found and fixed (all earlier tentrfg numbers were wrong):** `tentrfg.py` imported `tentacle` before `tentfeel`, so `tentfeel`'s env defaults (MUSCTH 2.4, MUSCG 3.0, PRESS 2) came too late and the arm ran with the old weak muscles (MUSCTH 0.6; joints saturated near 0.45 rad under load). Check: the old bend experiment (scale-free rule, true touch, 16 segments, 40 touches) gives 7% held with the wrong import order and 80% with the right one, in both the old and the new world. Now `tentfeel` is imported first.
- **Scaffold (hand-written, teacher only):** planned-pose reach (damped least squares on the planar chain: the point 0.6 m above the tip goes 15 cm above the object's centre on the base side, everything below hangs straight down; glide there over 2 s, then close in sideways 5 cm into the object over 1 s), latch on the first touch after 1 s of pressing, then a wrap reflex (every joint below the touched segment curls towards the touch at 2 rad/s until it or the next segment touches, then holds), with gravity compensation. Earlier tries that failed: Jacobian-transpose reach towards the centre (20–30% held, approaches from above), "hang beside" by online Jacobian steps (10–20%, does not converge), a kinematics helper with the wrong segment length (0–7%).
- **Scaffold results**, 100 objects (seed 31000), school/bend seed 1 (`walk/results/feel/rfg_scaffold_v1.json`):

  | Arm | Info at latch | Bend | Held | Caught | Touched |
  |---|---|---|---|---|---|
  | 12 segments | true contact | wrap reflex | 47% | 58% | 97% |
  | **16 segments** | true contact | wrap reflex | **66%** | 66% | 97% |
  | 24 segments | true contact | wrap reflex | 47% | 47% | 100% |
  | 16 | touch school's guess | wrap reflex | 64% | 64% | 97% |
  | 16 | true | scale-free rule (tentcomb) | 31% | 46% | 97% |
  | 16 | true | trained bend cell (tcomb_bend_1_8to16) | 31% | 47% | 97% |
  | 16 | reach only, no switch | | 0% | 0% | 97% |

  The older bend skills (trained on a straight hanging arm) halve on a bent arm; the new wrap reflex, which waits for each segment's own touch, does not.
- **Next: the trained volume** (`walk/tentglue.py`), no hand-written rule inside. One shared GRU cell per segment (H 32) with neighbour links (4 numbers up, 4 down), a hub per 4 segments (layering), 4 broadcast transmitters, long links only on every 4th segment to the segment half an arm away (fruit-fly small world, gate starts closed), and an eigen dial (one learned hidden direction scaled by 1 + tanh of transmitters and segment length). Inputs per cell: own joint 6, skin 16, object seen in its own frame 2, segment length / depth / distance to tip 3, clock 1. Copy the scaffold by behaviour cloning with DAgger (teacher acts in round 0, the student in rounds 1–3, the teacher labels in the shadow), on 12 and 16 segments; then ES on the glue only (hubs, transmitters, long links, dial) with the teacher gone, score held 1 + caught 0.5 + touching 0.2, launched −1. Test on 12, 16 and 24.
- **Predictions (written before the runs), 3 seeds:**
  1. The copied volume reaches at least 70% of the scaffold's held rate on 16 segments, 2 of 3 seeds.
  2. On 24 segments (never trained) it keeps at least 60% of its own 16-segment rate, 2 of 3.
  3. ES on the glue adds at least 5 points on 16 segments, 2 of 3 (I am unsure: ES on few parameters has been weak before).
  4. Nobody launches the object (≤2%).


## 2026-12-06: reach, feel, grab as one arm (part 2: the trained volume)

- **Run:** `python walk/tentglue.py bc S` (S = 1, 2, 3; DSET=_n16 PER=60 ROUNDS=8 BCSTEPS=400): behaviour cloning of the scaffold with DAgger, 60 objects × (12 and 16 segments) per round, teacher acts in round 0, the student in rounds 1–7, the teacher labels in the shadow. Then `python walk/tentglue.py es S` (GENS=15 POP=8 K=6, sigma 0.03): ES on the 435 glue numbers only (hubs, transmitters, long links and their gate, dial), the teacher gone, score held 1 + caught 0.5 + touching 0.2 − launched 1. Test: 100 new objects (seed 31000), `tentglue.py eval S`.
- **Code changes on the way:** a load sense per joint (the joint's gravity + spring load in muscle units, like a tendon organ) in the unused 6th own-sense slot; one output per segment (aR − aL, co-contraction sum 1, as the teacher). Without them the copy held 0–8% after 4 rounds (`glue_bc_1_v1noload.json`); with them 16% after 4 rounds (`glue_eval_1_r4.json`).
- **Students during copying** (their own training objects, 12 + 16 mixed): rounds 1–7 rise from about 1% to 39–58%; the teacher holds 58–65% on the same objects (`glue_bc_{1,2,3}.json`). Still rising at round 7, so more rounds would probably help.
- **Held on the 100 test objects** (`results/feel/glue_eval_{S}_r8.json`, `glue_eval_{S}_es.json`), seeds 1 / 2 / 3:

  | Arm | Scaffold (hand-written, true touch) | Volume copied | Volume after ES on the glue |
  |---|---|---|---|
  | 12 segments (trained) | 47% | 31 / 36 / 15% | 45 / 35 / 20% |
  | **16 segments (trained)** | **66%** | 55 / 57 / 52% | **60 / 61 / 54%** |
  | 24 segments (never trained) | 47% | 31 / 45 / 26% | 37 / 37 / 24% |

  Nothing was launched (0% everywhere). After ES the arm touches the object more often (12 segments: 65–79% → 94–96%).
- **Predictions:**
  1. Copy ≥70% of the scaffold on 16 segments, 2 of 3: **held**, 3 of 3 (83 / 86 / 79%; after ES 91 / 92 / 82%).
  2. 24 segments keeps ≥60% of its own 16-segment rate, 2 of 3: **failed**, 1 of 3 (56 / 79 / 50%; after ES 62 / 61 / 44%, so 2 of 3 after ES). Against the scaffold on 24 the volumes reach 66 / 96 / 55%.
  3. ES on the glue adds ≥5 points on 16 segments, 2 of 3: **failed** (+5, +4, +2). With 100 test objects one standard error is about 5 points, so this gain is not firm.
  4. No launches: **held**.
- **Reading:**
  - The whole skill (find, reach, press, feel, wrap, hold) now runs in one volume of shared cells with no hand-written rule in it, at 82–92% of the hand-written scaffold on 16 segments.
  - Copying needed many correction rounds: a student that copies the teacher's own runs perfectly (error 0.0002) still holds 1%, because small errors take it to poses the teacher never showed.
  - ES on the glue alone helped a little and was cheap (15 generations, about 30 min for 3 seeds), but did not go past the scaffold.
  - Scaling to 24 segments is weaker than with the earlier bend cell (trained on 8 + 12 + 16, 72–93%); here only 12 and 16 were trained, and the scaffold itself drops on 24 (47%).
  - Not done or not separated: which topology part matters (no ablation of hubs / long links / dial yet); the volume reads raw skin, not the touch school's guess; the planned "single ES cell" comparison was not run.
  - The reach still sees the object's position (the "eye" input), as the scaffold does.
- **Animation:** `walk/results/feel/glue_anim_2.gif` (rows: 4 test objects; columns: scaffold 16, volume 16, volume 24, seed 2 after ES).
- **Next ideas:** ablate hubs / long links / dial / transmitters to see what the topology does; more DAgger rounds; add 24 segments to training; ES on the whole volume rather than the glue only.


## 2026-12-06: topology test of the reach-feel-grab volume (lesions, no retraining)

Owner picked the topology test. Branch `claude/topology-test`. Predictions written first in `cog_smallworld/PREDICTIONS_topology.md`; full write-up in `cog_smallworld/RESULTS.md` part 4.
- **Code:** `walk/tentglue.py`: env `ABL` (comma list of hub, ll, tr, dial; default empty = unchanged) zeroes that part at run time (dial: gain forced to 1; tr: also removed from the dial's input). `walk/tentablate.py SEED` evaluates the ES volumes (`runs/tglue_es_{S}.pt`) intact, each part removed and all four removed, on the 100 test objects (seed 31000), 16 and 24 segments -> `results/feel/glue_ablate_{S}.json`. `walk/tentdialprobe.py` records the dial gain per tick -> `results/feel/glue_dialprobe.json`. The intact numbers reproduce `glue_eval_{S}_es.json` exactly.
- **Held, 16 segments, seeds 1 / 2 / 3** (intact 60 / 61 / 54%): no hubs 9 / 3 / 12%; no broadcast transmitters 17 / 20 / 0%; no long links 43 / 58 / 36%; no eigen dial 44 / 39 / 0%; all four removed 7 / 5 / 1%. 24 segments (intact 37 / 37 / 24%): 8 / 0 / 9, 7 / 22 / 0, 25 / 35 / 12, 29 / 32 / 1, 1 / 3 / 0%. Nothing launched (≤1%).
- **Dial:** a fixed per-arm gain (0.83 / 1.15 / 0.56), within 0.05 across 12, 16 and 24 segments; moves ±0.15 within an episode with the transmitters. Not a size knob.
- **Predictions:** transmitters ≥15 points: held (3 of 3), but hubs cost more in 2 of 3; hubs ≥10: held; long links ≤5: failed (−17 / −3 / −18); dial ≤5 and worse on 24: failed; all four <20%: held.
- **Caveat:** lesions show what the trained arm relies on, not what each part is worth if trained without it.
- **Next ideas:** retrain without each part (1 seed first); dial fed only by size; learned placement of the long links (as in the learned fold).
