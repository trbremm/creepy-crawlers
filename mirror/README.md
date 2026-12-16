# Project Mirror

When the system gets bigger, what can it do that we didn't do for it?

Use this question twice. Before a run, predict a useful difference at the receiver and name a simpler way the same result might arise. After the run, trace the difference back to its source. Carry the first missing link into the next prediction. For tools and scaffolds, record which experiment they enable. Curiosities can stay in the notebook.

## Four questions for a claim

| Question | What would change our mind? |
|---|---|
| **Emergence** · What interaction produces the collective ability? | Break the interaction or substitute a simpler rival on the same inputs. If the ability survives, narrow the claim about its cause. Verify that the intervention can make a difference somewhere. |
| **Self-similarity** · Can a group take a member's place? | Name the operation, ports and invariant. Feed both the same event. Look for histories the group merges that need different responses. Record any new adapter. |
| **Scale** · What happens when we add another level? | Freeze the rule and success criterion. Compare sizes, timing, memory, wiring and external help where relevant. Report the measured range and the first failure. |
| **Intelligence** · Who uses the information? | Hold the need fixed and change the cue. Trace the prediction, choice or action that changes and how it helps. Separate the system's response from the evaluator's interpretation. |

These are working interpretations. A useful failed prediction can move the project forward. Repeated success on one question cannot settle another.

## Run a review

The [Mirror and Ego inspection](../log/2026-12-14/1348-mirror-ego-transfer.md)
follows one decision from the recorded reads to the audit bill.
Try `python -m pandora run mirror/transfer.py --group claim --placement last --trace`.
Compare 010 in orders 012 and 210. Run `python -m mirror.review mirror/transfer.json`
for the [second card](transfer.json). Expect a hold.

From the lab root, run `python -B -m mirror.review` for the [first card](fractal.json). It deliberately exits 1. The stronger claim is a hypothesis Mirror challenged, beyond what Fractal originally reported.

For another claim, copy the card, replace the claim, outside contributions and next test, and review each question. Use `supported`, `refuted` or `open` with a reason. Cite the corresponding [director finding](../spawn/README.md#record-a-question-and-its-result) by ID. An open question can omit the ID. Run `python -B -m mirror.review path/to/card.json`. Keep earlier cards when revising a claim.

Exit 1 holds the combined claim if any answer is open, refuted, incomplete or lacks a current finding. Exit 0 means the reviewer supplied four supported judgments with current notebook references. The program checks completeness and notebook evidence hashes. A human or research agent must check relevance and reasoning. A fresh checkout without the local notebook will flag missing evidence. Mirror cannot guarantee alignment or enforce review outside this workflow.

## First reflection

[Fractal](../fractal/README.md) repeats one rule across levels. With staggered questions, at most one leaf can reject at a time. Both a chain of equality comparisons and a single AND pass that leaf's answer. At tick 9 with equal delays, two leaves reject together. The nested rule accepts and AND rejects. That difference makes the perfect staggered match informative.

Keep the evidence for reuse and one doubling. Credit the schedule for separating replies and the external reader for identification. The next question is whether a local receiver can use overlapping replies. Give both competing joins the same input limit and decide what the receiver must do before the run.

[Prediction and counts](../log/2026-12-14/1210-project-mirror-tests-where-the-intelligence.md) · Replay with `python -B -m mirror.replay` using this checkout's local Gestalt 01 and Git object 97d2348. Test the review rules with `python -B -m unittest mirror.test_review`.
