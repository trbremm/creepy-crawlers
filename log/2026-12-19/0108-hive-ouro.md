# Hive 4.0 experiment with Ouroboros

Before scoring at b5c6f3509. Aim for continuous offline learning from
explicit text sources and selective recall of which subject a modifier
belongs to. No background collection. Prior 0056 got 24/48 on scope,
including 0/48 at fixed gain. L196 suggests swapping scope at fixed words.
Reuse the actual Voice projection and 0056 single-clause school.
Pandora points at language-relay and Oppenheimer at 0056. Hive 3's
gate lost to plain proposals. Compare simple suppliers on identical input.

Prediction. Growing context branches only after competing continuations
should improve next-word prediction over a frequency baseline and use
fewer cells than storing every context. Test against a one-word and full
history control too. Run both directions. The old strength-only reader
cannot distinguish two queries on one text. A learned response field
around a queried address should help on longer sequences, but may be
no better than plain proximity. Test frozen restart, shifted words, cut,
opposite queries and absent addresses. Keep the two evidence levels
separate. Explicitly supplied addresses and boundaries are scaffolding.

Before extension. The three grids transferred to unusual order, but plain
inverse-square distance tied and did better on three clauses. Predict
both may follow the wrong modifier with a nested intervening subject.
For a separate hive-only test, alternate spellings of four modifiers
across a partition of public training sentences. Can the memory rejoin
them by comparing left and right neighbours after restart? These four
candidates are supplied. Predict better than count alone, challenge
with a larger candidate menu. Do not feed lexical guesses to the body.

Before further control. Mirroring the grid scored 36/36 nested questions
but failed all shifted ones. Opposite outcomes allow a sign shortcut.
Cross the two signs independently. Compare with a pupil seeing all four
pairs in plain and nested layouts. Hold out nouns, verbs and conjunction,
then change embedded length. Test if offset fitting survives that shift.

Before error branches. Continued practice fixed nested and stretched
examples but delayed answers fell from 36 to 18. The third following slot
can hold either the desired modifier or the other subject's modifier.
Try copying the old grid after a large residual, indexed by the adjacent
token without specifying a comma. Predict recovery on delayed and nested
together, then change comma to parentheses and cut branch access. This
is a supplied local growth rule. Score retained failures separately.

## Text intake results

[Try the tools](../../ouroboros/HIVE4.md). The explicit feed is a hive
supplier, independent of the body. Raw sentence text from UD English
EWT r2.15, see WORDS.md for credit and hashes. No atlas, dependency
labels, or evaluation evidence used for training. Other experiments
have inspected this public data. This is held-out replay, not blind.
Train 12,544 lines, 213,255 tokens, 16,520 types. Exclude exact training
token sequences from test. Remaining 1,973 lines and 26,965 tokens.
Predict every token from each direction separately including first
positions. Correct means first candidate equals observed token. Earliest
leader wins ties. No online updates during scoring.

| Reader | Following | Preceding | Context nodes both ways |
|---|---:|---:|---:|
| Global frequency |1610|1610|2|
| One prior word |3686|4493|at most 33042|
| Split after conflict |3893|4754|251619|
| Every context through six |3929|4808|1383475|

The learner updates the shorter suffix first and grows a deeper node
when its parent has four observations and competing successors. Root
always admits a first token. The full baseline stores every suffix,
evaluated one depth at a time. Growth used 18.2 percent of the nodes
and lost 90 correct out of 8,737 full successes in aggregate. The
3,509,668 byte gzip checkpoint was reopened for evaluation. Nodes are
not bytes or joules. Alphabetic-only successes went from 2004 to 2184
forward and 2043 to 2280 backward out of 21081. These modest numbers
measure continuation, not a fact database or general comprehension.

Alias counterexample. In about half the sentences (one coin
per whole training sentence), substitute four opaque names for never,
also, always and still. After restart compare distributions of left
and right immediate neighbours. For seeds 127, 131 and 137 the correct
original ranked first 2, 3 and 3 times out of four on both the supplied
menu and open vocabulary. Closest frequency among four tied each total.
No advantage demonstrated. No inferred synonym was adopted.

## Addressed scope experiment

Pandora hive4 school runs a fixed synthetic replay. Mendel validates
the new scope card. The 0056 pupil trains on the same 256 single clauses,
then freezes. Its isolated physical pulse response to each token supplies
the signed signal at each position. The supplied query token must occur
exactly once. Missing or repeated anchors abstain before evaluation.
Only numeric addresses reach the reader. Each position relative to the
query uses its nearest centre on grids of width 1, 3 and 5. Their mean
weight multiplies the signal. Normalized residual updates the visited
weights after the answer. This is a supplied nearest-centre projection,
not emergent curvature or measured physical interference. It adds a
readout to Voice. No claim of autonomous parsing or a live body.

48 training questions about two clauses with opposed outcomes.
The same input is queried twice. Test with unseen subjects, verbs and
join. Front and delay move the modifier before the subject or two
positions later. Long combines all eight signs over three subjects.
Nested inserts the second subject between the first and its modifier.
Crossed includes same signs too. Stretched adds two intervening tokens.
Brackets replaces the commas only. The development follow-up repeats
16 plain and nested crossed training questions twelve times. Continued
updates the same grids. Grow copies grids under the immediately following
address on absolute error above 0.55 and adapts those separately.
Three copies formed per seed, four times the original allocated grid
weights. Unseen keys fall back to the shared grid. Pruned disables lookup
afterwards. This flag is a cut, no savings or learned pruning claimed.

| Frozen reader | New /36 | Delay /36 | Front /36 | Long /72 | Nested /36 | Crossed /24 | Stretched /24 | Plain /24 | Brackets /24 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Old global |18|18|18|45|18|18|18|18|18|
| One grid |36|24|18|66|18|12|16|24|12|
| Three grids |36|36|36|66|18|12|9|24|12|
| Inverse square proximity |36|36|36|72|18|18|18|24|18|
| Reflected grids |36|0|36|72|36|18|9|24|18|
| Continued |36|18|36|72|36|24|24|24|24|
| Grow |36|36|36|72|36|24|18|24|12|
| Branch cut |36|36|36|68|18|12|9|24|12|

Shuffled outcomes scored 3/36 on new. Cutting the physical seam silenced
all outputs. The ordinary and grown readers replayed exactly across
separate Node processes. Seeds repeat stimuli, not independent samples.
The supplied split retained delayed readings but traded away punctuation
transfer. Next distinguish new delimiters by how their surrounding
phrases behave, with swapped meanings and a frequency-matched foil.
No field used the public benchmark or external lexical guesses.
