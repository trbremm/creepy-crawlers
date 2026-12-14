# Ouroboros III · What does one more comparison buy?

Serve docs from the repository root with `python -m http.server 8743 --bind 127.0.0.1 --directory docs`. Open the [energy dial](http://127.0.0.1:8743/ouroboros/dial.html) and the [comparison lab](http://127.0.0.1:8743/ouroboros/lab.html#profiles). Modules require HTTP.

Step once. With immediate corrections and a reading price of 700, the decision costs one lookup. Waiting spends 65 in total and misses one job. Increase the penalty to 2,000 and retry. The creature checks column 1, buys place 0, spends 786 and gets all three right.

## From experience to action

1. [School](energy_school.mjs) uses the [original predictor](../docs/ouroboros/panel.js). Each training encounter reveals only one action's balance. Other arms are independent controls. In each of 12 splits per clock, 1,024 random encounters draw from 60 pairs. Compare 120 held-out orientations at two prices. The 100 cycles repeat frozen decisions. They model a lifetime, not fresh evidence.
2. The inherited mirror supplies binary functions. Search eight functions up to complement and 15 subsets of aligned columns plus a constant. Group by count, minimize within-action squared residuals. Every run chose disagreement on columns 1–3. The researcher supplies counting, price adjustment, schedules and the fit criterion. Lifetime margins over the best constant strategy have medians +2,704,785 batch and +174,148 immediate. The simpler learner using price and clock alone beats detailed search in all runs after training costs.
3. [Checkpoint](../docs/ouroboros/dial-data.js) fixes seed 1. In addition to its learned predicate and columns, retain count, balance before fines and reading price, and mistake count per clock, count bin and action. Those 48 numbers permit linear repricing. The teacher provides the original mistake counts for this step. The dial has no training log or evaluator access.
4. [Dial](../docs/ouroboros/dial.js) builds 30 rules on page load with learner.grow. Its state pins carry two comparisons and its input pin carries the third. Lazy getters and learner.read charge only visited columns. Keep enough allowance for a full decision. A handwritten shortcut pools positive bins only with immediate feedback. This choice followed an exploratory failure at the 2,000 penalty where 38 of 62 passive samples in one bin missed. Pooling lost on all 12 batch splits. A changed clock or a nonlinear penalty needs fresh evidence.
5. The same panel.predict settles each action. Profiles gate work. The lab compares runtime with evaluating all three columns under the same policy. The 1,000 penalty preserves the old decisions. Deep saves 8,208 batch and 14,800 immediate across 1,200 rounds each. A deployed model can save work even when its discovery never repays the investment. These are simulated units. Compilation, development and display are outside the dial's allowance.

## Checks

Run `node ouroboros/train_energy.mjs` to verify the complete original learning replay digest and the generated checkpoint. Use `--json` for all 24 records and `--save` to rebuild the checkpoint. Run `node ouroboros/check_energy.mjs` to check the original sweep totals, compare each action to full evaluation and exercise integer caps. Run `python ouroboros/energy_browser.py http://127.0.0.1:8743/ouroboros/` with Chrome and Playwright. Earlier checks are in browser.py and metabolism_browser.py.

The ledger covers deployment across all pairs, including training pairs. The results are exploratory. Before promoting a replacement, test independently chosen prices and recipients and account for transferring the checkpoint.

## What can a child afford?

Run `node ouroboros/inherit_energy.mjs` to fit fresh returns using the parent's comparison and three addresses. Run `node ouroboros/lazy_energy.mjs` to let a compiled tree stop reading as soon as the purchase is settled. The batch family's ninth child covers a new full search. It finds the same rule again. The immediate family never covers one.

Try `node moving_jobs/replay.mjs` and compare rows 0 and 1 for the inherited and triples arms. The first leaves the feature wires in place. The second swaps 0 and 1, leaving the prediction jobs untouched. Keeping the old addresses pays in the first case and loses in the second. The cheaper search tests four triples and hands the winner to another child. An external experimenter still chooses when to search. See the [transfer test](../log/2026-12-14/1213-moving-job-addresses.md) and [shared school](../log/2026-12-14/1217-replaying-an-address-search-through-one-energy.md).

## Should the child spend?

Run `node spend_gate/replay.mjs` for the missed move at seed 38. Compare `node receipt_witness/replay.mjs` and `node receipt_witness/term.mjs`. The latter reads one group's existing statistics instead of scanning the receipts again. It reports whether two passive returns differ where all three inherited comparisons agreed. A contradiction triggers three more fits. In this noiseless game it pays on average when one view in four has intact wiring. Changing one recorded return can fake that evidence. [Result and costs](../log/2026-12-14/1234-can-the-fit-itself-report-a-contradiction.md).

In [the comparison lab](http://127.0.0.1:8743/ouroboros/lab.html#family), compare child eight and nine with a full search. Then exchange the first two wires and try the smaller fit. The browser uses fixed evidence for this comparison. Run `node ouroboros/family_lab.mjs` to check the record or add `--save` to regenerate it.
