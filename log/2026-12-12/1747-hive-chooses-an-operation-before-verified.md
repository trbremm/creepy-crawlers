## 2026-12-12 17:47 — Hive chooses an operation before verified arithmetic


[Prediction](1742-prediction-for-choosing-operations-before.md) · [Code and reproduction](../../agent_shelf/routing/README.md#choose-the-operation-before-doing-arithmetic) · [All replies and scores](../../agent_shelf/routing/intent2/report.json) · [New frozen networks](../../agent_shelf/routing/intent2/dispatch.npz)

48 scored greedy Qwen3 1.7B Q8 completions on 12 fixed questions in four groups, each sharing a pair of numbers. The excluded intent1 pilot saved ten replies before interruption. The first collector applied grammar by question index instead of reader index. Corrected the collector and repeated all calls using identical frozen weights. The replay now checks each decoder setting and prompt. The offline test rejects the pilot. Eleven tests passed, including earlier routing and channel checks.

Strict correct answers of 12. Generalist 1 (11 invalid), fixed maximum reader 4 (8 invalid). A reply such as 8 + 19 = 27 followed by 27 failed the one-integer interface. These scores are about usable output at 12 tokens, not underlying arithmetic competence. The remaining routes used a handwritten extractor for two unsigned integers and Python arithmetic. Verified 7803 operation results for all ordered pairs 0 through 50. Operation and answer hits coincided throughout.

Keyword 8, original success predictors repurposed by role 4/5/5, operation classifiers 9/9/9 after 36/36 training hits each (seeds 11, 29, 47). These routes need no Qwen calls. Qwen label then lookup scored 11 in ADD-first and 12 in MAX-first order. One call per brief per arm. All three learned identity joins preserved every label in both orders. No advantage over lookup. These small networks trained on the three legal labels only.

The primary prediction passed. The stricter menu agreement condition failed at 11/12. Red collected 27 tokens and Blue collected 11 tokens. How many did the winner lead by? The original order chose MAX (27), the reversed order GAP (16). Both chose MAX for the winner's own count. Keep direct lookup for exploration. Next test winner count versus margin in fresh scenes across all six menu permutations, with grammar order fixed. Preserve disagreements. No claim about general language, live control or replacement readiness.
