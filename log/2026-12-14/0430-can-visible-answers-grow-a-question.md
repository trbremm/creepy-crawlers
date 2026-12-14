## 2026-12-14 04:30 — Can visible answers grow a question?

<!-- Lookup for this title (python lookup.py <words> for more):
  shelf  outside library: hive specialists (language model) Answer a routed question (add, distance, maximum)
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


Exploration atop d4e6229e, after L36, #399 and #401. No new model calls.
Fit the frozen XY tagged arm's visible actions in XY order only, on three
bits (goal X, value of X, value of Y). Predict Qwen supplies a selector.
Do not coerce a request into a bit if Smol asks on visible input. Try the
generated digit alone, then the promoted shelf. Count attempts, tree cost
and lowered steps. Repeat that circuit on each of two payload bits with
actions 0,1,X,Y coded 0,1,2,3. Test YX and covered cases against both the
task and recorded model. Hypothesis: the operation transfers bitwise, but
request identity is supplied externally. Giving both hidden cells code 2
should lose exactly the six Y requests. Reverse just the tags to lose all
12 requests. If blind also succeeds inspect for a leak. If blind fails,
give the downstream decoder one goal wire, selecting goal identity on
request. This decoder is handwritten. Stop at 36 cases per arm, no new
writer or learned claim. Keep this notebook separate from the release.

Observed Qwen 01010011. Two digit calls or one pick, per bit, reproduce
36/36. Tags reversed lose all 12, common loses six and decoder recovers.
Smol 01110011. Its exact formula selects X for X and X OR Y for Y. One
visible error grew into six wrong actions. Only 12/20 covered predictions
agree with Smol. Before concluding that the circuit has to copy the error,
try the closest fit under a single call from extended.json. Predict pick
uniquely wins at distance one because OR costs another call. Search all
ties. Break by flipping each of the eight Qwen bits separately. Compare the
same cost limit on digit alone. Cost is a human prior. Stop there.

Prediction failed. Four ties on Smol (204,207,202,238), corresponding to
X, not-goal-X OR X, pick, X OR Y. All eight one-bit corruptions tie on
extended. Digit alone uniquely picks X on Smol. Last question: can a
single covered question separate pick from all rivals if given the correct
answer? Predict yes because each reply carries two bits. Compare all 20
covered cases and all eight clean visible cases. Ask the same question of
the frozen Smol trace. No further fitting.

## CONSOLIDATE · Hide the irrelevant box

Run `python -m transplant.visible` on codex/visible-reader-probe. Scores
are [cases, matches to the task, matches to the frozen reader]. The two
searches reproduce the Qwen trace with 1,700 candidates visited through
depth two (digit), 325 through one (extended). The lowered programs cost
19 and 9 steps per bit. Smol takes 16,940 and 7,345 candidates, 28 and
17 steps per bit. A branch is chosen by full truth-table enumeration.
No adapter or weight was trained. Both readers use the same named inputs,
regardless of presentation order. Copying a one-bit program twice and
coding requests by source are external choices. On blind tags a decoder
that sees the goal can repair Qwen completely. It cannot repair the wrong
choice of whether a question is needed for Smol.

In the one-call comparison the same eight observations leave four
minimizers, including the selector. A clean visible correction separates
it only on the **original error** X=1 Y=0, goal Y. Both recorded orders
say 1 there. One of the four rivals (207) even turns visible bits into
requests on the high channel. No valid-action filter was applied.

There are four separating covered cases among twenty. Hide X while asking
for visible Y. The X-copy and OR rivals now propagate a spurious request.
Smol itself identifies the task selector on three of four such cases.
With Y=0 it says 0 in XY order but asks Y in YX order. With Y=1 it says
1 in both. The wrong-order effect rules out *every* order-blind exact
model of this reader. The task solution and the simulation of this reader
have different requirements. This is post hoc synthesis from recorded
actions. It is not a discovery about the models' internal circuitry.

DEFER promotion. Resume with an independently collected writer before
selecting a repair. Test a valid-action constraint against a learned
order input, separating task accuracy from trace fidelity. Stop here
because reusing the same traces to select and test would settle neither.
Local CPU only. No pending queue claim or additional model inference.
