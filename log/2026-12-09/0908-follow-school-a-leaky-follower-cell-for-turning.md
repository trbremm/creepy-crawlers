## 2026-12-09 09:08 — FOLLOW school: a leaky follower cell for turning by bending


Thread "Replace hand-written rules with trained skills" (audit LOG 07:47, item 4). Written after the first results came in (the controls ran
at 08:58 while the GAP entry was being written); predictions below were made before the board runs of each version.

### The gap and its cause (controls; `ARM=xdelay|xleak TURN=0 OUT=_ctrl python library/bendsteer.py`)
The bend board (PR 62, `ARM=joint`, relay pieces ticked by distance) eats 14.0 / 14.2 food (head / tail first, 12 segments, bugs A-C x 6
worlds) against the hand follow-the-leader rule's 17.2 / 15.0. Same odometer and wiring, each piece replaced by an exact rule:

| piece | 12 seg head / tail | 16 seg head / tail |
|---|---|---|
| exact delay (one segment of travel) | 13.7 / 12.8 | |
| exact leaky follower (out += (in - out) / 5 per odometer tick) | 17.2 / 15.8 | 17.8 / 17.3 |
| hand rule (PR 62) | 17.2 / 15.0 | 18.3 / 16.8 |
| relay board (PR 62) | 14.0 / 14.2 | 13.7 / 12.7 |

So the relay does its job (a delay); a delay is the wrong job. The leak is what the hand rule has. Missing skill: a leaky follower.

### FOLLOW v1 (`library/follow_school.py`, seeds 1-3)
Cell `[F(lead bend, 0), P, P]`, output slice 2; teacher y += (x - y) / 5, one tick late; input `bug/cord.line`; averaged links, density
0.5-3x per batch; 3,000 steps (3.5 min each). Prediction: RMSE < 0.10 at 1x-3x in 3/3; board within 1 food of the exact leak.
Offline RMSE (copying the input: 0.205):

| seed | ½x | 1x | 2x | 3x | ready (< 0.10 at 1-3x) |
|---|---|---|---|---|---|
| 1 | 0.133 | 0.085 | 0.071 | 0.062 | yes |
| 2 | 0.084 | 0.081 | 0.109 | 0.141 | no |
| 3 | 0.147 | 0.073 | 0.099 | 0.097 | yes |

Board (`ARM=leaky FOLLOW=follow_avg_s<k> TURN=0`, bugs A-C x 6 worlds, fresh for the part; mean +- s.e.):

| seed | 12 seg head / tail | 16 seg head / tail |
|---|---|---|
| 1 | 16.9 +- 0.5 / 13.4 +- 0.5 | see below |
| 2 | 15.3 +- 0.6 / 14.8 +- 0.5 | |
| 3 | **17.9 +- 0.6 / 16.4 +- 0.4** | |

At 12 segments seed 3 is as good as the hand rule (17.2 / 15.0); all three beat the relay board head first. At 16 segments the tail-first
runs of bug B fell apart (s1 3.3 food, s3 11.2 with sd 6.2). Cause: the cells' steady gain is not 1 (s1 1.10-1.30, s2 0.92-1.06, s3
1.01-1.20 for inputs 0.4-0.8), and in the board every joint copies its neighbour's real bend, so a gain above 1 grows joint by joint.
A 16-cell chain test (each cell fed the one before, one tick late) shows it: RMSE at cell 16 0.61 / 0.30 / 0.50.
Lesson for SCHOOLS.md: a part that is chained in the board must be schooled in a chain ("test in the board it will use").

### FOLLOW v2 (`CHAIN=6 STEPS=2000`): each v1 cell fine-tuned as a chain of 2-6 copies (lr 0.003)
Every cell scored against the teacher applied k times. Prediction: cell-16 RMSE under 0.25 at 1x in 2/3; 16-segment board >= 15 food both ways.
Offline (1x): single-cell RMSE 0.061 / 0.066 / 0.069; chain cell 16: 0.32 / 0.39 / 0.24 (v1: 0.61 / 0.30 / 0.50); at 2x-3x 0.18-0.34.

### FOLLOW v2 in the board (bugs A-C x 6 worlds, `ARM=leaky FOLLOW=follow_chain_avg_s<k> TURN=0`; mean +- s.e., head / tail first)

| cell | 6 seg | 12 seg | 16 seg |
|---|---|---|---|
| chain s1 | | 17.9 +- 0.5 / 16.2 +- 0.2 | 14.4 +- 0.8 / **9.7 +- 1.3** |
| chain s2 | | 18.3 +- 0.6 / 16.9 +- 0.3 | 16.6 +- 0.6 / **8.4 +- 0.9** |
| chain s3 | 13.2 / 12.7 | 17.6 +- 0.6 / 16.3 +- 0.3 | **18.2 +- 0.8 / 15.9 +- 0.8** |
| hand rule (PR 62) | 13.6 / 10.8 | 17.2 / 15.0 | 18.3 / 16.8 |
| relay board (PR 62) | 12.8 / 11.7 | 14.0 / 14.2 | 13.7 / 12.7 |

Chain s3 at other densities (DenseStrip, jitter 0.05): 12 seg ½x 15.1 / 14.7, 2x 17.2 / 16.3, 3x 15.9 / 15.9; 16 seg 2x 16.1 / 15.7.
Turn tests for chain s3 (`TURN=1 ARENA=0`, `*_turn.json`): turn radius 4.0 / 2.7 / 2.7 m at 6 / 12 / 16 seg (hand 4.5 / 3.3 / 3.0); sideways
and tail-off-path as the relay board (table in `library/results/bendsteer_summary.md`).
Against the predictions: v1 offline 2/3 ready (predicted 3/3); v2 cell-16 RMSE < 0.25 in 1/3 (s3 0.24; predicted 2/3); 16-segment board
>= 15 both ways in 1/3 (predicted 2/3). The rate is 1 of 3 seeds at 16 segments, 3 of 3 at 12.

**Shelved:** `follow_chain_avg_s3` ready (bar: above the relay board and within 1 food of the hand rule at 6, 12, 16 segments; it is within
0.4 head first, 1.0 below tail first at 16, and above the hand rule tail first at 6 and 12). Held: `follow_chain_avg_s1`, `_s2` (coil at 16
tail first), `follow_avg_s1-3` (trained alone).

**Toy:** the critters Library bug's "bend" turn and `docs/bend/` now run the FOLLOW cell (`walk/web/libbug.js` JointCords takes a cell from
`libbug_parts.json`: slots, output slice, 5 odometer ticks per segment). Parity `node walk/web/bend_test.js` against
`ARM=leaky FOLLOW=follow_chain_avg_s3 python library/bendsteer.py --ref`: bend commands 3e-6 to 1e-5 on Python's inputs, same food in
closed loop (6, 6, 4), all references agree.

**What is left hand-written in the bend board:** the odometer, the head gain and the joint servo (port conventions, as before).
Next in this thread: grasshopper sway from the clock ring, or the antennae's commit as a ring memory bit (the CHOOSE failure says a shape
must do the choosing).
