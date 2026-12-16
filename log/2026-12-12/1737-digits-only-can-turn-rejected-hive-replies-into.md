## 2026-12-12 17:37 — Digits only can turn rejected hive replies into wrong numbers


[Primary prediction](1730-prediction-for-an-integer-channel-in-the-local.md) · [Secondary prediction](1731-prediction-for-reading-a-completed-equation-at.md) · [Replay](../../agent_shelf/routing/README.md#do-digits-alone-make-the-channel-reliable) · [All comparisons](../../agent_shelf/routing/integer1/channel-report.json)

124 new local calls, one Qwen3 1.7B Q8 checkpoint. 96 paired calls on 12 fresh briefs, then 28 constrained calls on seven earlier selected failures against saved replies. Same prompts, greedy decoding and 12-token cap. All 76 constrained replies ended voluntarily. Replayed frozen networks from the first study. No adaptation.

Fresh first hits out of 12, free then digits. Parentheses give invalid and wrong counts.

| Policy | Free | Digits |
| --- | --- | --- |
| Maximum reader | 6 (5,1) | 7 (0,5) |
| Add | 5 (7,0) | 6 (0,6) |
| Gap | 3 (8,1) | 4 (0,8) |
| Generalist | 2 (9,1) | 4 (0,8) |
| Keyword | 4 (7,1) | 5 (0,7) |
| Vote | 7 (4,1) | 5 (0,7) |
| Seed 11 | 6 (5,1) | 7 (0,5) |
| Seed 29 | 7 (4,1) | 8 (0,4) |
| Seed 47 | 5 (5,2) | 6 (0,6) |
| Uniform expectation | 4.67 (6.67,0.67) | 5.67 (0,6.33) |

Voting uses 36 calls, other first passes 12 each. With one retry after binary rejection seeds 11, 29, 47 all reached the available ceiling of 7 then 8 with 18/17/19 then 17/16/18 calls. No consistent win over the maximum reader. On the selected old failures the maximum reader rescued three gap questions out of seven. No other specialist added another case.

The primary prediction of higher accuracy held but the adoption condition failed. Across four readers, 16 correct stayed correct, three wrong remained wrong, 29 invalid became five correct and 24 wrong. Six wrong digit strings matched the operands concatenated in either order (noticed after seeing replies). The maximum reader changed 14 + 32 = 46 into 1432. This observation does not establish a mechanism.

The separate equation readout on nine non-jar briefs added four correct specialist replies and one wrong, plus one correct generalist reply. The gap reader wrote 23 - 8 = 15 for a total of 31. Arithmetic validation alone would accept that mistake. Keep rejections visible. Next isolate operation selection from calculation by requesting a role choice and handing the numbers to deterministic arithmetic, with the original wording and a keyword control. Use fresh cases before making a replacement claim.

channel.py and score_channel.py collect and replay. collect.py and director.py now accept alternate cases and saved rows. All seven offline tests passed including the original router checks.
