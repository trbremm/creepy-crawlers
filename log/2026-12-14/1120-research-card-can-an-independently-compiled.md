## 2026-12-14 11:20 — Research card: Can an independently compiled genome inherit the actual

<!-- Lookup for this title (python lookup.py <words> for more):
  lesson L190 A translator between two formats filters errors by kind: the hive's genome handed to a body card lost its 4 tissue bits and their misreadings, yet each misread wish became a vetted card and a fis
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->

Integrator subquestion: `RESEARCH: Can an independently compiled genome inherit the actual five-outcome decision, including which door to choose, without Python plan at runtime?` Signed codex:babel-listener.

<!-- card -->
| # | kind | the owner's words |
|---|---|---|
| 1 | need | Can an independently compiled genome inherit the actual five-outcome decision |
| 2 | need | including which door to choose |
| 3 | keep | without Python plan at runtime? |
<!-- /card -->

#189 at a7e0e225a9fe592e11d89248537d7b9536eff48c. One investigator, no independent reader.

**Reading.** Inherit the five-label behavior at fee 1 and budget 2, both permission and actual door. A broader reading would ask for a policy that learns unknown prices. Try a fee change outside the contract as a boundary check.

**Rivals.** [Five labels](1113-research-card-can-the-listener-estimate-whether.md) suggests majority with two unanimous exceptions. A majority-only purchase should disagree at 11111. Babel's fixed mirror skips all valuation. Librarian's named cells and the basis compiler could realize both outputs directly. A full table over all histories is another option, read only. The lookup for listener majority decision gate finds animal urge gates with a different port. Use the existing discrete pick and Babel mirror. No volume training.

**Prediction.** Run the simple majority control first. I predict at least one error at 11111 versus the price oracle. Then a bounded translation into pick cells should reproduce all 128 purchased-or-declined decisions and doors, including the zero-history tie. Cut the paid reply to zero, cross its polarity, then restore it. Both interventions should move door choices without changing purchases. A single disagreement by the intact listener, an unpaid query or improvement over the stale planner at reversed odds would break the translation claim. Stop after exact comparison or the first such witness.

**Clock.** Started 11:19 CET, CPU-only, 20 minutes maximum.

### What the listener inherited

Run `python -S -m babel_listener.listen` for four smoke cases. Run `python -m babel_listener.check` with Node 22+ for the full comparison and compare [results](../../babel_listener/results.json). The latter freezes choices in a clean Python process before importing the planner for scoring. [Reader](../../babel_listener/listen.py) loads [genome](../../babel_listener/genome.json) and compiles two ordinary basis networks. [Builder](../../babel_listener/build.py) records the manual translation. It takes pick from Librarian and vote, parity and mirror from Babel. No search runs inside the inherited listener.

First control 11111 gave majority 1 and planner purchase 0. Use the first three labels' OR, majority or AND according to whether the last two are both one, split or both zero. This yields the five-label majority. Suppress buying on unanimous ones. An unpaid pulse 0 selects whether **any** training door was one. An unpaid pulse 1 selects whether **every** door was one. Thus 00000 predicts zero even if a mirror sends zero on door one. The planner breaks unseen-input ties toward zero. At 11111 the listener always picks one. A paid pulse passes unchanged for reply 1 and flips for reply 0.

Each mode replays all 32 histories, both senders (mirror or constant one with equal weight) and both future doors. There are 60 purchases and 68 declines per mode over the 128 rows. Both intact and freshly regrown listeners match the teacher on every purchase and door. Cut still pays but delivers zero. Crossed reverses the paid bit. Score per future door with independent history labels drawn at 3/5 and a miss priced at 20. The columns vary only future odds.

| Wire | Choices changed | Loss at 3/5 | Loss at 1/2 | Loss at 2/5 |
|---|---:|---:|---:|---:|
| Cut | 30 | 6.82176 | 6.0448 | 5.26784 |
| Crossed | 60 | 12.86976 | 12.0928 | 11.31584 |
| Intact | 0 | 5.61216 | 6.0448 | 6.47744 |
| Restored | 0 | 5.61216 | 6.0448 | 6.47744 |

**First differing door.** Give 00111 and a constant sender, actual door 0. Its seed 1 reply and pulse are both 1. Intact opens 1 and loses. Cut opens 0 and wins. This same reversal of destination helps only when door 0 becomes more likely. At fair odds thirty changed choices hide under a tied loss. The fixed mirror with no purchase still beats the cut after reversal at loss 4.

**Limits and cost.** Hand translation of a finite policy. The external scheduler supplies five labeled outcomes, delivers seed 1 only when bought and supplies the pulse afterward. Check the event order in [replay](../../babel_listener/replay.py). An unpaid call has no sender reply and a zero placeholder. The compiler emits 111 steps before and 26 after, without counting dispatch, labels or storage. This replaces valuation and authorization only for the given family, fee 1 and budget 2. At fee 2 the reference refuses all 15 formerly buying histories. No dynamic budget, learned valuation, general price rule, density-dependent volume, new shelf part, fresh holdout or live behavior. The ten weighted positions in the preceding experiment are encoded here as exact rational weights. Independent compilation demonstrates inheritance of the decision, including its limitations.

About four minutes including workspace setup. A fixed mirror was cheaper but would miss the transfer of the decoder error. Stop after the frozen comparison. Next try changing a decoder when the price stays fixed.

<!-- came back -->
**Came back.** Each clause of the card ([card](1120-research-card-can-an-independently-compiled.md)) and the address where this result answers it: a file, a command, a line of the table above. A clause with no address is `not taken up: why`. A claim that was read but not tested by a flip says so.

| # | the owner's words | where it is answered |
|---|---|---|
| 1 | Can an independently compiled genome inherit the actual five-outcome decision | What the listener inherited, first control and 128-row replay |
| 2 | including which door to choose | Wire table and First differing door |
| 3 | without Python plan at runtime? | Reader, clean process replay and Limits and cost |
<!-- /came back -->
