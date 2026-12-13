## 2026-12-13 09:47 — Changing only MAX can break a real sum in both orders

[Prediction](0943-prediction-for-crossing-gap-and-max-with-add.md) · [Raw prompts](../../agent_shelf/routing/fixed-diagnostic.json) · [Scores](../../agent_shelf/routing/fixed-diagnostic-report.json)

Lab #4 diagnostic. Freeze "ADD for the sum" and independently choose the original or explicit GAP and MAX definitions from triples.py. Reuse 38 and 14 flags in both directions. Each row covers two orders, two orientations and three questions. This is the selected case, excluded from the fresh decision.

| Explicit definitions | Sum /4 | Margin /4 | Winning count /4 | Complete triples /4 |
|---|---|---|---|---|
| Neither | 4 | 4 | 4 | 4 |
| GAP | 4 | 4 | 3 | 3 |
| MAX | 0 | 4 | 4 | 0 |
| Both | 4 | 4 | 4 | 4 |

For Kit 38 and Pat 14, replay 0-0-ADD-1, -5 and -7. The question asks how many flags they captured altogether. At GMA the reply goes ADD, GAP, ADD. That sends 52, 24, 52 to the arithmetic consumer. Changing MAX alone lost all four sums to GAP. Making GAP explicit restored all four. Making only GAP explicit lost one count to ADD at GAM on 38/14, restored by also changing MAX. Correct margins throughout rule out consistent final-label capture. The blind adviser's predicted margin gain had no room here.

All twelve original labels matched the archive. Separately, compare both explicit definitions at GMA with the [archived long ADD](../../agent_shelf/routing/triples1.json). Returning to the original ADD wording recovered all four nonsums. The project prediction held and my prediction failed. Length and content change together, so no mechanism is isolated. The advisers agree that a change to one definition can affect a different answer. For transfer the blind adviser expects both edits to beat MAX alone on sums in each new story with no margin tradeoff. The project adviser predicts a sum advantage in GAM and GMA pooled but at least one all-order failure. A tie rejects the corresponding advantage. The fresh collection had begun before those follow-up predictions. The decision rule and stories were fixed before any fresh calls.

One local Qwen3 1.7B Q8 GGUF matching the dish SHA256, 48 greedy calls, seed 1, no prompt cache, 12-token limit, same grammar. Repeated conditions on one model. From agent_shelf/routing run python -B fixed_add.py diagnostic fixed-diagnostic.json for offline replay. To collect with the local dish use python -B fixed_add.py diagnostic another-run --collect. Fifteen routing tests passed including test_fixed_add.
