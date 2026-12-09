## 2026-12-09 11:51 — Reverse school results: trial school, gear cell, ruler; crevice 21/24, wedge 18/24


Follows LOG 2026-12-09 08:44 (design and predictions). Code `library/reverse.py` (scenes, trial school `record`, cell `school`,
`scenes` / `wood` tests, `ref`, `export`). Everything ran in the cloud container (4 cores). Owner 11:16: "the integrator research might be
needed for this to move forward".

**Labels (trial school).** Rounds (`record`, ROUND, DRIVE): r0 + r10 = 88 scene episodes driven by random back-up bouts; r1 = 16 wood-arena
days driven by `gear_avg_s1`; r2 = 32 scene episodes driven by `gear_avg_s1_b`; r3 = 30 episodes (scenes + wood) driven by the latching
`gear_avg_s2_e` / `s4_e`. In all, 182 episodes and 2,828 labels (`library/results/reverse/rec_r*.pt`). Changed from the design: the options
are go on / back up 2, 4 or 6 s, straight or steering (2 s options alone never escaped: every option scored 13-15 s, noise), horizon 14 s,
label margin 1.0 s (0.5 s in the design). Back-up wins in 38% of tight, 38% of wall, 51% of crevice and 69% of wedge states (r0).

**Cell schools** (3-4 seeds each; held-out label accuracy at 1x, decisive labels):
| version | accuracy | in the body (fresh scenes) |
|---|---|---|
| a: MSE, ½x-3x, r0 only (`gear_avg_s1-3`) | .47-.76 (s1 .56) | s1: backs up 5 s from every standstill; crevice 6/8, wedge 6/8 (design seeds); wood arena 2.2 food vs 4.3 |
| c: MSE, all labels | .47-.73; s2 always "back" | not run |
| d: logistic loss on the sign, density 1 for 1,500 steps, then 1x-3x | .79-.85, 4/4 | **s3 only**: crevice 19/24, wedge 18/24; s1, s2, s4 latch into reverse (rev share .98-1.00, 0-2/24) |
| e: d + 6 s windows, every label in them | .72-.85 | s3 17/24, 15/24; s2, s4 latch; s1 lets go but rarely backs (1/24) |
| **r: d + the ruler**, labels r0-r3 | .66-.79 | see below |
A plain 32-unit net on the last tick's fields reaches .79-.82: the labels are noisy (one trial per option).

**The ruler (integrator by shape).** The shelf relay chain (`relay_avg_s3`, 12 pieces of 4 slices) ticked once per SEG/5 of travel, fed
0.8 x the smoothed speed sense; its mean arrow ramps linearly from +0.8 to -0.8 as the front of a change of direction travels ~60 chain
ticks (~10 m), so it reads how far and which way the bug walked lately (the biped's relay timer, PR 80, clocked by distance). It goes into
the cell's steer field y. Nothing new trained for it; replayed offline from the recorded speed sense, so the old labels serve.

**Fresh tests** (`library/results/reverse/scenes_*_fresh.json`, S0 950000, 8 starts x bugs A, B, C = 24 per scene, 12 segments, bend board
ARM=joint; wood arena W0 320000, 6 worlds x 3 bugs):
| arm | crevice | wedge | log wall | open tight turn | wood food/min, stuck |
|---|---|---|---|---|---|
| forward only | 0/24 | 0/24 | 24/24 6.9 s | 24/24 3.6 s | 4.33, 48% |
| hand rule 5 s straight (yardstick) | 14/24 | 12/24 | 24/24 9.9 s | 24/24 7.4 s | 5.72, 0.5% |
| r s1 | **21/24** 14.9 s | **18/24** 18.4 s | 24/24 10.4 s | 24/24 3.5 s | 5.39, 13% |
| r s2 / s4 | 0 / 0 | 0 / 0 | 0 / 0 | 24 / 24 | latch |
| r s3 | 6 | 7 | 16 | 24 (3.9 s) | |
| r s5 | 10 | 6 | 23 | 24 | |
| r s6 | 10 | 0 | 23 | 24 | |
| r s7 | 16 | 14 | 24 | 24 (10.2 s) | 5.33, 27% |
| r s8 | 12 | 11 | 22 | 24 (12.5 s) | |
| r s1 at 2x / 3x density | 15 / 15 | 12 / 14 | 24 / 23 | 24 (8.0 s) / 13 | |
| r s1 on the FOLLOW bend board (BEND=leaky, the toy's) | 15 | 15 | 23 (9.9 s) | 24 (1.9 s) | forward only on it: crevice 1/24, wall 3.7 s |
Rate: 2 of 8 ruler seeds beat the hand yardstick in crevice and wedge (s1, s7), 6 of 8 beat forward only, 2 of 8 latch.

**Against the predictions.** (1) labels: back up better in most crevice/wedge states: **yes** (51-69%); rare in tight (< 15%): **wrong**,
38% (inside the turning circle backing often helps). (2) >= 2/3 seeds reach 80% label accuracy: **partly** (d: 3 of 4 at .80+, r: 0 of 8);
the bar turned out to be the wrong judge (r s1 .72 is the best in the body). (3) cell >= hand rule in crevice and wedge, tight within 1 s:
**yes for s1 and s7** (s7 slower in tight). (4) wood arena stuck less: **yes** (48% -> 13%), and more food (4.3 -> 5.4), still under the hand
yardstick (5.7). The predicted risk (the gear does not let go) was the main failure; stacking the hold part was not needed: the ruler did it.

**Toy.** Critters toy, library bug: Walk -> **auto** (gear_avg_s1_r; `LIBBUG.Gear` + `Ruler` in `walk/web/libbug.js`; the gear hears its own
two eyes and fixed feelers whatever eyes steer the bug; the eyes and mouth stay at the head). `node walk/web/gear_test.js`: outputs within
5e-6, ruler within 4e-6, gear sign equal on 2,271 / 2,271 ticks (`python library/reverse.py ref`). Site: new page `docs/reverse/` (recorded
runs side by side, `python library/reverse.py export`), landing button, journal line.

**Odd / open.** Backs up needlessly at log walls (10.4 s vs 6.9 s). Two seeds latch even with the ruler: screen seeds in the body early.
Schooled on the relay bend board; the toy bends with FOLLOW (still 15/24, 15/24). Next: seed screen, retrain on the FOLLOW board, the eye-ring bug.
