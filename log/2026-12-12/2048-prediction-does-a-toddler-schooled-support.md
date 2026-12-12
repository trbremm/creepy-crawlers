## 2026-12-12 20:48 — Prediction: does a toddler-schooled support carry through growth


Design. `biped/growth_support.py` is the support stand-in (scaffold; named parts: load-referenced servo with felt-load gain, ideal COM-over-foot feedback by leg tilt and ankle pitch, pelvis levelling by hip roll and pitch). Its 9 dimensionless gains were hand-picked on pilot seeds 101/202 at g = 0 and 1 (adult lifts and recovers; toddler lifts and falls on the way back). `biped/growth_school.py` schools only those 9 gains (antithetic ES on log multipliers, σ .15, lr .10, 6 pairs, 4 worlds per generation, 30 generations, kick ×3, training seeds 10000·seed + 100·gen + i). Episode in body time: shift 2–6 T, hold, forced lift of the other foot 8–13 T (hip .6, knee −1.2, ankle .6 rad), shift back 16–20 T, end 24 T. Score = ¼ survival + ¼ unloaded (< .2 BW) + ¼ lifted (≥ 5% L clearance) + ¼ recovered (standing, both feet down at 24 T).

Arms (3 seeds each): **toddler** (school at g=0), **adult** (fresh school at g=1, same budget), **grow** (start from each toddler result, g rises 0 → 1 in eight equal growth ratios over 30 more generations while schooling continues: "live tuning"), **jump** (start from each toddler result at g=1, 30 generations), and **carry** (toddler gains frozen, tested at every stage with no tuning: "by design" only). Test: frozen gains on fresh seeds 900000–900007 × 2 sides = 16 starts at g = 0, .25, .5, .75, 1.

Predictions.
1. Toddler school: ≥ 2/3 seeds reach training fitness ≥ .9 (s1 is lagging at gen 18, .75).
2. Carry: toddler gains frozen pass (lift and recover) in ≥ 12/16 at every stage, because the load rule and body units already absorb size; the adult is the easier body.
3. Fresh adult reaches the same test score as the toddler arm in fewer generations (adult s1 hit 1.0 at gen 6). So the toddler start buys **no speed** at the adult in this stand-in; any benefit would show as grow/jump ≥ adult on fresh worlds with fewer generations.
4. Grow ≥ carry at the adult stage (live tuning cannot hurt much at σ .15), but ≤ .05 better.

What would change my mind: carry failing at middle stages (proportion changes that the load rule misses) would make live tuning necessary, which is the interesting case for the owner's idea.
