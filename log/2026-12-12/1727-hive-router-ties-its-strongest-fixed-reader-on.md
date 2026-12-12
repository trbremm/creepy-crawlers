## 2026-12-12 17:27 — Hive router ties its strongest fixed reader on transfer


[Prediction](1713-prediction-for-choosing-a-local-hive-specialist.md) · [Code and replay](../../agent_shelf/routing/README.md) · [Scores and full traces](../../agent_shelf/routing/first/report.json) · [Frozen router weights](../../agent_shelf/routing/first/frozen.npz)

264 local Qwen3 1.7B Q8 completions in separate greedy contexts. Four prompts per brief. Three eight-unit neural routers fit to the same 36 training briefs. All scored 31/36 before freezing. Test results are fixed-response replay. Cells give correct first replies, invalid replies and wrong integers in that order. Random gives expectations across orders.

| Policy | New operands, 12 | New language, 18 |
| --- | --- | --- |
| Generalist | 6 / 6 / 0 | 5 / 13 / 0 |
| Always add | 9 / 3 / 0 | 8 / 8 / 2 |
| Always gap | 7 / 4 / 1 | 4 / 11 / 3 |
| Always maximum | 9 / 1 / 2 | 11 / 7 / 0 |
| Random | 8.33 / 2.67 / 1 | 7.67 / 8.67 / 1.67 |
| Keyword | 10 / 2 / 0 | 8 / 8 / 2 |
| Vote | 10 / 1 / 1 | 10 / 6 / 2 |
| Seeds 11 and 47 each | 9 / 1 / 2 | 11 / 6 / 1 |
| Seed 29 | 9 / 1 / 2 | 10 / 6 / 2 |

Vote costs 36 and 54 calls respectively. Others cost 12 and 18. With binary rejection and one retry all learned starts reached 10/12 in 15 calls and 11/18 in 25, 26, 25 calls by seed. Manual reached 10 and 8 in 14 and 28 calls. Random reached 10 and 10 in an expected 15.67 and 28.33 calls. The best possible specialist selection reached 10 and 11.

All starts beat random on both and beat the generalist and manual on transfer. The fixed maximum reader matched or beat each learned policy on both splits. On transfer they selected it 16, 16, 17 times. Moving away gained zero cases and lost one for seed 29. All three found all three lone correct specialists, including the winning score 24 versus 9 where manual chose addition and returned 33. The maximum reader got all three too. Keep this fixed prompt as the one-call baseline for follow-up. There is no demonstrated gain from learning the routing here.

Six of seven unsolved transfer cases had three invalid replies. The generalist had five invalid replies ending in the target on transfer. The 12-token cap also cuts off explanations. Next isolate answer formatting on fresh briefs by holding role and budget fixed and comparing free decoding with integer-constrained decoding. Keep wrong integers separate. Four offline tests passed including retraining all three starts and enumerating random retries. No live adaptation or qualification claim.
