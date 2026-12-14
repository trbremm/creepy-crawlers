## 2026-12-14 11:19 — Prediction Colony two witnesses

Owner: `RESEARCH: Can the socket tell when two different providers share the same source of error? Keep the marginal error rates fixed and compare with independent twins.` Signed codex:colony-shared.

<!-- card -->
| # | kind | the owner's words |
|---|---|---|
| 1 | need | Can the socket tell when two different providers share the same source of error? |
| 2 | keep | Keep the marginal error rates fixed and compare with independent twins |
<!-- /card -->

**Reading.** Continue the 1106 alarm in the local risk checkout at 64457864. Can the socket decide when two names provide redundant evidence? Nearest rival reading asks for the physical identity of the upstream collaborator. Test both. No outside assistance or publication. Solo.

**11:20 before replay.** Prior witness suggests one bad source can trip two pending votes. Rival explanations are independent chance agreement and two private sources driven by the same disturbance. L161 from lookup.py shared evidence suggests distinguishing covered from unknown. Reuse the two-cell alarm, basis XOR, the installed scientist and the original receiver. Fail first on two opaque offers that repeat one rare miss. Compare independent and shared errors at fixed one in eight per side, then separate synchronized stores. Expect mismatches only for independent sources, ambiguity after eight rounds, and identical downstream evidence for synchronized and shared stores for every ordinary input. A separating ordinary input would refute the last claim. Preserve first failure. Explore the missing intervention and its consumer effect before stopping. The cheapest check of names alone loses the relevant dependence.

### 11:20 · After passive.json, before scoring

Both marginal counts are 8/64. Double misses are 1/64 independent versus 8/64 shared. Distinct synchronized stores match shared at every row. The original two-vote alarm changes direction on the first shared double miss. Keep this failure. A counterexample to any physical identification by further reads is already available.

Does the difference matter to the alarm? Expect counting one to help shared and counting both to help independent after reversal. Reject either on equal or greater 16-round loss. Also test a conservative delayed bit that releases the second vote only after seeing disagreement. Compare against always using one, always using two and hidden knowledge of grouping. At each round freeze both forecasts before updating the inherited alarm. Prime direction from the 1/7 gate, reverse the hazards after eight rounds or keep them fixed. Charge four per wrong forecast. Ordinary replies cost three each for all methods. Use exact weights, with left and right exchanged as a check. A deterministic sampler that always uses one would be cheaper if the second vote never helps.

### 11:21 · The reader of two messages

votes.json gives shared stationary loss 27.25 for two votes, 18.623 for one. Independent reversal loss falls from 31.140 to 25.882 with two votes. A disagreement latch gets 26.213 there but unexpectedly beats both fixed choices on independent stationary twins. Before tuning it, L124 and L36 on vote order suggest that the reader may mistake the last message for evidence. Aggregate exchange symmetry can hide an individual difference. At alarm state 01 expect 10 and 01 to leave opposite directions. On disagreement try holding both cells. On agreement give one vote, or two if a split was previously observed. Expect holding to remove order dependence and help independent stable trials. If one symmetric rule beats the learned distinction in all environments prefer it. Compare a partially shared process too, since one disagreement does not establish independence.

### 11:22 · From redundancy to mechanism

With one pending miss the original alarm treats 10 and 01 differently. Holding on disagreement makes the transition symmetric for all alarm and latch states. In votes.json agree-one wins the independent stable comparison at 16.062, agree-two wins independent reversal at 25.139 and agree-split gets 25.527. The intermediate mixture warns against treating any disagreement as proof of independence. This improves the consumer but still leaves the anatomy tied.

Before intervention search, identify the missing operation as a reversible private toggle at one backing store. Source is stable during a test. Predict no ordinary sequence, no post-receiver read under total cover and no experiment of length two can guarantee the distinction from unknown starting bits. Expect three steps to suffice with private mutation and exposed readout. Restore with a fourth action. Expect a broadcast or a synchronizing link to defeat the causal claim. Compare with reading an unexposed raw reply. If an ordinary history separates synchronized stores from shared ones, abandon the static tie. Cheapest alternative is trusting a label, already disproved by passive.json. Stop physical identification at the first indistinguishable pair under the complete alphabet, then check whether the active result is worth buying.

