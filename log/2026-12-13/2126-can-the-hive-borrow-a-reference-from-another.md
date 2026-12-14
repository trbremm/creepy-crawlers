## 2026-12-13 21:26 — Can the hive borrow a reference from another view


#96 hive-forward. How should the LLM hive advance given project cognition
and computation findings? Manager coordinating, three adviser agents.
Treasurer (also blind mathematician) funds one 3-4 minute archived replay
before adding cue passes. Math asked for forced aim, selected and neighbor
flips and absolute answers. Raw neighbor digits are already overwritten.
Blind LLM specialist predicts local references beat perfect selection.
Project LLM specialist, familiar with [#84](1941-hive-doubt.md), suggests
[fly sleep calibration](../../PARTS.md) but warns of polarity and lookup.
After objections both require transfer. Replace nearest matching on
identical prompts with fixed positive midpoint from reversed neighbors.
Same-view midpoint diagnostic only. This costs no extra archive collection.
Keep transfer if it improves both complete bit pairs and exact downstream
XOR over perfect aim alone, pooled other triples and cyclic next triple
(same roles), checking spread across triples. Otherwise localize failures
before building. Check wrong target within triple too. Stop at this decision.

## Decision

Replay with `python -B agent_shelf/information/borrow.py` from root.
[Script](../../agent_shelf/information/borrow.py) uses #84 doubt1/fresh.npz,
the same SmolLM2-135M, turn1 frozen heads and #77 pair tree.
No new model calls, fits or seeds. 16 previously inspected triples x
6 orders x 3 targets give 288 cues. Each has 8 worlds. The 384 saved
payload prompts supply just 96 ordered contexts x two middle bits x
two last digits. Subtract the 0 log odds from the 1 condition's log
odds (last digit intervention), then subtract the frozen cutoff.
A borrowed cutoff is the mean of those margins at synthetic middle
0 and 1 after exchanging neighbors. Four extra prompts per uncached
read over the original three. All references and XOR are handwritten.

| Cutoff and aim | All eight right /288 | Bit errors /2304 | XOR errors /2304 |
|---|---:|---:|---:|
| Original |178|440|644|
| Original, true address |183|420|612|
| Other triples pooled |181|428|644|
| Next triple, reversed roles aligned |183|420|628|
| Next target, same triple |212|304|472|
| Reversed neighbors |227|244|380|
| Reversed, true address |234|216|360|
| Same view lookup |279|36|72|

All 96 differences increased with middle bit. Same-view lookup therefore
gets every correctly aimed bit by construction. Reversal fixed 79 cues,
broke 30, improved 8 triples and hurt 2 versus original. Against next
target it improved 6 and hurt 2. At drum=1 both margins were negative
(-.239 and -.271) but both clear borrowed cutoffs (-.542 and -.529).
At velka/frobin/nuzim the frobin=0 margin -.410 just clears -.418
and becomes wrong. Keep both witnesses.

With reversal the answer changed on 908/1152 target flips and 8/2304
irrelevant flips. Nine cues missed aim. Of 244 errors, 208 occurred
on correct aim. Each world also supplies three unordered pairs. XOR
asks if two bits differ. In 54 cases both were wrong and XOR was right.
A second direct recomputation from raw scores confirmed 244/380/54.
All 18 existing information tests passed.

Both LLM advisers and math support transfer within this archive.
The wrong-target gain leaves shared context in play. Keep the
cross-view test, leave the live hive unchanged. Next freeze this rule
on fresh triples, cross retained target with changed neighbors and
changed target with retained neighbors, rotate controls symmetrically.
Compare a single cheaper shared reference at matched coverage.
Require gains by triple and both operands before trusting a join.
In the research workflow try passing a distinguishing pair alongside
a conclusion and test the recipient on a changed case at equal effort.
No evidence yet for transfer to prose or a live team.

Expected to choose between aim and calibration. Also found a shared
context effect worth separating. Treasurer recommends stopping here.
About three minutes elapsed including review. Turn tokens unavailable.
Whitespace batch terms missed, repaired by direct read. Unmatched,
zero credit. Outstanding cached 2,614,784, uncached 38,057, output
12,612 tokens. None cleared.
