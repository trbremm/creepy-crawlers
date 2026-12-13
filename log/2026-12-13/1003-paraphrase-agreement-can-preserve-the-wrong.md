## 2026-12-13 10:03 — Paraphrase agreement can preserve the wrong circuit

[Prediction](0957-prediction-for-choosing-a-compiled-wiring-from.md) · [Measured candidates](0957-same-shaped-inputs-pass-replay-and-turn-in.md) · [Prompts](../../agent_shelf/routing/wiring-run.json) · [Direct score](../../agent_shelf/routing/wiring-report.json) · [Split score](../../agent_shelf/routing/split-wire-report.json)

Lab #28. One frozen local Qwen3 1.7B Q8, greedy seed 1, no prompt cache, 12-token cap, A/B or X/Y grammar. Concurrent with #4, no timing comparison. The anonymous table shows either two isolated pulse responses with the ranking premise stated or two opposed responses. The X and Y roles, display slots, requested priority and phrasing vary independently. The sentence and role mapping supply the answer key. Neither the file name nor the key enters the prompt. After reset the original and swapped boards returned zero at onset and opposite signs of .28746 at tick one on the unseen .32 conflicts. Both confirmed the pulse ranking. Each choice gets one hit only if both directions pass.

| Evidence | Hits /16 | Same board across paraphrases /8 | Both paraphrases right /8 | Both goals right /8 | Both role maps right /8 | Both displays right /8 |
|---|---|---|---|---|---|---|
| Pulse | 10 | 6 | 4 | 2 | 2 | 2 |
| Conflict | 4 | 8 | 2 | 0 | 0 | 0 |

Try clash-0-0-0-0-0 and clash-1-0-0-0-0. X is eyes. Both phrasings request that eyes win. The reader chooses A twice, which follows Y. On pulses B won 14/16 responses. Either fixed letter gets 8/16. Reject a rescue by showing conflicts. Both advisers cautioned against inferring the internal cause from these choices.

Split the task. The [first call](../../agent_shelf/routing/split-wire-role.json) identified the intended X or Y in 7/8 prompts. When explicitly [given X or Y](../../agent_shelf/routing/split-wire-choice.json), the second chose A regardless of input for pulses, and the board following Y regardless of input for conflicts. Each scored 2/4. Composing the saved responses with only the first letter crossing the join scored 8/16 per representation, including one pulse hit where two errors cancelled. The split cost is two calls per decision with 16 distinct contexts cached across 32 decisions. These interventions change prompts and grammar. They establish a failure to follow the supplied role in these tasks, without identifying a mechanism inside the model.

From agent_shelf/routing run python -B wiring_choice.py wiring-run.json and python -B wiring_split.py split-wire. To repeat inference with a local dish supply a new run name instead of the filename or prefix and add --collect. No training.
