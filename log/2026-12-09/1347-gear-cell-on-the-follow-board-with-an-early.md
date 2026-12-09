## 2026-12-09 13:47 — Gear cell on the FOLLOW board with an early latch screen: design and predictions

Follows LOG 2026-12-09 11:51 (PR 85: gear_avg_s1_r, crevice 21/24, wedge 18/24 on the joint board; 2 of 8 seeds latch into reverse).
Owner 12:46: "do it but consider the results of the integration thread" (the proposed next step: screen seeds for latching early and
retrain on the toy's bend board).

**What the integration thread's results mean here** (LOG 2026-12-09 11:29, PR 87):
- Swap rule: a part that wins alone may lose in a creature, so test on fresh worlds with both arms on the same worlds. Here: the new
  leaky-board gear seeds against gear_avg_s1_r on the same leaky board and the same fresh scenes/wood worlds (S0 950000, W0 320000),
  not against the joint-board numbers.
- Label accuracy is not the judge (already seen in PR 85: s1_r .72 was best in the body). The screen must run the cell in the body.
- The critters toy runs the FOLLOW board (ARM=leaky) at 1x; the averaged relay changed nothing in the bug's cords. So the gear is judged on
  the leaky board at 1x first, other densities as a check.
- The inhibitory chooser (PR 86) picks but cannot hold yet, so it is no replacement for the ruler; the ruler (relay_avg_s3 clocked by
  distance) stays.
- Generated files after a toy change: critters build -> docs/critters + walk/web/index.html, then docs/arena/build.py (arena + vivarium).

**Design.**
1. New trial labels recorded on the leaky board (BEND=leaky): round 20 driven by random back-up bouts (as r0), round 21 driven 70% by
   gear_avg_s1_r (as r2), round 22 wood-arena days driven by gear_avg_s1_r. Episodes carry `bend`; school `RBEND=leaky|joint|all` picks.
2. Early latch screen (`screen`): a small closed-loop test on training-side scenes (S0 700000, not the fresh set): 3 tight, 3 wall,
   3 crevice, 3 wedge, bug A; reports reverse share and eaten. Latch = reverse share > .6 in tight+wall. First calibrated on the 8 PR 85
   seeds (joint board): does it pick out s2_r/s4_r (latch) and rank s1_r/s7_r top?
3. Schools save checkpoints (CKPT steps) and the screen runs on each; question: is the latch visible by step 1,500-2,000 of 4,000?
4. Seeds 1-8 on leaky labels (r20-22) + all joint labels (r0-3, r10) (same recipe as PR 85: logit, CURR 1500, MS 1,1.5,2,3, RULER 1), and
   seeds 1-4 on leaky labels only. Screened seeds go to the fresh test.

**Predictions.**
- Screen calibration: latching seeds show reverse share > .8 in tight/wall in the screen; s1_r/s7_r rank in the top 3 by screen eaten.
- The latch is visible by step 2,000 in >= 3/4 of seeds that end latching (the seed picks the solution early, CLAUDE finding 10).
- Leaky labels: the FOLLOW board turns tighter (tight turn 1.9 s vs 3.6 s forward), so fewer back-ups win in tight (< 38%), about as many
  in crevice/wedge.
- New seeds on leaky + joint labels: best screened seed beats gear_avg_s1_r on the leaky board in crevice+wedge (15+15 of 48) by >= 6,
  and backs up less at walls (< 9.9 s). Risk: label noise, so maybe no gain; then log it and keep s1_r.
