## 2026-12-14 10:44 — Prediction Colony age and the cost of doubt

<!-- Lookup for this title (python lookup.py <words> for more):
  lesson L70 Surprise beat movement as a cue to doubt the toddler's teacher. Repeated double taps fooled the change alarm 120/120. **Do:** test rival causes of surprise before acting. ([toddler], [ear])
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->

Owner: `RESEARCH: next research card` Signed codex:colony-risk.

<!-- card -->
| # | kind | the owner's words |
|---|---|---|
| 1 | need | next research card |
<!-- /card -->

**Reading.** Continue #179 at ed5e7aeb. Can the socket learn when retesting is worth paying for from actual outcomes by age? The other reading repeats the predecessor's equal-risk clock comparison. Reproduce it as control. The caller selected Colony, so defer unrelated survey leads.

**Rivals.** The 10:30 log suggests paying when stale forecasts expose enough jobs. The price gate ignores age. L36 from lookup.py retest suggests exchanging the age addresses alone. A third option is forecasting the opposite of the archive without a test. Solo SPAWN, no blind reader.

**Prediction.** First replay the stale miss. At price three, four lost per wrong job, eight ordinary training outcomes per age and two jobs before feedback, expect a probe at four switches but a reversed forecast at seven. One exposed job should never justify buying. Train on counts (1,4), (4,7), (1,7) and (4,4). Test same and exchanged rates on fresh providers, open and wire-1-only menus, same veto. Expect lower loss than even the best age-blind action by menu and clock when the two rates differ and remain stable. Reject that advantage for any pair where it disappears under exact independent binomial training noise. Expect exchange to hurt. No training retests, charge ordinary errors separately. Stop at this two-age comparison. A single fixed count replay would miss estimation error. Started 10:44.

## Outcome · the most changeable neighbour can be the cheapest to predict

The [previous card](1030-colony-drift-and-the-price-of-a-retest.md) already tested age labels at fixed risk. Start here with its failing wait control. The stored 000 and 010 trials pass in both twins. When 10 changes to 00, forecasting the remembered bit misses the first job. See risk.json firstFailure, switched. This is a forecast of the actual consumer output, never a repair of the underlying computation.

Reproduce from the local run-colony-risk checkout, based on ed5e7aeb6b150b0f3cdf90eb0f8a604e45244483.

~~~sh
python -m colony_drift.replay
python -m colony_drift.risk
python -m colony_drift.check_risk
~~~

[Training and compiled gates](../../colony_drift/risk.py) · [New sessions](../../colony_drift/risk.cjs) · [Consumer](../../colony_drift/twins.cjs) · [Frozen evidence](../../colony_drift/risk.json) · [Ordered history check](../../colony_drift/check_risk.py)

In practice the socket waits and receives ordinary first-job feedback. Its training record holds prediction, observed bit and loss. Count disagreements in each of two supplied age bins, one and four ticks. For k disagreements in eight, j jobs before feedback, the empirical totals are 4jk for trusting, 4j(8−k) for reversing and 24 for buying eight reviews. Ties prefer trust then reversal. An external trainer minimizes these totals and compiles two three-input truth words with colony.study. Their inputs are old, delayed feedback and open access. Node reads the compiled vectors on fresh sessions. Neither current identity nor current change reaches either gate. The host supplies the threatened wire, menu, cost, clock, age labels, stationary binary model and three actions. The inherited selector chooses a legal revealing row for a purchase. Only wire 1 is available in the hidden menu. Reversing is a guess, not evidence.

See traces with label (4, 7), exposed 2, open. At age one the buy gate chooses 000 for both twins. At age four it buys nothing and predicts 00. That costs eight on the rare unchanged twin and zero on the seven changed ones, averaging one instead of three. With immediate feedback a guess can lose at most two in expectation when calibrated to the more likely outcome. We did not discover a clock. We learned from differences assigned to its labels.

Mean incremental loss per pair of jobs. Equal weight per age and clock. Each training count divided by eight also defines the stable test frequency. Blind is the best action without age given true aggregate rates and the clock. Frozen uses exactly the named practice counts. Sampled averages independent eight-episode draws per age before freezing, without rounding frequencies. Swapped tests that same sampled rule with just the age-to-risk association exchanged. All columns here use open menus.

| Changes per eight, young / old | Blind | Frozen | Sampled | Sampled then swapped |
|---|---:|---:|---:|---:|
| 1 / 4 | 1.875 | 1.625 | 1.814 | 2.827 |
| 4 / 7 | 1.875 | 1.625 | 1.822 | 3.032 |
| 1 / 7 | 2.500 | 0.750 | 0.773 | 5.217 |
| 4 / 4 | 2.500 | 2.500 | 2.863 | 2.863 |

The frozen 1 / 7 gate never asks. Exchange just the two rates and 0.75 becomes 5.25. Its advantage came from predicting the direction, entirely without inquiry. The sampled 4 / 7 gate pays 0.071 retests per episode and beats the same learner forbidden to buy (1.900). It also beats pooling (1.981). The strongest counterexample to a general age benefit is hidden 4 / 7. Sampling yields 1.900 versus 1.875 blind. Hidden 1 / 4 similarly loses by 0.003. Both fail the broad prediction. In equal risk practice even pooled estimation loses to the old exposure rule. L70 on rival causes of surprise and a second lookup for risk estimate suggest testing sampling variation before adding an alarm.

One review costs one tick and three units. One wrong forecast costs four. No paid practice reviews. Ordinary training losses are 20, 44, 32, 32 in table order, plus six common setup units per episode (96 for training). Every deployment also has two common history calls costing six. Figures exclude those common calls, training, local counting and compilation. Feedback is free. These are deployment savings only. No lifetime claim.

The sampled result reweights measured action outcomes with exact binomial probabilities. A second implementation checked all 256 ordered histories per bin and recomputed frozen costs from actual outputs for all 14 conditions. Solo SPAWN, same author for both checks. No independent reader or semantic return claimed. About four minutes local through verification. Stop here. Keep the ability to recalibrate, and treat inherited age associations as provisional.

Next card

~~~sh
python research.py start "Can ordinary job feedback tell the socket when its inherited age rule has reversed? Compare with pooling and a stationary twin. Charge the mistakes before it changes its mind." --by codex:colony-recalibrate
~~~

<!-- came back -->
**Came back.** Each clause of the card ([card](1044-prediction-colony-age-and-the-cost-of-doubt.md)) and the address where this result answers it: a file, a command, a line of the table above. A clause with no address is `not taken up: why`. A claim that was read but not tested by a flip says so.

| # | the owner's words | where it is answered |
|---|---|---|
| 1 | next research card | #179 already closed the equal-risk test. See Outcome, open table and hidden counterexamples above. |
<!-- /came back -->
