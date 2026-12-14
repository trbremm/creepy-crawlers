# Gestalt 03 | What is a question worth?

Run `python -m pandora run gestalt` at the repository root. Try
`python -m pandora run gestalt --fee 2` to watch the review organ switch
from buying a missing bit in eight cases to buying it in three.
The 1101 diagnostic always uses fee 1. See [the recorded sweep](results.txt).

## What grew

[The genome](decision.json) defines one minimum selector, two copies inside
a terminal decision, and three terminals inside a decision about asking.
[The adapter](organ.py) expands positional genes into native volumes modules
and compiles them. Every scale uses the same stateless runner. On integer
losses, clipping a difference gives its sign. Adding the square leaves
only a positive sign active. The first alternative wins ties.

The host supplies four nonnegative integer weights in order (truth, reply)
00, 10, 01, 11 with positive total. A mistake costs 8, abstention 3.
The organ returns 0 or 1 to act, 2 to abstain, or 3 to buy one check and
follow the low or high branch. The host routes the actual reply only after
purchase. Predicted loss is summed over the weight mass. A check costs its
fee per case, including when a check bundles two ticks.

## Three translations

* Gate. Given y and z, predict (x equals y) OR z. Ask for x.
* Colony. Replay the Gestalt 01 adaptive tree over all 25 delayed pairs
  of normal, grounded x/y/z and stuck-high members. Given four public
  replies, decide whether to reopen the diagnosis. Ask whether repeating
  010 for one or two ticks disagrees with the ordinary pair's prediction.
  The Boolean replay reproduces the 6 and 9 catches in
  [Fractal](../fractal/gestalt_check.txt).
* Review. Given Pandora's shared close/challenge action, predict the
  reference action. Separately offer the recorded placed review or
  privileged access to the second reference input. The latter is a
  hypothetical sensor. No new model inference.

The [replay](__main__.py) compares all three immediate plans and nine
conditional plans, flips reply polarity, cuts the purchase wire and regrows
the original. Ask and pause count cases, including pauses after asking.
Cut and always-ask are total losses under forced policies. Compare within rows.
An independent coin preserves relative outcome frequencies and never sells.

## Where the boundary showed up

At 1101 one ordinary pair and two outsiders remain. With a one-tick offer,
reopening all three costs 8. Buying costs 3 plus 6 for two unresolved cases.
Two ticks at the same bundled price resolve all three for 3. Even at fee 2
the bundle wins for 6. Remove outsiders from the forecast and both offers
are ignored. The organ predicts zero loss and incurs 16.

These forecasts count the same finite worlds used to score decisions.
This tests plan selection given a model. The genome is hand-authored.
Learning forecasts, choosing the probe itself and detecting unfamiliar
worlds remain open. A useful next test would freeze forecasts from earlier
observations before revealing a new fault family.

## Gestalt 04-08 | Learning how long to look

Run `python -m pandora run gestalt --learn` to reproduce [the sweep](learned.txt).
Try `--learn --fee 1` to lower the tick price for the anchor and calibration
experiments. The opening two-tick baseline always charges one per bundle.

### What changes with experience

[The memory genome](memory.json) grows four delayed counters. A supervised
training tick increments one (truth, reply) bin. Lowering the write input
freezes the counts. [The replay](memory.py) checks the readout against
direct counts and verifies two conflicting inputs leave the frozen state unchanged.
The host supplies feedback, chooses whether to pool contexts and routes
the frozen weights into the original decision circuit. No test labels update it.

Training on 16 ordinary pairs and nine stuck-high pairs produces (16,0,0,9).
The decision to always check transfers imperfectly. It misses one of nine
stuck-low faults and 864 of 2,008 unfamiliar single replacements.
The latter slice contains only faults, so always reopening wins trivially.

### Why there are twins

A member is any fixed binary truth table on eight addresses. Bit i of its
integer mask is its output at address i. The right member sees the previous
address, initially zero. A fault means the ordered pair is absent from the
16 ordinary pairs. The four original replies uniquely select an ordinary
reference. An additional equality check matches the reference exactly when
the two addressed bits have both changed or both stayed the same.

Draw an edge between those bits. Matching all checks forces the change
flags to agree within each connected component. With 16 vertices, at least
15 edges are needed to connect them. Any disconnected matching trace permits
a component flip, even for an adaptive observer following that trace.
[The search](coverage.py) extends each four-edge history by 11 legal edges.
This is minimal for resolving the pair up to simultaneous complementation.
Each digit in the printed schedule is an address from 0 to 7.

At 1101, (235,187) and (20,68) answer every equality question alike.
One hypothetical read of left bit zero splits them. Masking that read
loses all 16 twins. No equality-only question can replace this sensor.

### How much to buy

[The host](anchor.py) supplies the search, candidate prefixes, reference
comparisons, early exit at first mismatch and elapsed tick totals.
The decision genome prices terminal choices from learned counts. Its
minimum module compares total training losses including time. The cap
is selected once per training population and fee. The first four replies
are sunk cost. A mistake costs 80, abstention 30, and each additional
tick costs the selected fee. The direct read is tick 12.

The initial school uses all distinct one-bit edits outside the archive
and all twins, balanced by replaying ordinary cases. At fee 1 it selects
complete inspection. The perfect score reflects the designed sensor and
finite domain. At fee 4 it abstains. [The crossed replay](latency.py)
swaps only training tick totals or only outcome tables to explain why.
Hybrid rows are diagnostic. Only the matched rows come from one population.

At fee 4, changing both selects four ticks and reaches 14.1647 on a
50/50 mixture of ordinary replays and 65,088 unseen faults. This equals
the best of the 117 prefix and action combinations scored after freezing.
The test cases are held out of fitting within each experiment. Different
experiments revisit the same finite universe. No new ordinary cases exist.

Eight disjoint fault samples chose caps 4,4,3,3,4,4,3,4. On their shared
test, cap 4 missed 3,841 of 63,576 broad faults and 124 of 216 subtle
faults. Balanced losses were 14.1555 and 37.4167 respectively. Abstaining
costs 30. For the subtle set, even full inspection costs 35.75.
The choice depends on what faults are likely and how expensive a miss is.
A future live trial would need an actual source of absolute readings and
a representative stream of confirmed outcomes.
