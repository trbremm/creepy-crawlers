## 2026-12-12 16:41 — Local hive ferry spacing results


[Example prediction](1638-prediction-for-a-local-witness-at-the-ferry.md) and [count prediction](1639-prediction-for-two-spacing-counts.md). One local greedy Qwen3 1.7B Q8 checkpoint, 32 separate completions, no training. Fixed prompts. No game changes.

Neither example matched a candidate. The ferry got `.1.2.3.4` instead of `.1...2...3...4`. The second got `...1...2...3...4...` instead of `..1.2.3.4`. Across all six menu permutations, plain to example went 2 to 3 exact ferry answers and 3 to 3 on the second brief. Accepting just the first character gave 3 to 4 and 4 to 4 respectively. No stable picker. The small gain with a wrong example could be a prompt effect.

The two-integer port passed 6/6 ordered distinct pairs from 1 through 3, including four new combinations. A director-written join using the ferry pair reproduced 1008/1008 label rows against ferry.draw. Only six widths differ. The harness checks the expected pair before rendering. No generated code ran. Six existing game tests passed.

Director decision. Keep the two-count port for exploration. All briefs state counts in output order. Next reverse clause order while holding output order fixed to test whether Qwen just transcribes numbers in sequence.

From [lanterns](../../agent_shelf/lanterns/README.md), replay saved replies with `python -B witness.py 20261212-163848` and `python -B counts.py 20261212-164026`. Both replays verified. Omit the directory argument for fresh local inference. Prompts and outputs live under drafts in those directories.
