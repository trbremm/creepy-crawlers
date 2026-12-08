## 2026-12-09 00:51 — Antennae that pivot and scan: results (mini schools hold, commit, override; wood-pile arena)


Follows the design in LOG 2026-12-08 23:18. Cloud container (4 CPU). Owner guidance during the run (23:31): "mini skill schools that compound";
(23:32) workers merge their own PRs when results hold on fresh tests, and put successes into the toys.

**Code.** `library/antscan.py` (wood-pile world, scanning feelers, teachers, the antenna board, arena, record + end-to-end school),
`library/commit.py` (three mini schools on synthetic signals: hold, commit, override; mirror pairs, averaged links at 0.5-3x density, target one tick late),
`library/antscan_summary.py`, `library/antscan_export.py` (days for the site page), `library/export_libbug.py` (`--scan`: board parts for the toy + references),
`walk/web/libbug.js` (PairCell, ScanAntenna), `walk/web/page.html` (scanning feelers, Scan s1-s3 buttons), `walk/web/scan_test.js` (parity).

**Design changes after the plan** (all decided on development worlds, W0 = 300000, 2 mixes x 16 worlds, before the final run):
- The commit/override teacher became a board of three skills (owner's mini schools): HOLD hm = max(m, decay hm); COMMIT d = sign of the side at onset, kept while
  hm >= .04, c = d min(1, .3 + 1.4 hm); OVERRIDE s' = clip(s + 2c) (v1, (1 - hm) s + c, is a product; its school missed: .17). Board input: the two feeler arrows,
  averaged, through a mirror join (side = -mean lateral, strength = mean forward).
- Sweep amplitude 0.8 rad (0.4 in the first round), hold decay 0.97 (dev: .99 stuck 5% food 7.5; .97 stuck 12% food 8.3 as hand rules; trained hold learns .97).
- Dev ablations (hand rules, 32 days): no antenna stuck .44 food 5.3; v3 s1 .31 / 6.7; latch fixed feelers .10 / 8.3; latch + scan .4 rad .15 / 7.7;
  .8 rad + decay .99 .08 / 8.0; **no latch, scan .43 / 4.6; no latch, fixed .20 / 6.4**; commit level only (c = d) stuck 0 but food 6.6.

**Schools** (`JOB=<job> SEED=s python library/commit.py`; RMSE to the teacher one tick late, bar .10; 1x / 2x / 3x / 0.5x):
| part | seeds ready | 1x | 2x | 3x | 0.5x |
|---|---|---|---|---|---|
| override (`override_avg_s1-3`, 3,000 steps) | 3/3 | .079 / .099 / .071 | .08-.12 | .09-.12 | .20-.29 |
| hold, decay .97 (`hold_d97_avg_s1-3`, 2,000 steps, LR .003) | 2/3 | .103 / .087 / .084 | .09-.11 | .09-.12 | .12-.27 |
| commit, best design (`commit_big8k_avg_s1-3`: held strength as input, 5 slices, half easy episodes, 8,000 steps) | 0/3 | .33 / .30 / .34 | .31-.33 | .31-.33 | .48-.59 |
| end-to-end antenna cell on arena recordings (`antscan_avg_s1-2`) | 0/2 | .68 / .62 | | | |
Other commit tries (all 1 seed unless said, all fail, .41-.66): plain 3 seeds (.51-.55), side only (.66), decay .97 (.54), decay .9 (.41; side only .51),
easy only (.48; side only .67), held input (.54-.56), two input slices (.48), big 4,000 steps (.34). Parts kept in `library/results/antscan/old_parts/`.
A trace (easy part): the part holds the side forever (+-.55) and switches at a new strong touch; it never lets go. Error split on the hard test (big8k s2):
against-the-choice input .61, tail without touch .37, quiet .12.

**Final run** (fresh worlds W0 = 900000, 8 mixes x 8 worlds = 64 days per arm, the same days for every arm, DECAY .97, SCAN .8; `library/results/antscan/final_summary.txt`):
| arm | food (95% bootstrap) | stuck | ate more / less than none (paired days) |
|---|---|---|---|
| none | 4.00 (3.34-4.70) | .614 | - |
| v3 s1 / s2 / s3 (shelf antenna, fixed feelers) | 5.55 / 7.33 / 6.56 | .47 / .28 / .34 | .34-.62 / .11-.12 |
| v3's teacher as a hand rule | 7.58 | .240 | .70 / .12 |
| scan, no latch (hand) | 5.70 | .476 | .23 / .05 |
| board, all hand, fixed / scan | 10.00 / 10.20 | .104 / .097 | .89 / .00-.09 |
| **board: trained hold + override, hand commit, scan, sets s1 / s2 / s3** | **11.81 / 12.55 / 10.81** | **.024 / .050 / .023** | .95-1.00 / .00-.02 |
| same, set 1, fixed feelers | 11.86 | .036 | 1.00 / .00 |
| set 1, mirror sweep | 10.78 | .045 | .95 / .03 |
| set 1, feelers 1.0 / 2.0 m | 9.66 / 11.28 | .172 / .068 | .81-1.00 |
| set 1, parts at 0.5x / 2x density | 9.33 / 11.34 | .115 / .061 | .81-.98 |

**Against the predictions.** 1 right (none stuck .61). 2 right (v3 .28-.47 stuck, but food +1.6 to +3.3 over none, more than "within 1").
3 right (hand v3 teacher 7.6, stuck .24). 4 right in direction: the latch does the work (all-hand fixed .10 stuck, food +6; stuck above my .05).
5 right: scanning adds nothing on top of the latch (11.81 vs 11.86; all-hand 10.2 vs 10.0); mirror sweep about the same (10.8). 6 wrong: the commit
school met its bar in 0 of 3 (predicted 1-2); the other two skills (not in the plan) did. Density: 2x within 0.5 food of 1x, 0.5x weaker, as predicted.
7 half right: 2 m feelers keep stuck < .07, 1 m does not (.17): the fraction reading carries over, a shorter feeler simply sees less.

**Odd.** The board with trained hold + override beats the all-hand board (11.8 vs 10.2, 1 run of 64 days each): the trained parts are softer and one
tick slower; not chased. "none" ate exactly 4.00 in every mix: the mixes differ only in parts that barely change food without a way out of the wood.

**Toy.** Critters toy, Library bug, Scan s1-s3: the board runs in JS (`ScanAntenna`); `node walk/web/scan_test.js` replays 3,000 ticks of recorded
inputs per set: max |JS - Python| 7e-7 / 3e-7 / 4e-6, same sign 100%. Feelers drawn sweeping, the committed turn as a blue arc. Not scored in the toy yet
(headless page: no errors in 20 s; the bug walked).

**Site.** New page `docs/antennae/` (replay of 3 fresh worlds x 3 arms, sticky canvas + pin.js; results and failures), landing card, journal line,
catalog cards for hold, override and the failed commit.

**Next.** The commit as a ring memory bit (`ribbon/PLAN_basic_volumes.md` section 1: an even-seamed ring is a bit; set by the side, reset by the hold
falling); then the board is all trained but one geometric join. The scan gives a bearing of obstacles round the head (touch x angle) that nothing
reads yet: a route-around or wall-follow school could. Score the board in the toy.