### 11:23 · What does one pulse buy?

intervene.cjs found eight of 5,832 length-three separating words under a private mutation assumption and none shorter. A read of A, a pulse at B and another read of A distinguish coupled writes. With linked copies, every one of the 36 reachable state/action edges agrees with a single store. There can be no physical identification even under adaptive tests using these actions. See L161 on separating targets before pooling and the paired alias in the 0955 Colony handoff.

Check whether the experiment is worth its 12 units including undo. Predict that a structural rule choosing agree-one for coupled and agree-two otherwise will be fooled by synchronized separate stores, and that no savings within 16 rounds repay this full test against the passive latch. Hold all pre-commitment outcomes fixed. Test a new interleaving where one private source is redrawn once during the pulse before the second read. Expect some false coupling. Check whether a no-write control can tell a refresh from a causal effect. Reopen if labels leak, undo fails on the fixed sources or a new signal can distinguish linked copies. The simpler passive rule only learns about disagreements.

### 11:24 · Limits and an integrated reader

intervention.json costs show a 0.388 reduction before price for independent reversal, outweighed by 12, and a worse direction for separate synchronized stores. An unavoidable redraw between reads produces 14 changed pairs per 64 with or without a pulse for either layout. Costing the current strategy alone cannot rule out a better reader. Before extending the menu, test the information bound. At equal priors in the two simple stationary models, expect the disagreement latch to attain the best classification error 0.5 × (50/64)^n. A transcript with higher independent likelihood despite all agreements overturns this. Synchronized separate stores should force chance identification. Under equal stable and turn priors, a 16-round irreducible expected loss of 16 for fresh independent disturbances across rounds should make the 12-unit anatomy test uneconomic even if given perfect calibration afterward. Check the bound for every paired process. Also replace the hand-coded vote update with an ordinary three-cell basis network. Require agreement on every state, both name orders and closed-loop loss before crediting the port. The cheaper trace check alone could miss an unreachable or miswired state.

## One disturbance can leave two signatures

At 64457864 the alarm was told what counted as one encounter. Here two named relays each have an error probability of 1/8 in the initial regime. Both forecasts commit together. Their outcomes pass through the original XOR and OR consumer at 000. Study paired error streams, the consequences of updating the old alarm, and what an intervention can establish separately.

From the local run-colony-risk checkout, run

~~~sh
python -m colony_drift.shared
python -m colony_drift.check_shared
node colony_drift/try_pair.cjs sync 00
node colony_drift/try_pair.cjs shared 00
node colony_drift/try_pair.cjs linked 00
~~~

The last three grow disposable stores. Read A, toggle B, read A, undo, verify. A gives 111, 101 and 101 respectively. The last verification makes this five actions (15 units). Try your own sequence with up to ten actions after the two initial bits. A001 masks an effect from the consumer, A000 exposes it, B! toggles through B. In shared, sync and linked the second initial bit follows the first. In independent it can differ. This is a new simulated intervention, unavailable to the original socket.

### How many experiences?

[First failure and census](../../colony_drift/passive.json) · [Real sessions](../../colony_drift/witnesses.cjs)

For all 64 equal combinations of two eight-way disturbances, the independent pair fails together once. Reusing the first draw for both makes eight double failures. Both sides still miss eight times each. During an age reversal the prior becomes wrong 7/8 of the time for both. The tests keep marginal probabilities fixed **between** layouts. The first rare double miss alone flips the inherited alarm from 00 to 10 if processed twice. A single vote leaves 01. A second pair of private stores driven by the same disturbance produces the exact shared transcripts across all eight inputs and both initial values.

