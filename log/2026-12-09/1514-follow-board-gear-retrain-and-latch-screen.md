## 2026-12-09 15:14 — FOLLOW-board gear retrain and latch screen: results (no swap)

Follows LOG 2026-12-09 13:47 (design and predictions). All runs in the cloud container (4 cores). Code (`library/reverse.py`): `screen`
command and `screen()` (12 short closed-loop runs on training-side scenes, S0 700000 or SCREEN_S0); school `CKPT` (screen every snapshot,
keep the non-latched one with the lowest mean time, `PICK`), `INIT` (fine-tune from a shelf cell), `RBEND` (labels of one bend board);
recorded episodes carry `bend`.

**Labels on the FOLLOW board (BEND=leaky).** r20 (32 scene episodes, random back-up bouts), r21 (24, 70% driven by gear_avg_s1_r),
r22 (8 wood days, driven by gear_avg_s1_r): 64 episodes, 845 labels (`library/results/reverse/rec_r2{0,1,2}_*.pt`). Back up better (by > 1 s):
tight **0%**, wall **3%**, crevice 41%, wedge 53% (joint board r0: 38 / 38 / 51 / 69%). Prediction (fewer in tight) right, and stronger
than predicted: the FOLLOW board turns so tightly that backing never helps in the open or at a log wall.

**Screen calibration** (8 PR 85 seeds on the joint board, `screen_joint_cal.json`; latch = reverse share > .8 in some scene; cost = mean time
to food, 30 s if not): latched s2_r, s4_r (correct, both 0/24 in the fresh test); cost order s1 9.95, s7 12.4, s5 13.3, fwd 17.1, s6 17.8,
s8 18.3, s3 20.7. Fresh-test order (crevice + wedge): s1 39, s7 30, s8 23, s5 16, s3 13, s6 10. Top 2 and both latchers right; s8 out of place.
12 runs (~20 s) instead of 192 (~10 min). Prediction met.

**When does the latch show?** Retrained s1, s2, s4, s7 (joint labels, same recipe; bit-identical to the shelf parts: same held-out scores) with
snapshots every 500 steps (`/tmp` logs summarized here): s2 latched from step 1,000 to the end (clean only at 500); s4 clean at 500 (cost
~7.5 score), latched 1,000-1,500, **clean again at 2,000**, latched 2,500-4,000; s1 and s7 never latched. So the latch is visible by step
1,000 (prediction met), but it is not fixed by the seed: snapshots swing in and out of it. Hence snapshot picking.

**FOLLOW-board seeds** (logit, CURR 1500, MS 1-3, RULER 1, 4000 steps, snapshots 1000-4000 screened on the leaky board):
| arm | s1 | s2 | s3 | s4 |
|---|---|---|---|---|
| leaky labels only (`_f`), picked snapshot / cost | 2500 / 16.2 (never backs) | 2500 / 16.3 | 2500 / 8.7 | 1000 / 8.3 |
| all labels (`_fa`) | 3500 / 10.3 | 3500 / 29.8 | 1500 / 8.4 | latched at every snapshot |
Second screen (S0 710000, 6 per scene, leaky): s1_r (shelf) cost 12.26; s4_f 13.23; s3_f 14.02; s3_fa 14.27; s2_f 15.08; s1_fa 16.05.
None beats the shelf cell. Pre-registered top 2 to the fresh test.

**Fine-tune of gear_avg_s1_r** (owner 12-09 rule: small step, own entry): LR .002, 1500 steps, 1x-3x from the start, snapshots every 250;
leaky labels (`_r_tf`) or all (`_r_ta`), batch seeds 1, 2. Second screen: s2_r_ta 12.13, s1_r 12.26, s2_r_tf 12.59, s1_r_ta 12.93, s1_r_tf 13.32.

**Fresh test, FOLLOW board, same worlds for every arm** (S0 950000, 8 x bugs A-C = 24 per scene; wood W0 320000, 6 worlds x 3 bugs = 18 days):
| arm | crevice | wedge | log wall | open tight | wood food/min, stuck |
|---|---|---|---|---|---|
| forward only | 1 | 0 | 24, 3.7 s | 24, 2.0 s | 5.00, 48% |
| **gear_avg_s1_r (shelf, toy)** | **15** | **15** | 23, 9.9 s | 24, 1.9 s | 4.94, 26% |
| s4_f (new seed) | 12 | 15 | 24, 6.4 s | 24, 2.0 s | 5.06, 50% |
| s3_f (new seed) | 14 | 14 | 24, 7.9 s | 24, 8.2 s | 3.17, 35% |
| s1_r fine-tuned, all labels (`gear_avg_s2_r_ta`) | 13 | **7** | 24, 8.0 s | 24, 1.9 s | 5.11, **5%** |
| s1_r fine-tuned, leaky labels (`gear_avg_s2_r_tf`) | 15 | 16 | 24, 10.5 s | 24, 2.0 s | 5.06, 33% |
**No swap.** Nothing beats the shelf cell on the toy's board: `_r_tf` ties it (31 vs 30 in crevice + wedge, within one start), `_r_ta`
almost never gets stuck in the wood arena but loses half the wedges. Predictions (new seed beats s1_r by >= 6 in crevice + wedge; walls
< 9.9 s) wrong; walls faster only in cells that also lose crevices. All new parts marked held (`ready: false`). The toy keeps gear_avg_s1_r.

**Why (one look, 2 scenes x 2 cells):** the gear switches only 3-5 times per scene. s1_r backs up from tick ~6 for ~6 s in every cramped
scene (wall and crevice alike) and then goes on: in effect "touching at a standstill -> back up about one ruler length". Every scene starts
cold (ruler at 0, standing nose to the obstacle), so the cells learn a start-up program more than a reading of the situation. In the wood
arena, where the bug arrives walking, the shelf cell still gets stuck 26% of the time on the FOLLOW board and eats no more than forward only
(4.94 vs 5.00; on the joint board it was 5.4 vs 4.3). The FOLLOW board itself fixed most of what reversing fixed on the old board in the open.

**Wood arena on the FOLLOW board is the real gap**: forward only stuck 48%, gear 26%, and food equal. Next: (1) labels from walking starts
(episodes that begin moving, ruler warmed) and more wood days, so the cell reads the situation, not the start; (2) the decision thread's
two-way counter chain (PR 92: counts up and back down, 2.5-4% at 1x-3x) as the ruler, after checking with that thread; (3) screen + snapshot
pick kept as the recipe (cheap, ranks like the fresh test).
