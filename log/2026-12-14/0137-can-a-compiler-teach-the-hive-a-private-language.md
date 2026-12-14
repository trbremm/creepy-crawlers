## 2026-12-14 01:37 — Can a compiler teach the hive a private language

#139 hive-dialect. Can the hive invent its own intermediate language?
Manager coordinates. Before training, blind emergence and project advisers
predict better coverage with collision practice and poor raw swaps.
A random tie would challenge the former. Cross-review suggested measuring
early mastery and calibrating only on half the worlds before swapping
exact natives. Treasurer recommends three paired starts, frozen transfer
and one diagnosis. Start with #116 Bud and #136 graph. All eight triples,
one four-way symbol, three late pair questions. Use identical initial
weights per seed 11/29/47 and 160 writer/reader steps of 16 paired
examples. Compare uniform practice, half pairs replaced by shortest
collision witnesses, and the same selection plus a penalty on overlap
for differing answers. Then 160 steps for a separate editor on single
flips via final answers. No code labels. Check all native cases, new
flip sequences, reversed question order, changed reference, larger
overlapping worlds and partner swaps. Preserve all final weights.

First result before diagnosis. Ordinary 18/18/18, witness 14/20/20,
contrast 14/20/15 out of 24. Contrast29 sends 21300312, a valid code
with an imperfect reader. Save all nine and keep the original criterion.
Treasurer approves a staged diagnostic. Predict freezing the vocabulary
helps a reader converge. Refit a fresh reader on contrast29 as a control.
Separately let the writer propose whole vocabularies, score by failed
distinctions, imitate elites for 80 steps and freeze before 80 reader
and 160 editor steps. Keep only as exploratory if it preserves distinctions
and readers recover. This buys extra compiler evaluations. No matched
speed or causal curriculum claim for staging.

### What learned the language

Three [Sprout Buds](../../agent_shelf/sprout/sprout.py) per team use the
existing genome (four heads of width eight). One emits a symbol after
three bit tokens. Another sees that symbol and a pair of lane tokens.
A third takes symbol and flip address and emits a replacement symbol.
Outputs use new small heads. No English, pretrained LLM, supplied symbol
meanings, hidden-state link or runtime policy table. Training marginalises
over discrete alternatives. Frozen tests use only argmax tokens. The audit
caches every neural output to permit exhaustive analysis.

[Paired school](../../transformer_shelf/dialect.py) uses the [hive graph](../../transformer_shelf/edit_contract.py)
and [compiler refinement](../../volumes/memory_classes.py). The shortest
distinction is always one question here. The first such question wins
ties, so lesson frequencies can skew. All conditions have 5,120 answer
targets in each phase, same seeds and optimizer. Guided selection also
inspects the graph. The additional contrast loss penalises probability
overlap on pairs with different answers. No early checkpoint selection.

| School, seeds 11/29/47 | Wrongly merged pairs /24 | Late reads /24 | One flip /72 | Two flips /216 |
|---|---|---|---|---|
| Ordinary | 12/12/12 | 18/18/18 | 36/36/36 | 108/108/108 |
| Witness | 4/4/4 | 14/20/20 | 50/52/52 | 86/132/148 |
| Witness plus contrast | 4/0/4 | 14/20/15 | 50/60/48 | 112/180/123 |
| Staged diagnostic | 2/0/0 | 20/24/24 | 52/72/72 | 148/216/216 |

The witness arm ties ordinary at 54/72 total late reads while helping
after edits. No matched team reaches exactness. Ordinary11 merges 001
and 010. Ask AB. Stage11 merges 000 and 100. Ask AB again. Contrast29
has zero collisions, so spend the next lesson on the receiver. A fresh
full-batch reader on that frozen writer gets 24/24 and a retrained
editor gets 72/72. This separates a recoverable read from a lost bit.

### A second way to propose a language

[Staging](../../transformer_shelf/dialect_stage.py) samples 512 complete
lexicons per search round from the writer and retains its least colliding
proposal. The writer imitates it, continuing search until zero errors or
80 steps. Seeds 11/29/47 used 80/6/18 rounds (40,960/3,072/9,216 candidate
draws). Then full-batch reader and editor practice. Extra search, different
example counts and changed scheduling preclude a matched advantage claim.
Keep this diagnostic. The failed proposal persists alongside both successes.
The proposal mechanism and score are supplied. No invented architecture.

In binary order 000 through 111 the two exact writers emit 21300312 and
31022013. Each forgets global inversion, saving one bit per triple. The
compiler checks reference and learned transitions together for all future
flips and ordered AB, AC, BC questions. The earlier absolute-write limit
[#136](0133-what-must-a-hive-writer-tell-the-compiler.md) still applies.

[Audit](../../transformer_shelf/dialect_audit.py) · [Results and shortest failures](../../transformer_shelf/dialect139/report.json)

* Switch editor and reader between two flips. Fit a symbol permutation
  using A=0 only. Start evaluation from A=1. Each direction yields 54/108
  raw and 108/108 translated. The symbols themselves are all familiar.
  From 29 to 47 map 0,1,2,3 to 2,1,3,0. Both advisers agree that the
  protocols match up to names. Translation is external.
* Reverse question tokens to BA, CA, CB. Only 12/24 and 18/24 survive.
  Exchange B and C after sending and leave addresses stale for 16/24
  each. Supplied rerouting restores 24/24. No learned reference tracker.
* Hand-wire two triples ABC and CDE. On all 32 five-bit worlds both team
  orders get 192/192 local answers. For a question across groups, ask
  each side about its relation to C. Feed both replies and a zero through
  the first team's writer and ask AB. All 128/128 cross answers succeed
  each way. The model performs the last comparison. The shared anchor,
  routing, padding and extra pass are supplied. No single five-bit reader.
  Two simultaneous packets cost four bits, plus traffic for the relay.

### Replay and decision

Run python -m transformer_shelf.dialect_audit and python -m transformer_shelf.test_dialect.
Both regression tests passed. Independently checked every exact transition
and both swap totals with integer bit operations. To regenerate weights
in a scratch copy run python -m transformer_shelf.dialect --train then
python -m transformer_shelf.dialect_stage and rerun the audit. These
commands overwrite the local results. Seeds repeat across conditions.

About six minutes elapsed including two advisers and Treasurer. Local
single-thread CPU, roughly 32 seconds across nine primary fits and reloads,
about 15 seconds for staging including startup. No matched token baseline.
Treasurer advises stopping. Expected better immediate answers, observed
fewer collisions and better edits instead. Keep checking writer and reader
separately. Next allow a model to propose a routing change for BA from
failure examples and test on CA and CB with the original protocol frozen.
Score both the new questions and any damage to the old ones.
