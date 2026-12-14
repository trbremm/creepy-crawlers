## 2026-12-14 11:13 — Research card: Can the listener estimate whether to buy seed

Investigator proposal: `RESEARCH: Can the listener estimate whether to buy seed 1 from past door outcomes without a supplied door prior?` Signed codex:babel-odds.

<!-- card -->
| # | kind | the owner's words |
|---|---|---|
| 1 | need | Can the listener estimate whether to buy seed 1 from past door outcomes without a supplied door prior? |
<!-- /card -->


This is the integrator's follow-up to the investigator proposal in [1107](1107-next-card-babel-learns-the-door-odds.md). One worker made the judgments here. There is no independent reader.

Can five past labels replace the odds fed to the existing planner on the next independent door? Changing the sender population instead would require a sender history. Keep that rival open.

- The 1107 card predicts stale odds will fund useless questions after a return to fair doors.
- The shelf search for estimate prior odds found no direct match. Reuse Babel's compiled mirror and constant sender plus Ouroboros authorization through babel_price.study. A fixed mirror could win even without estimation because sampling noise changes the chosen decoder.
- Alternatively sampling affects only whether to ask. Hold the odds used to choose each decoder correct and flip only the purchase signal. This diagnostic receives privileged information.

**Frozen comparison.** Use the last five labeled doors once, in order, as the empirical distribution. First force history 00111 on a fair future. Expect that buying costs one more per decision than waiting. Record the first paid failure and stop tuning. Enumerate the predeclared comparison in one pass over all 32 histories under independent Bernoulli draws with probability of 1 equal to 1/2 or 3/5. Cross with independent next doors at either probability and at 2/5 for reversal. Pay one to ask seed 1 and twenty per miss. Keep the two senders equally likely, with seed 0 already seen. Compare fixed mirror, wait, always ask, oracle, empirical and the purchase-only diagnostic. Predict empirical improves on fixed mirror under stationary skew and overbuys after a return to fair. If even stationary skew loses, isolate decoder error before changing memory length. Report label reads separately from the price ledger.

Started 11:13 CET, 15 minutes maximum including isolation begun at 11:12.

### Result

Use `python -m babel_odds.study` at this entry's commit with Node 22+ from the project root. Compare [results](../../babel_odds/results.json) including `00111_fair_20`, `policy_by_ones`, `loss_by_ones` and `6_to_4`. Base 3b5d91c9a9b09fc523fa36b950a1e29b436be943. The first control 00111 spent 20 and still missed five of twenty weighted cases on fair doors, just as waiting did. With the same history at 3/5 the paid loss is 100 against 120 for waiting.

Expected loss per independent next decision. Wait and Ask force the empirical decoders to use the named action. Buy only supplies the correct decoders but estimates when to buy. Oracle gets the test odds for both decisions. Lower is better.

| History to test P(1) | Mirror | Wait | Ask | Oracle | Buy only | Empirical |
|---|---:|---:|---:|---:|---:|---:|
| .5 to .5 |5|6.09375|6.15625|5|5.46875|5.78125|
| .6 to .6 |6|6.73536|5.69632|5|5.3952|5.61216|
| .6 to .5 |5|6.736|6.0512|5|5.6048|6.0448|
| .6 to .4 |4|6.73664|6.40608|4|4.6048|6.47744|

The empirical listener buys for three or four ones only. Under a .6 history it buys .6048 of the time. With stationary doors the miss rate is .250368. After reversal it is .293632. The loss above oracle after reversal divides into .6048 for purchases with the right decoder and 1.87264 for replacing those decoders while keeping the purchases. Three or four ones now cost 7 instead of 4 because probing still leaves a constant sender whose answer cannot locate the door. Five ones cost 12 without any purchase. The planner fits a constant-one decoder. An all-zero history also hurts because ties on unseen inputs follow the existing lexicographic default. An empty purchasing ledger can hide a costly inference.

This isolated enumeration crosses 32 histories with two equally likely senders and two held-out door values. Ten positions encode weights, with no independent replication. History mass is p^k (1-p)^(5-k) per sequence with k ones. Reordering the history leaves each plan unchanged. No tuning or training. Five labeled bits are supplied externally per empirical plan. The four baseline decoder candidates use 40 sender-door evaluations and the two post-query branches together use 40 more. Training labels, processing and storage have no tariff. An extra .38784 units per decision for estimation would erase the stationary gain over mirror. Babel supplies compiled tables. Ouroboros authorizes via its gate. Python supplies the two-model family, equal sender weights, frequency estimate by sample repetition, search, decoder ties, fee, valuation and judge. There is no new genome or claim about a live body.

One CPU-light enumeration and replay in roughly four minutes including workspace setup. Stop here. The expected stale purchase appeared, but checking decoders too found the larger loss. Before extending the window, try preserving both decoder choices through a later hint.

<!-- came back -->
**Came back.** Each clause of the card ([card](1113-research-card-can-the-listener-estimate-whether.md)) and the address where this result answers it: a file, a command, a line of the table above. A clause with no address is `not taken up: why`. A claim that was read but not tested by a flip says so.

| # | the owner's words | where it is answered |
|---|---|---|
| 1 | Can the listener estimate whether to buy seed 1 from past door outcomes without a supplied door prior? | Result table, Empirical vs Mirror and Buy only, plus loss_by_ones |
<!-- /came back -->
