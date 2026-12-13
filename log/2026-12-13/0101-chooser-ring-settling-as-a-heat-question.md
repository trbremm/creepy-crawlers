## 2026-12-13 01:01 — Chooser ring settling as a heat question


Thread "Analyze energy balance in assembled creatures", job 3 (owner 12-12 21:51 "Energy: yes"). The chooser ring (neurons/, PR 86/91: typed
inhibitory pool, picks one of near-equal flickering options) misses its HOLD bar mostly because it settles late (memory: kept from tick 20 .75
vs from tick 8 .35-.51). Question: is the slow settle a temperature effect (critical slowing near the pick, rho of the ring step near 1),
and does one knob (excitatory link scale k, or the inhibitory pool gain g) trade settle speed against ties and release?

Design (energy/chooser_heat.py, nothing trained). Checkpoints: chooser_i4pool_colsum_wta_s1_cont_cont_set4_cont_more,
..._flc_s2_cont_cont_set4_cont_more (two lineages), ..._flc_set4_s4, ..._flc_set4_s5 (fresh FLCURR seeds). N 16, m .5/1/2/3, test scenes
chooser_school.episodes(96, 16, seed 777+16) and fresh scenes seed 900+16.
1. Kit: Jacobian of one ring step (autograd, field held) at visited states on tie scenes at ticks 1, 3, 6, 10, 20, 29: rho and the slowest
   mode's settle time tau = -1/ln rho; compare with the measured first tick on the final pick.
2. Heat: R.W x k (k .7-1.4) and pool gain x g (g .5-2): one, kept, kept_ties, released, median first tick on the final pick.
Predictions: rho rises toward ~1 in the first ticks of a tie (the pick is a bifurcation) and falls once a winner is up; measured settle
tracks tau. Hotter (k > 1) settles sooner but holds two winners or fails to release; stronger pool (g > 1) settles sooner and keeps ties
better until it kills weak true picks. If neither knob moves settle without a loss elsewhere, settle is set by the part's own time
constant (alpha), not by its temperature.

## Results (01:05-01:40)
Runs: JOB=kit (4 checkpoints x m .5/1/2/3, 24 tie scenes of scene 0); JOB=heat K .7-1.3 x G .5-2 on the school's test scenes (SCN 777,
96 episodes x 3 scenes); fresh check SCN=900 at K 1/1.15/1.3, G 1. Files energy/results/chooser_kit.json, chooser_heat_r0-3.json,
chooser_heat_fresh900.json.

Kit: rho of one ring step, median over tie scenes (same at every density within ~.05):
| checkpoint | t1 | t3 | t6 | t10 | t20 | t29 | settle tick (median) |
|---|---|---|---|---|---|---|---|
| s1 lineage (..._s1_..._more) | 1.18 | 1.08 | 1.14 | .98 | .91 | .88 | 8 |
| s2 lineage (..._flc_s2_..._more) | 1.18 | 1.10 | 1.11 | .94 | .90 | .86 | 9 |
| flc_set4_s5 | 1.19 | .68 | 1.19 | 1.09 | .96 | .93 | 13.5-17 |
| flc_set4_s4 (does not pick) | 1.25 | 1.22 | 1.20 | 1.16 | 1.16 | 1.06 | never (75% of ties) |
The ring is SUPERCRITICAL while it picks (rho 1.1-1.25: the pick is an instability that grows the winner) and settles when rho drops below 1.
Settle tick follows the tick where rho crosses 1 in all 4 checkpoints and 4 densities; the checkpoint that never drops below 1 never keeps
a pick (it keeps switching). Prediction "rho rises toward 1 at the pick" was wrong in sign: it starts above 1 and has to come down.

Heat grid (mean of 4 checkpoints, test scenes): both knobs have an inverted U; the shelf (k = g = 1) sits next to the best cell.
Too little pool (g .5) or too little excitation (k .7) never settles; too much pool (g 2) or heat with a strong pool (k 1.3, g >= 1.5) never
settles either (two winners fight). Best cell k 1.15, g 1: kept_ties .41-.42 vs .35-.36, settle 14.5-14.8 vs 15.4-16 at 1x-3x.
Fresh scenes (SCN 900): k 1.15 kept_ties .375 -> .424, one .765 -> .781, settle 16.4 -> 14.9, released 1.00 (k 1.3: .430); helps 3 of 4
checkpoints at every density (s1, s2 lineages +.05-.10; s5 +.06-.09), not the non-picker s4.
Reading: the slow settle is not a mistuned temperature; the school left the ring a little cold (k 1.15 is worth ~+.05 kept on ties) but the
hold bar (.8) is far. What sets settle is how fast the ring leaves its supercritical pick phase. A school or type that cools the ring once a
winner is up (an adapting/slow inhibitory point that grows with the winner) is the next design this points to (neurons line).
Lead submitted to the pool (rho crossing 1 predicts settle; k 1.15 small gain).
