## 2026-12-13 21:40 — Teaching Smol to write two crawler genes


#97 hive-scribe. Can Smol develop a reference sense to write project
genomes for novel digital creatures? Use #92 crawler modules. Founders
11 and 29 point into the correct half-plane on all eight nonzero cues.
Reuse their tissue. A writer emits receptor and quarter-turn per slot,
compiled to hunt and two rotated head angles. No correction on failure.
Manager coordinates. Treasurer/math funds one frozen probe and hatching,
asks for edits, clause swaps and word baseline. Blind LLM adviser predicts
target confusion. Project adviser predicts last-clause dominance. After
exchange compare both fields and slots with a clause-only control.

Before collection. Frozen SmolLM2-135M block 12 end state per request.
Fit deterministic ridge per slot on two phrasings, hold out the four
directed combinations of toward/left and away/right in both orders
of senses. Test familiar templates separately from two new phrasings.
Primary prediction from #96 is that subtracting the same request with
one whole clause blanked improves exact two-gene writing over raw and
unrelated references in both orders. Clause alone may beat all. Check
target swaps, one-gene changes on full new wording grid, all eight
individual cue directions per organ, joint movement and live feeding.
Stop after one frozen comparison. This tests a trained external readout,
no update to Smol. Novel means withheld behavioral combinations.

Interim freeze. Matched 7/16 new-wording combinations. Of 16 identical
instructions observed in both slots, nine succeed twice, five only
last and two fail twice. Preserve the archive. One post hoc diagnostic
on these same requests before closing. Ask about each organ last by
reordering clauses, keep its whole second-slot prediction including
receptor. Compare both first and both last with the original on exact
writes and motor tables. Expect an improvement in the last position,
withdraw if it fails on the full new-language grid. No fresh claim.

## Result and replay

[School and writer](../../agent_shelf/information/scribe.py) ·
[Compiler and hatch](../../agent_shelf/information/scribe.cjs) ·
[Archive including weights, requests and all 16 children](../../agent_shelf/information/scribe1/).
Checked remote branches codex/genome-couriers and codex/recover-genome.
The latter at 7fda184c matches local Git blobs for sex_predator,
discover_organs, genome_colonies, genome_foragers and discovery_freeze.
See [genome languages](../../volumes/GENOME_LANGUAGE.md). The written
fields correspond to #93 receptor and angle loci. The compiler picks
founder 11 for food and 29 for hunter, supplies bud/copy/dock/fire,
gain and read times, and rotates both angles relative to the founder.
Left means +90 degrees in Cartesian coordinates relative to the founder
response. No independent invention of developmental tissue.

224 unique prompts on local CUDA. Unit normalized final-token vectors
from hidden_states[12], ridge .001, one deterministic fit per slot and
condition. 48 training requests, 16 familiar held-out, 64 new wording
including 16 held-out. Matched subtracts the same prompt with the
relevant clause replaced by Wait. Shuffled permutes those baselines
within split (seed 9701). Words counts whole-request tokens ignoring
order. First run fixed a reporting loop scope error before model scores.

| Read | Familiar /16 | New held-out /16 | Full new grid /64 | Individual direction /256 | Joint moves /1296 | Live paths /1024 |
|---|---:|---:|---:|---:|---:|---:|
| Words |0|0|7|100|144|108|
| Raw |16|0|9|106|104|100|
| Shuffled |16|4|13|178|400|314|
| Matched |16|7|33|212|648|506|
| Clause alone |16|4|22|156|416|314|

Last three columns use new held-out requests. Half-plane per isolated
organ and nonzero cue, exact velocity within 1e-8 on 81 joint cues,
then entire position paths against requested genomes on 32 common
scenes plus reflections, seed 970099. Paths can agree by accident.
Seven matched tables entirely correct. Both advisers withdrew target
confusion for matched here. All 32 receptors correct. Seven first
and two last directions failed. Matched wins 3/8 and 4/8 against
shuffled 2/8 each. On the full new grid matched keeps 90/128 untouched
genes on single edits versus isolated 128/128. Both orders correct
11/32, both target swaps correct 15/32. No reliable independent editing.

Child 3001 seeks food in the request but flees it in the body. Child
3101 reverses clause order. First step on scene zero changes from
(-.307,-.287) to (+.307,+.287). Across 64 scenes meals go 0 to 58,
survivors 15 to 3. Correct writing need not promote survival.

Post hoc first/original/last exact 2/7/12 of 16 with the same counts
for exact joint tables, 22/33/48 of 64 on full grid. Last uses five
prompts instead of three, reuses both orders, only eight distinct
paired held-out cases. Keep as optional diagnostic. Next freeze this
before new phrasings and compare equal-cost repeated orders. Treasurer
recommended stopping training and examining order. About six minutes
with three advisers, including branch check and custom inference.
18 existing tests passed. No token meter for turn or batch credit.
Outstanding 2614784 cached, 38057 uncached, 12612 output, none cleared.

From project root, replay without a model or write into a new folder.
Replace last with write for original matched. Both paths checked locally.

~~~powershell
python -B agent_shelf/information/scribe.py
node agent_shelf/information/scribe.cjs
node agent_shelf/information/scribe.cjs order
node agent_shelf/information/scribe.cjs hatch
agent_shelf/dish/.venv/Scripts/python.exe -B agent_shelf/information/scribe.py last myCrawler "Seek the food" "Pass the hunter on the left"
node agent_shelf/information/scribe.cjs custom myCrawler
node agent_shelf/information/scribe.cjs hatch myCrawler
~~~

Recollect with the same venv using scribe.py collect NEW then
scribe.py fit NEW and scribe.cjs write NEW. Use a fresh path.
