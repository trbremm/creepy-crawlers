## 2026-12-13 22:06 — When should the hive keep an unexpected change


#101 hive-judgement. Can the hive distinguish an injury from a discovery
and choose repair, preserve, investigate or develop? Manager coordinates.
Use #99 frozen diagnostic seed 11, #98 food ports, eight signed edits
per new parent. Interpret worth as predator-free feeding over 80 ticks.
Higher/lower fresh mean than parent defines gain/injury, separate ties.
Same question as #99 but reward feeding instead of resemblance. The
agent sees before and after on one scene, paired neural summaries and
diagnostic scores. No true gene identity or candidate outcomes.

Before running. Preserve as is, repair one .16 step against diagnosis,
develop one more .16 in its direction, clipped at bounds. Either edit
costs .05 meals per episode. Investigate pays .15 for six common
extra scenes for all three and then commits by highest measured
mean less edit cost (preserve first on ties). These are invented lab
tradeoffs. Learn all four action values on trial outcomes; final
decision after purchasing the test is supplied. Train a separate
injury/gain estimate against actual parent. Three disjoint sets of
64 parents, seeds 10111,10129,10147. Shared new 64 parents 10199,
64 fresh scenes per case. No pilot/evaluation overlap. Freeze choices
before fresh scoring. Same paid probe count in expectation via exact
mean over uniform allocations. Compare against unconditional policies,
training-best constant, no probe, no extension, always probe and
meal-only judgement. Score damage to gains as well as mean net meals.
Count parent-level wins. Keep a capability if it beats its ablation
all three times. Reject targeting if random allocation ties or wins.

Treasurer funds one test, then stop. Blind ML specialist expects weak
diagnoses to merit probes, project reader expects ambiguous consequences
even with correct diagnosis. After objections measure probe return with
correct and incorrect diagnosis, and with one-scene ties. Predict
judgement beats automatic repair and preserve. Gains from development
are uncertain; monotonic improvement is an especially strong assumption.

## Outcome and handoff

[School](../../agent_shelf/information/judge.py) ·
[Live placements](../../agent_shelf/information/judge.cjs) ·
[Single decision](../../agent_shelf/information/judge_pair.py) ·
[Records and frozen readers](../../agent_shelf/information/judgement1/).
Exported edit and activity via a main guard in diagnose.cjs. Diagnosis
uses the #99 seed 11 signed prediction for repair and extension, even
in the simpler value policy. Observation includes before and after seed
cell responses on ticks 4 and 11, mean absolute activity over time,
diagnostic scores and gap, total change magnitude, and one paired
feeding observation. No genome values. The first 64-tree ensemble per
fit predicts advantages relative to preservation, the restricted probe
value, and mean change vs parent. A second ensemble uses first meals
only to judge value. Both use bootstrap samples and measured payoffs
on 24 training placements per case. Scripts supply the actions, costs,
probe selection of a final action, and simulator. No Smol update.

The three fits share 512 test cases (64 parent designs, 8 edits each).
Four choices per case are scored on matched worlds. For evaluation we
record counterfactuals for every action. The learned gate sees no pilot
before choosing. Only an investigator uses those six scenes and pays
the cost. Each test row has its own 64 final placements. Independent
seed ranges by phase. Full population 143 injuries, 133 gains, 236
ties compared with unedited parent, using strict mean differences.

| Net meals/episode | 10111 | 10129 | 10147 |
|---|---:|---:|---:|
| Full |4.01536|4.01563|4.02799|
| Skip investigations |4.00411|4.01373|4.03469|
| Same number, uniform allocation expectation |3.99196|4.00946|4.02231|
| Remove development including from pilots |3.99181|3.99853|4.00227|
| Meal-only value with pilots |4.02057|4.03059|4.03224|
| Meal-only value, no pilots (descriptive) |4.03233|4.03381|4.03372|

Unedited parent 3.852. Always preserve 3.729, repair 3.785, extend
3.291, investigate 3.945 (training-best fixed choice for each).
Hindsight best net terminal action 4.105. Post hoc rule repair on
first-scene loss, else keep 3.999. The full policy beat preservation
on 40/34/39 parents and lost on 10/10/12. Against skipping probes it
won on 8/2/4 and lost on 20/19/18. Against uniform allocation it
won on 45/39/43. Small mean advantages depend on a few big rescues.

| Counts | 10111 | 10129 | 10147 |
|---|---:|---:|---:|
| Initial preserve / repair / develop / investigate |333/72/1/106|425/50/5/32|360/79/2/71|
| Final preserve / repair / develop |416/84/12|438/66/8|416/81/15|
| Predicted sign right on injuries /143 |80|72|73|
| Predicted sign right on gains /133 |121|125|124|
| Gain still above parent /133 |131|131|128|
| Injury improved vs change /143 |71|64|66|
| Development best net terminal action among chosen extensions |9/12|3/8|13/15|

Raw gains above parent under automatic repair 2/133. No previously
tied case fell below parent on raw meals with full policy. Extensions
that further improved an already beneficial change after edit cost
3/0/8. Advantage of allowing extensions does not prove reliable discovery
of which gains will compound. Returns to probing correctly diagnosed
cases summed +2.68/-2.84/-2.78, wrong +3.08/+3.81/-.65; small wrong
groups 9/2/6. Neither proposed explanation is established.

All advisers and manager stop. Keep the three terminal choices as a
baseline. Reject a consistent gain from buying observations at this
price. Meal-only value beat the richer policy all three times. This
comparison still uses internal diagnosis to construct the candidate
edits. Next separate action value from the diagnosis by holding it fixed.

### Same diagnosis, opposite value

Post hoc witness for the meadow collaboration. Zero-based rows 277
and 349 in 10199.npz, choices.json and fresh.json. Same true and
predicted signed code 5, dock.reach increase. Both see 4 to 4. Net
repair minus preservation (before any pilot fee) +1.528125 and
-.51875 respectively. Reader 10129 investigates then repairs 277
(17 keep, 27 repair, 0 extend over six pilots) and keeps 349 immediately.
Reader 10147 repairs then preserves across these cases, 10111 keeps
both. Match only the signed code and first meals here. Full neural
vectors, contexts, and placements differ. Future frozen injection
could clamp the diagnosis message and vary receiver context. These
selected rows are for replay, not new confirmation.

~~~powershell
python -B agent_shelf/information/judge.py report
python -B agent_shelf/information/judge_pair.py
python -B agent_shelf/information/judge_pair.py --pair agent_shelf/information/judgement1/witness.json 277-before 277-changed myDecision.json --scene 101992770
~~~

Use 349-before 349-changed and 101993490 with a different output file
for the second. Options --policy full, direct or simple (meal-only,
no probe), --reader 10111, 10129 or 10147. Default 10129 illustrates
both responses. Rebuild with judge.py collect NEW, freeze NEW,
evaluate NEW, report NEW. Rebuilt observations identical, trees, choices
and fresh scores byte-identical. Checked both witness decisions and
all inputs again after extracting the single-pair reader. 18 existing
tests passed. About five minutes, CPU, three advisers. Turn token meter
unavailable. No batches or credit. Outstanding cached 2614784,
uncached 38057, output 12612, none cleared.
