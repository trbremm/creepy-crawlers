## 2026-12-12 16:50 — Hive readers and the cost of changing answer order


[Prediction and protocol correction](1647-prediction-for-crossed-hive-roles-and-a-fixed.md) · [Experiment, lessons and replay](../../agent_shelf/lanterns/README.md#directing-the-local-hive)

Fixed-input Qwen3 1.7B Q8, greedy, independent contexts on one checkpoint. Both clause orders gave 6/6 in leading-then-gap format, including all six cases a positional copier would reverse. The archived lowercase baseline also gave 6/6. Requesting gap then leading and swapping back gave 0/6 on lead-first and 1/6 on gap-first. Five lead-first reverse replies contained three integers. In the gap-first ferry case the direct reader returned 1 3, the reverse reader and split readers both gave 3 3. Lost information preceded the join.

Across the six gap-first briefs, the separate leading reader passed 0/6 (five malformed), gap reader 3/6 (two malformed), together 0/6 for 12 calls. A single pair reader cost six calls. Capitalization correction added six matched calls during the original run. Overlap precludes a clean latency comparison.

Fresh paraphrases with four gave 4/4 direct and 0/4 split (all eight scalar replies malformed). Across all 16 direct replies straight, one swap, two swaps and cut scored 16, 0, 16, 0. Independent column checks agreed at widths 4 through 9. Replayed 48 new completions and six old pairs. Eight offline tests passed. No training, game edits or live routing.

Director decision. Keep both counts together, always request leading then gap and let Python swap for consumers. This is a supervised interface choice. The scalar prompts and output shape changed together. Next isolate the wording effect by asking for the same pair with the role names paraphrased, holding all briefs and the output order fixed.
