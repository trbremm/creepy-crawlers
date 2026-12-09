## 2026-12-09 15:31 — Reversing by tiredness (habituation): design and predictions

Owner 15:29: "I think we need to abstract this more, how do real creatures decide this, I guess they get cognitively tired of doing the same
thing and explore different actions". Follows LOG 2026-12-09 15:14 (the trained gear cells learned a start-up habit, not a reading).
Cognition backlog item 2 (habituation); neuron-types plan lists adapting points; decision thread PR 92 gives a two-way counter
(decide/integrator.Counter, owner of that thread agreed 15:30 that the reverse reuse is ours).

**Idea.** No "crevice" knowledge anywhere. Each action (go on, back up) has a tiredness. While the bug does an action, its tiredness rises
unless the action pays off; the other action's tiredness recovers. The bug switches when the current action is clearly more tired
than the other. Pay-off = the food getting brighter in the eyes (closer or more ahead), or, when no food is seen, the body moving.
Symmetric: backing also tires when it stops helping, so no back-up length is set anywhere.

Measured first (forward only, leaky board, fresh seeds 950001-4): in crevice/wedge the eye sum plateaus (.91-.95, .24-.29) with speed ~0
and feelers touching from 2 s on; in wall/tight it rises fast (.35 -> 1.2 in 3 s).

**Step 1: exact control** (`Tire` policy, hand-written as a scaffold/control): T_cur += DT/TAU * (1 - pay), T_other -= DT/TREC,
pay = clip(EMA_1s(d eye sum/dt) / PAYV, 0, 1) if food seen else clip(|vs| / 0.5). Switch when T_cur > T_other + HYST.
Params screened on training-side scenes (screen(), S0 700000) only; then the fresh test (S0 950000, W0 320000) against gear_avg_s1_r,
forward only and the hand rule, FOLLOW board (BEND=leaky).
**Step 2: from shelf parts**: tiredness per action = a two-way counter (twoway_s1, probe level), UP ticks from "effort without pay-off",
DOWN ticks while resting; the current action held by the ring memory bit (bit_ring_b4_s2) or by comparing the two counters.

**Predictions.** Exact tiredness: crevice + wedge >= the shelf gear (30/48) on the FOLLOW board, walls and tight no slower than forward
+ 2 s, wood arena stuck < 26% with food >= forward only (5.0). The counter version within 10% of the exact one at 1x-3x, fails at ½x
(the counter does). Risk: in the wood arena with no food in view, "moving = pay-off" may let a bug circle forever.
