## 2026-12-13 09:29 — Explicit hive definitions lose the winning margin to addition

[Prediction](0910-prediction-for-three-way-hive-menus.md) · [Raw prompts](../../agent_shelf/routing/triples1.json) · [Per-question gains and losses](../../agent_shelf/routing/triples-report.json)

Lab #4. Both advisers predicted a gain without sacrificing sums. One frozen local Qwen3 1.7B Q8 matched the setup SHA256. Greedy seed 1, 12-token limit, no prompt caching. Fixed ADD, GAP, MAX grammar, operand extraction and arithmetic. Four fresh scorelines (38/14, 35/17, 41/17, 38/19) share a sum, gap or maximum with the first. Both orientations of one flag story, three questions per assignment, six menu orders, two definition sets. The 288 calls are repeated conditions on one model.

| Menu | Original complete triples /8 | Explicit complete triples /8 |
|---|---|---|
| AGM | 8 | 0 |
| AMG | 8 | 8 |
| GAM | 8 | 8 |
| GMA | 8 | 0 |
| MAG | 1 | 8 |
| MGA | 0 | 8 |

Original 129/144, explicit 120/144. Sums 48/48 in both. Margins 48 to 40 and winning counts 33 to 32. No invalid response, no question consistently wrong across all six orders, no complete triple robust across all orders. MAG and MGA recovered 7 and 8 counts. AGM lost all 8 counts. GMA lost all 8 margins and 8 counts. Original MAG's one correct count was Kit 17 versus Pat 41. The frozen word routers (11,29,47) each scored 16/24, choosing GAP on every winning count. Original GMA, chosen from earlier development, tied both plurality votes at 24/24 for one call per question versus six.

Try 0-0-GAP-3 and 0-0-GAP-9 in the raw file. Kit 38 versus Pat 14, margin 24. With GAP then MAX then ADD, rewriting definitions alone changes GAP into ADD, giving 52. Explicit GMA sent ADD on 23/24 queries. Its exception was the 19 versus 38 margin sent to MAX. The change in definitions also changes prompt length. Reject the replacement and leave the capability open. The project adviser suggests freezing ADD and crossing the two remaining definitions independently on this failure with sides reversed and sums included. The blind adviser recommends challenging GMA versus voting on fresh numbers before treating them as interchangeable.

From agent_shelf/routing use python -B triples.py triples1.json for replay or python -B triples.py newflags --collect --pack for a new run. Thirteen offline tests passed with python -B -m unittest test_channel test_director test_intent test_triples. The repository checks now include the menu test and the history, edit and tape replays.