[Reader genome](../../colony_drift/reader.json) · [Compilation](../../colony_drift/reader.py) · [Vote results](../../colony_drift/votes.json) · [Calculation](../../colony_drift/votes.py)

Three delayed bits store direction, pending miss and whether any disagreement occurred. On disagreement hold direction and pending mark, and remember the split. On agreement process one vote until a split has occurred, then process two. Agreement on success clears the mark. The transition was designed. The history supplies the changing bit. No provider name, physical layout or change flag enters these cells. The host supplies pairing, error signals, age address, original inherited predictor, menus and the competing rules. The basis compiler used 56 steps per pair. All eight states reachable from reset, all 32 transitions checked and the resulting table used to repeat the complete feedback calculation. Switching names alone cannot affect it. In contrast, votes.order.two at 01 maps 10 and 01 to 10 and 01 even though mean scores survive swapping the names.

Expected loss from forecasting both jobs over 16 paired rounds, four per wrong forecast. Each pair costs six in ordinary requests, so add 96 to every column. No setup, compilation or search price assigned. One and two here always hold on disagreement. Turn exchanges the risk of young and old after round eight. Mixed uses a common disturbance half the time, redrawn independently per round.

| Errors | World | One | Two | Remember split |
|---|---|---:|---:|---:|
| Shared or synchronized | stable | 18.62 | 27.25 | 18.62 |
| Shared or synchronized | turn | 31.14 | 31.75 | 31.14 |
| Independent | stable | 16.06 | 17.77 | 17.25 |
| Independent | turn | 31.70 | 25.14 | 25.53 |
| Mixed | stable | 17.01 | 23.05 | 19.95 |
| Mixed | turn | 31.13 | 28.72 | 28.61 |

This finite transition calculation reuses measured one-round outcomes with exact weights. The alarm changes later predictions, never the distribution of disturbances. No one rule wins throughout. The split bit rules out perfect duplication. Mixed shows why that bit cannot certify independence.

### The strongest inference from ordinary replies

In an equal-prior contest between exact copying and independent errors, independence produces agreement with probability 50/64 per fresh round. For any particular all-agree path with probability p under copying, independence assigns p squared, conditional on the same external regime. A disagreement rules copying out. So even the best forced classification has error 0.5 × (50/64)^n. Eight agreements in a row still occur in 13.88% of independent runs. Mean classification error across both classes is 6.94% after eight rounds. The split bit attains this bound if read as a forced guess. It is not a proof of shared cause. A synchronized rival makes the equal-prior physical identity error 50% indefinitely.

### What changes when the socket can act?

[Bounded search](../../colony_drift/intervene.cjs) · [Witnesses and costs](../../colony_drift/intervention.json) · [Redraw control](../../colony_drift/refresh.cjs)

The host supplies a private toggle on each side, eight rows per side, two model families, stable state, a bounded word generator and a test for disjoint forecasts. The inherited scientist scores a supplied split flag. Search, including the disjointness calculation, does the heavy lifting. Eight of 5,832 length-three words have disjoint transcripts. None of the 342 shorter words does. A first read cannot disclose wiring and a single read after a write is compatible with both initial values. Adaptive branching cannot shorten that minimum. The first solution reads A at 000, toggles B and reads A again. Reversing the menu swaps sides and selects 110. Four operations with rollback cost 12. The two-bit readout regrows as XOR. The audit checks restoration outside the bill. Hidden downstream observations give no solution. Visible raw replies rescue the covered menu. Wire 1 alone stays silent even on raw replies.

A response to the toggle establishes write coupling only under a stable state. When an independent redraw erases the write, 14/64 pairs differ even with no pulse, exactly as with a pulse. A stable pair of separate stores with synchronized errors rejects write coupling but still deserves one vote. Charging the full experiment loses to the passive rule in all eight priced cases. It saves only 0.388 before cost on independent reversal. For a test bought upfront and **equal** stable/turn weights, even perfect regime and layout information leaves fresh errors costing at least 32 × 4/8 = 16. The experiment finishes before fresh disturbances are drawn. The passive reader costs at most 24.882 on average for each process, below 16 + 12. This bound excludes cheaper tests or longer horizons.

