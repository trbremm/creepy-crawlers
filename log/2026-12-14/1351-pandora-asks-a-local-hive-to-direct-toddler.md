## 2026-12-14 13:51 — Pandora asks a local hive to direct toddler growth


Pandora port reported missing neural supplier on biped/toddler_nursery.py.
Keep old reference intact. Use local Qwen3-1.7B separate planner and
reviewer contexts. Bind the planner's choice to a bounded neural search.
Keep body, straps, rest springs, motor limits. No Tissue, step clock, pressure
feeding rule or coded kicks. Compare fitted versus initial, no births and
motor cut on fresh noise 11, 29, 47. Prediction: the fitted policy improves
the selected score on two seeds, and disabling division changes motion.
Rival: a rigid lean or founder action alone wins. Inspect individual foot
motion and floor contact. Development 32 candidates at 3 s, evaluate at 8 s.

Reproduce from the root with a fresh output directory and the local dish
Qwen3-1.7B Q8 installation, NumPy and MuJoCo 3.3.7.

~~~powershell
python -m pandora hive biped/toddler_hive.py "Grow a toddler toward walking in the harness without scripted movements. Choose the most useful first experiment." --experiment --out biped/results/pandora_hive_03
~~~

[Planner](../../biped/results/pandora_hive_02/plan.json) chose travel over
exploration. The [first plan](../../biped/results/pandora_hive_01/plan.json)
stopped because the local model formatted Key in bold. Accepted that
format and retried from scratch. [Runner](../../pandora/hive.py) and
[project](../../biped/toddler_hive.py) use separate local planning and
review contexts on the same weights. Qwen chooses the objective only.
The first saved request predates the more descriptive catalog contract.

A newly built recurrent cell network receives joint angle and velocity,
segment contact force, noise and averaged local and adjacent cell messages.
One founder per segment emits motor fractions and division decisions.
Daughters start with zero recurrent state and enter the mean. All share
weights. They have no distinct anatomy within a segment. Experimenter
chooses sensors, links, motor slots, 34% torque range, division opportunities
every 400 ms, 12-cell ceiling per segment, spring arena, two scores and
search. No updating weights during growth. The fitted weights come from
32 search trials including the starting network on noise seed 5 for 3 s.
Development score went from -2.51 cm to +24.49 cm.

[Checkpoint](../../biped/results/pandora_hive_02/cells.npz) ·
[Trials](../../biped/results/pandora_hive_02/trials.json) ·
[Summary](../../biped/results/pandora_hive_02/evidence.json) ·
[Critique](../../biped/results/pandora_hive_02/review.json)

Minimum foot advance in cm, measured at each foot's own last sample
above 10 N. The two samples need not coincide. Eight seconds each.

| Noise | Initial | Fitted | Fitted without division | Motors off | Fitted cells |
|---|---:|---:|---:|---:|---:|
| 11 | -6.50 | -18.73 | -8.29 | 0.01 | 174 |
| 29 | -13.27 | 7.88 | 6.41 | 0.01 | 116 |
| 47 | -3.84 | -3.38 | 5.98 | 0.01 | 158 |

Reloaded checkpoint and exactly reproduced all three fitted traces.
First division at tick 9 changed torque norm by tick 10 on all three.
Fitting improved two of three vs initial but growth helped only 29.
Even there pelvis advanced only 1.40 cm. The reviewer correctly doubted
walking but mistook the deliberate no-birth control for a missing control.
No evidence of unassisted gait. Next require loaded foot progression to
agree with pelvis travel and check slipping before selecting on this score.
