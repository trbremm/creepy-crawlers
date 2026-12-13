## 2026-12-13 22:23 — When does greater food sensitivity become an injury?

#103 hive-needs. Manager coordinating. Prediction before running. A small transformer
trained on invented tradeoffs should prefer the same change under hunger and
reject it under danger when the measured meal gain and survival loss warrant
that split. I expect >80% of opposite pairs both correct in each of three starts,
lower with mismatched needs. A meal-only judge cannot split. Stop at valuation
on supplied consequences. Test a frozen language receiver on explicit meal
choices in both orders first as suggested by #102. Require 4/4 before injection.

Project adviser (shared #100/101) suspects profile shortcuts, requests opposite
consequences crossed with the same profiles. Blind ML adviser (problem alone)
suspects fixed ranking, requests shuffled needs and varying magnitude with signs
fixed after objections. Test all four corners and a same-sign ratio sweep.
Use five profiles raising one urgency from .1 to 1, plus fed with energy .3
and hunger zero. Value by sum of urgency times signed outcome changes. These
are teaching assumptions. Keep every opposite pair, including small margins.
Compare paired 80-tick worlds, frozen food threshold .012 versus .006, no
genome changes. Safety is survival, integrity a close encounter proxy, learning
opportunity distinct food cues, energy a stipulated upkeep. No tuning.

First pass saved needs.json. 260/517/356 of 893 pairs despite 10/10
full sweeps. No hunger/safety reversal. Shelf drive counters and gates
supply levels and action preferences, no calibration of a zero payoff.
After Treasurer review try one coverage change. Half each batch has
three quarters of effects zeroed and urgencies squared. Predict more
correct pairs in every start if weak effects were underrepresented.
Same cases, seeds, steps, objective. No independent confirmation.

### What happened

[School](../../agent_shelf/information/needs.py) · [Simulator pairs](../../agent_shelf/information/needs.cjs) · [First trace](../../agent_shelf/information/needs.json) · [Coverage replay](../../agent_shelf/information/needs_sparse.json) · [Receiver](../../agent_shelf/dish/needs_receiver.json)

Six frozen sex/independent bodies × 64 shared placements from 10399 × pursuer
present/absent. Same movement table. Only the food gradient threshold changes.
The default reproduces baseline outcomes. The simulator closes the movement
loop. The judge sees a fixed replay, one paired token per need, with the
index supplied by construction. Food change clipped to its sign, survival
difference, −.15 upkeep per episode, negative change in nonfatal ticks within
1.5 units divided by 80, change in distinct noncentral food codes divided
by eight. Close exposure can fall simply by dying early. No wounds or
learning measured. Fed also lowers energy urgency from 1 in the energy
profile to .3. Positive means keep, negative undo, no switching cost.
A direct dot product would reproduce the teacher exactly. The question is
whether a learned receiver approximates it on unfamiliar inputs.

Three CPU starts 11/29/47, 900 batches of 128 random examples each.
All passed all ten synthetic need pairs at all three ratios in both
directions. 167/768 rows had reversals, 893 overlapping opposite pairs
excluding ties within 1e-6. Both judgements right on 260/517/356, cyclic
profile shuffle 106/210/106, needs alone 0/192/0, constant needs and
meal sign zero. Missed the predicted 80% in every start. On 369 rows
only upkeep changed. Hunger value was −.015, all three predicted positive.
Extra coverage got 506/390/394, shuffled 209/207/198, all sweeps still
passed. One start worsened. Leave coverage change unadopted. Both advisers
limit the claim to synthetic success and uneven transfer.

Body 29 start 1 scene 23 with pursuer went from 2 meals to 5, caught in
both, close ticks 3 to 31, codes 6 to 7. All first judges kept for hunger,
undid for energy and integrity, kept for learning and safety, two undid
when fed. Without pursuer 5 meals and survival both ways. Across 384
pursuer rows, meals rose 11 times and fell 47, survival rose 11 and fell
7. Without pursuer no meal gains and 75 losses. No hunger/safety target
split. Next look at the first divergent turn on scene 23 and ask if
exposure predicts later damage at equal time alive.

Following [#102](2218-one-diagnosis-and-two-receivers-in-frozen.md),
frozen SmolLM2-135M chose keep in all four action-word probes, including
both where repair paid 8 vs 2. Stop before injection. Prompt dependence
also appears in [Braun et al.](https://arxiv.org/abs/2505.22637).
No claim about general language ability. Treasurer recommended one CPU
comparison then one matched coverage check. Manager stops after both,
about five minutes with two advisers and Treasurer. Token use unavailable,
unmatched, no credit. Outstanding cached/uncached/output 2614784/38057/12612.

Replay from root with the dish environment

~~~powershell
agent_shelf/dish/.venv/Scripts/python.exe -B agent_shelf/dish/needs_receiver.py
agent_shelf/dish/.venv/Scripts/python.exe -B agent_shelf/information/needs.py
agent_shelf/dish/.venv/Scripts/python.exe -B agent_shelf/information/needs.py --sparse
node -e "console.log(require('./agent_shelf/information/needs.json').rows.find(x=>x.id===29&&x.start===1&&x.scene===23&&!x.safe))"
~~~