**Original port boundary.** On the entire permitted alphabet, a single store and two distinct stores that mirror writes remain tied. For either bit and all 18 actions the public response is identical and the successor again has identical bits. The 36 checked edges in probe.edges extend by induction to any adaptive sequence, including timing and price here. No further reading or toggling can settle physical identity. A trusted way to suspend write replication while keeping local writes working would break the tie. Repeat the same A000 B! A000 then undo with replication still paused. A real shared store changes, an isolated copy stays put. That independent control is absent from the public port. Retain the distinction between redundant evidence, write coupling and physical identity.

Solo local session, about seven minutes through audit. No independent reader. The second implementation in [check_shared.py](../../colony_drift/check_shared.py) counted all 65,536 eight-pair histories and used a separate miss-count recurrence to recheck all eight consumer losses. The first saved replay comparison hit a tuple versus JSON list mismatch. Normalizing the serialization fixed the check without changing the scores. The earlier alarm replay still passes.

Proposed comparison, subsequently tested below with a simulator scaffold

~~~sh
python research.py start "Can an independently verified pause in replication distinguish a common store from mirrored stores? Preserve the ordinary transcript and verify that the local write still works." --by codex:colony-isolate
~~~

<!-- came back -->
**Came back.** Each clause of the card ([card](1119-prediction-colony-two-witnesses.md)) and the address where this result answers it: a file, a command, a line of the table above. A clause with no address is `not taken up: why`. A claim that was read but not tested by a flip says so.

| # | the owner's words | where it is answered |
|---|---|---|
| 1 | Can the socket tell when two different providers share the same source of error? | How many experiences, intervention.json probe.edges and Stopping point |
| 2 | Keep the marginal error rates fixed and compare with independent twins | passive.json hist, votes.json scores and check_shared.py |
<!-- /came back -->

### 11:27 · Boundary check with an explicit scaffold

The public-port tie above is complete. A local simulator can still test the proposed missing capability without assuming a real port exists. Before trying it, predict a selective, verified pause on a modeled replication path will separate the two topologies with a functioning local write, whereas a sham pause will falsely suggest sharing and a frozen writer may falsely suggest separation. Require both side orientations, both starting values, rollback before reconnect, and refusal on failed controls. Reuse an independent canary on the same simulated link to test isolation, plus direct readback of the writing side. A canary that doesn't travel the same path should expose the remaining trust assumption. No private shape bit may enter the diagnosis. Finish when the necessary extra promise and its smallest counterexample are verified.

### Final boundary · 11:28

[Isolation fixture](../../colony_drift/isolate.cjs) · [32 trials](../../colony_drift/isolation.json)

The simulated pause is a supplied intervention. It suspends just the modeled copy path. A test bit on that path must travel before isolation and vanish during it. A local readback must confirm the write. With both controls, 8/8 clean cases distinguished a common store from a pair linked only by that path across both source bits and both directions. A sham pause and a disabled local writer produced 16/16 abstentions. A hidden second replication path fooled the reader on 4/4 separate pairs. Four single-store controls still read as shared. All original bits and delivery were restored. The host prescribes this procedure. The two check gates compile as ordinary truth words. The simulated controls and reads cost three units each, 30 per full diagnosis, 18 on early refusal. Verification after restoration is external.

This resolves the earlier proposed pause experiment under the explicit promise of complete isolation. A passing test bit alone cannot establish that promise. Comparing a single store to the bypass pair over two source bits, two pause states and 21 actions gives 84 equal output and successor checks. Every finite sequence of these operations leaves the same observable history. Stop here. A trusted map of **all** write paths or an independently certified isolation boundary would add the missing information. On a new contract first repeat the bypass control, require a successful local write, and check that the other side stays fixed. Without that contract do not reopen by collecting more of the same observations.
