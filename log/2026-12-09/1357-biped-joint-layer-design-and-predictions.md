## 2026-12-09 13:57 — Biped joint layer: design and predictions


Owner 12-09 12:54: go on with the next step (the joint layer). Builds on log 2026-12-09 10:59 (leg layer) and the integration thread's
note (PR 87): field adders `fsum_L1H3_s*` keep the walker up at ½x (0.95-1.00 against 0.19-0.71) but fall 5/105 at 1x against 1/105,
so the gains probably want a school with field adders in mind.

**Design** (`biped/layers.py`, `run.episode('layers', ...)`). Four layers, each talking to its neighbours only:
goal (adder 0 y: speed or the mark's pull) / body (adder 0 x: foot placement; it now sends TARGET ANGLES only, never torques) /
leg (ClockLegs, 10 ms; each leg's clock) / joint (adders 1-3, 2 ms): six servos of ONE form, torque = G (K (target - q) - D qdot),
the same K, D for every joint and a muscle size G per joint kind; left and right are the same servo. The torso is now held by the stance
hip's own servo (target = thigh angle + P0), so the old "stance hip = torso - swing hip" cross term between joints is gone.
Ankle push-off reflex in the stance ankle's target: -PUSH max(0, -alpha_st - PUSH_A) (local: own leg angle; starts at PUSH = 0).
Arms: JOINTS=shared (K, D, G_hip, G_knee, G_ankle) vs JOINTS=own (K, D per joint kind): is one joint cell enough?

First runs from hand-set gains (world 901, commands 0/.4/.8, exact and part s1): both arms walk in some, fall in others (shared 4/6 up,
own 3/6 up). Not results.

**Gain school:** `JOB=layers JOINTS=<arm> SEED=1,2,3 GENS=50` (exact + noise 0.02, CLOCK=hand, speeds 0-1.2 changed once, ±100 N).
Then fresh worlds with shelf adders (sum_avg and field fsum_L1H3, s1-s3, ½x-3x) and the relay-chain leg clocks (CLOCK=delay).

**Predictions:** (1) shared servos reach the walk board's level (up ≥ 95% at 1x-3x with sum_avg) in ≥ 2/3 seeds, within 3 points of
own servos: one joint cell is enough. (2) Push-off grows from 0 (PUSH > 0.2) in ≥ 2/3 seeds and lifts top speed above 0.6 m/s.
(3) Field adders hold ½x (≥ 80% up) with the schooled gains. (4) Speed tracking stays the weak part (median error ≥ 0.1 m/s).

## Results (fresh worlds 900-901, commands 0/.4/.8, ±100 N while walking, marks 2 and 4 m; CLOCK=delay relay-chain leg clocks)

Command: `CLOCK=delay JOB=layers JOINTS=<arm> NWORLD=2 GAINS=... python biped/evaluate.py` (files `biped/results/eval_layers_layers_{shared,own,shared_field}.json`).
Share of worlds still up (exact adders / shelf sum_avg s1-s3 at 1x-3x / at ½x; mark miss = median at 1x, parts):

| gains | exact | sum_avg 1-3x | sum_avg ½x | field fsum 1-3x | field ½x | mark 1x |
|---|---|---|---|---|---|---|
| shared s1 | .71 | .85 | .79 | .86-.90 | .90 | 2.05 m |
| shared s2 | .93 | .87 | .64 | .86-.90 | .74 | 0.66 m |
| shared s3 | .79 | .75 | .69 | .81-.86 | .57 | 0.36 m |
| own s1 | .43 | .40 | .50 | - | - | 0.46 m |
| own s2 | .64 | .75 | .71 | - | - | 0.51 m |
| own s3 | .93 | .73 | .81 | - | - | 0.62 m |

Against the predictions:
1. ✗/~ Shared servos do NOT reach the old walk board (96-98% up at 1x-3x, PR 78): 75-87%. But ONE servo form beats per-joint
   K, D (shared .82 mean on parts vs own .63): a single joint cell is enough, and more freedom made the school worse (3/3 seeds each).
   Shared K .74-1.06 and D .07-.10 agree across seeds (also in the arms schools).
2. ✗ Push-off stayed at 0 (PUSH -0.08 .. 0.09 in 6/6 schools). Top speed still ~0.4-0.5 m/s.
3. ~ Field adders at ½x: ≥ 80% in 1/3 seeds (.90, .74, .57); at 1x-3x field adders hold the layered board slightly better than sum_avg.
4. ✓ Speed tracking stays the weak part: at command 0 it marches on at ~0.1-0.25 m/s, at 0.8 it gives ~0.4.
Caveat: the schools ran CLOCK=hand, the tests CLOCK=delay (the board must cope with the relay clocks it never trained with).

## Arms (owner 12-09 12:58: "also add arms to the biped, for balance")

World: ARMS=1 adds two 0.5 m arms (2.1 kg each, no collisions, shoulder motors gear 40) on the torso; legs unchanged.
Joint layer gets two more servos of the same form (muscle GS); body layer sends the arm target
beta = -ASW alpha_leg + AV (v - cmd) + AP (pitch - P0).
- Arms school round 1 (`TAG=_arms`, seed 1): ASW/AV/AP moved only to -.02/.01/-.05: the school's step for additive gains (0.1)
  was far too small for gains that matter at ~1. Stopped seeds 2-3.
- Probe (`biped/armprobe.py`, exact adders, cmd 0, shoves at 5 s, 3 worlds each): with the round-1 gains -150 N falls 3/3;
  AP = +3 saves it 3/3 and AV = ±1 saves all ±100/±150 (11-12/12). Arms can catch shoves.
- Round 2 (`TAG=_arms2`, arm gains on scale 1.0): s1 ASW .37 AV .13 AP -.47; s2 ASW -.31 AV .27 AP -.52 (seeds disagree on the
  counter-swing sign; agree AV > 0, AP < 0).
- s3: ASW .89 AV -.42 AP -.54. Only AP agrees in sign across 3/3 seeds (-.47 .. -.54); ASW and AV flip between seeds.

### Arms vs no arms (STILL=1 adds shoves ±100/±150 N at 5 s while told to stand; `biped/stillsum.py`)
Files: `eval_layers_still_arms.json` (gains `gains_layers_s*_arms2.json`, ARMS=1) vs `eval_layers_still_noarms.json` (shared gains, ARMS=0),
same worlds 900-901, exact + parts s1-s3 at ½x-3x, CLOCK=delay. Up share on shelf parts:

| | no arms (s1/s2/s3) | arms (s1/s2/s3) |
|---|---|---|
| still, backward shove, 1-3x | .06 / .19 / .08 | .67 / .44 / .22 |
| still, backward shove, ½x | .00 / .17 / .25 | .50 / .25 / .42 |
| still, forward shove, 1-3x | .69 / .31 / .33 | .36 / .33 / .31 |
| walking shoves ±100 N, 1-3x | .50 / .53 / .39 | .72 / .69 / .53 |
| all cases, parts | .60 (792 runs) | .68 (792 runs) |
| backward still shoves, parts | .12 (144 runs) | .43 (144 runs) |
| speed at cmd 0/.4/.8 (parts) | s3 .19/.29/.33 | s3 .10/.18/.26; s1 walks backward on adders s1, s2 |

Verdict: arms catch backward shoves on a standing biped (3/3 seeds better), the target of the ask; forward still shoves no better
(s1 worse). Cost: speed tracking worse (it was already the weak part). Caveat: the arm boards had their own schools (different
leg gains too), so part of the difference may be the school, not the arms. Toy: scenarios 'no arms: shove back', 'arms: shove back',
'arms: walk 0.8' (`ONLY=layers ARMS=0|1 python biped/export_js.py`).

Next: speed tracking on the layered board (CV/goal adder), school with CLOCK=delay and field adders in the loop, an arm term from the
shove itself (torso angular velocity) rather than lean.
