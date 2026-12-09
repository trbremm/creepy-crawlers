## 2026-12-09 17:18 — Biped with human proportions: design and predictions


Owner 12-09 16:57 "why are the proportions so weird" -> chose "Rebuild with human proportions" (decision card). Builds on log
2026-12-09 13:57 (joint layer + arms).

**Why**: the body was Walker2d (23.7 kg; legs 0.95 m of a 1.45 m body; every part a 5 cm capsule at one density, so a ~4 kg torso
sat on ~12 kg of legs; heel at the ankle). That changes balance, not only looks.

**Body** (`BODY=human` in `biped/world.py`, default stays walker): 1.75 m, 70 kg from Winter's segment tables. Hip .93 m, knee .50,
ankle .07, shoulder 1.43, head centre 1.63. Trunk 34.8 kg + head 5.7 (+7 kg of arms when ARMS=0), thigh 7.0, shank 3.25, foot 1.0
(heel 6 cm behind the ankle, toe 20 cm ahead), arms 0.77 m and 3.5 kg each. Gears: hip, knee 300; ankle 200; shoulder 60 (Walker2d 100/40).
Same joints, names and order, so every brain runs unchanged. Fall = torso centre 0.45 m below its start (as before) or |pitch| > 1.

With the old gains (exact adders, worlds 900-901): standing falls at 2.6-2.8 s; walk board s3_r2 and layered s1 stay up but walk
backward (-1.8 to -2.8 m at command 0.6); layered s3 falls at 2-2.6 s. Re-school needed.

**Schools** (INIT = the robot body's gains, same recipe): stand s1-3 (GENS 40), layers shared s1-3 (GENS 50), layers + arms s1-3 (GENS 50), TAG _human / _human_arms.

**Predictions**: (1) standing on the human body holds forward shoves as well (≥ 86%) and backward shoves better than 0% (heel behind
the ankle gives a lever). (2) layered walking reaches ≥ the robot body's 75-87% up at 1x-3x (heavier trunk = slower, steadier
inverted pendulum). (3) arms help less than on the robot (3.5 kg arms against a 41 kg trunk, vs 2.1 against 4).

## Results (fresh worlds 900-902, exact + shelf sum_avg s1-s3 at ½x-3x)

**Standing** (`BODY=human JOB=stand NWORLD=3`, `eval_stand_human.json` vs robot `eval_stand.json`, same cases; 819 runs each):

| | robot exact / 1-3x / ½x | human exact / 1-3x / ½x |
|---|---|---|
| no push | 1.00 / 1.00 / .74 | 1.00 / 1.00 / .81 |
| forward 100-150 N | 1.00 / .88 / .22 | 1.00 / 1.00 / .81 |
| backward 100-150 N | 0 / 0 / 0 | 1.00 / 1.00 / .85 |

Prediction 1 ✓ (and more): the heel behind the ankle turns backward shoves from always lost into always held (3/3 seeds).
½x misses are one adder seed (s3 ½x: .33 across all pushes).

**Layered walking** (`BODY=human STILL=1 CLOCK=delay JOB=layers JOINTS=shared NWORLD=2`, `eval_layers_still_human.json` vs robot
`eval_layers_still_noarms.json`, same 11 cases incl. standing shoves; 792 part runs each):
- up on parts: all .95 vs .60; 1x-3x .99 vs .62; ½x .83 vs .53; backward shoves while told to stand .98 vs .12.
- speed at command 0 / .4 / .8 (parts): s1 .22/.45/.69, s2 .14/.60/.84, s3 .03/.49/.79 (robot .08-.22 / .11-.29 / .14-.33).
- mark miss median at 1x: .60 / .13 / .10 m (robot 2.05 / .66 / .36).
Prediction 2 ✓ by a wide margin. The robot body's speed compression (0.8 -> 0.3-0.5) was largely the body, not the board.
Caveat: the human schools started from the robot gains (INIT), so they had 50 more generations in total; the robot body's own
schools had plateaued (best ~1.04 vs human ~1.15), so most of the gap should be the body. Not tested: the old 4-adder walk board on the human body.
Toy-only finding: a sudden stop from 1.1 m/s fells gain seeds 1 and 2 about a second later in world 901 (the eval has no sudden stop).

**Arms on the human body** (`ARMS=1`, schools TAG _human_arms INIT = robot arms2 gains; `eval_layers_still_human_arms.json`, 792 part runs):
up all .90 (without arms .95); 1-3x .94 (.99); ½x .79 (.83); backward still shoves 1.00 (.98); walking shoves .96 (.97).
Plain walking worse in s1, s2 (.80-.82 at 1-3x). Speed .82-.86 at command .8 (better), mark miss at 1x .07-.18 m (better).
Arm gains disagree across seeds (ASW .42/-.49/.61, AV -.22/.10/-1.32, AP -1.06/.25/-1.29). Prediction 3 ✓: arms help less on a
41 kg trunk; on aggregate they cost a little. Toy: h_arms (seed 2).

Coordinator 12-09 17:51: re-check the slope effort layer (PRs 99, 104; tuned on the robot body) on the human body; PR 101 found the
biped's adders near gain 1 at 1x and hot at ½x, and that rescaling inputs made it creep at stand. Next job here: effort on the human body.
