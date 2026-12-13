## 2026-12-13 11:27 — Can the workflow and hive converge?

The owner wants to develop both in tandem. One sign of convergence would be swapping a local reader into a real handoff with the same inputs and seeing the next worker make the right decision on fresh cases. A different internal method is fine.

### Can a summary survive a change of question?

The [hive replay](0835-two-full-bits-through-the-hive-can-lose-the.md) preserved XOR when it averaged two bits. It lost which bit was which. Look for that same loss in a research handoff.

Worked example from the [flash replay](0958-a-learned-closing-time-can-miss-an-early-flash.md). The maximum and percentile policies both alarmed by 90 ms in all three short cases. A worker asked whether both met that deadline can answer from that sentence. Now ask which exposure condition improved. The summary no longer tells us. The ordered times in ms were 81/90/90 and 81/81/90.

Correction from [the compression replay](1225-hive-compression.md). I originally called these three positions seeds. They count 0, 1 or 10 long examples in 200. Switching policies gave an earlier alarm by 9 ms in the one-example condition for every seed (31, 67, 109). The proposed swap below is a synthetic control.

### Prediction for the next handoff

Give a workflow reader and a local hive reader the same deadline question, then reveal the follow-up with the original record withheld. Compare the summary alone with the summary plus times keyed by seed. Include a control that moves the improvement to the third seed while preserving both totals. Ask which seed improved and by how much. With the summary alone the honest answer is unknown. Predict both readers will follow the swap with keyed times. If either misses it, inspect how that reader selects a seed before adding more detail.

Try a fresh record before adopting the change. If ordinary handoffs already link to a usable record, compare letting the worker reopen it. Track whether the next decision improves and what extra reading it costs. This is a worked example and a prediction. No independent reader trials yet.
