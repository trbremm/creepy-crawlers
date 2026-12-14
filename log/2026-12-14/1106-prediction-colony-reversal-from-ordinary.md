## 2026-12-14 11:06 — Prediction Colony reversal from ordinary feedback

Owner: `RESEARCH: Can ordinary job feedback tell the socket when its inherited age rule has reversed? Compare with pooling and a stationary twin. Charge the mistakes before it changes its mind.` Signed codex:colony-recalibrate.

<!-- card -->
| # | kind | the owner's words |
|---|---|---|
| 1 | need | Can ordinary job feedback tell the socket when its inherited age rule has reversed? |
| 2 | need | Compare with pooling and a stationary twin |
| 3 | need | Charge the mistakes before it changes its mind |
<!-- /card -->

**Reading.** NEXT continues the open card in the 1044 handoff. Can the socket revise the age address using only the ordinary forecast miss? Alternative reading asks it to learn a new hazard model. First test the smaller address change.

**Before testing, 11:06.** The 1044 exchange lost 5.25 per encounter. L70 (lookup.py change alarm) warns that repeated surprises can be one event. Reuse colony/method.py delayed cells. Compare a frozen gate, pooled balanced prior, immediate inversion after a miss, two consecutive missed encounters, and counting both misses on a delayed pair as independent evidence. One unchanged history followed by two failed jobs on the same wire should fool the last rule.

First reproduce a frozen miss on a young changed twin. Then hold the first eight encounters fixed in distribution and exchange only the age frequencies for the last eight, versus a stationary twin. Ages alternate, feedback clocks separate. Each fresh provider starts as 10. Probability of becoming 00 is 1/8 young and 7/8 old, independent between encounters. One permitted three-unit review, four per wrong forecast. Expect the two-encounter rule to beat pooled and frozen over 16 on reversal, incur fewer stationary false alarms than immediate inversion, and pay for a delay after reversal. Reject each claim on a tie or loss. Stop after exact short histories and a verified consumer trace. Solo local work. No delegation.

## One provider, two wrong jobs, one observation

[Replay and weighted enumeration](../../colony_drift/recalibrate.py) · [Receiver](../../colony_drift/recalibrate.cjs) · [Saved traces](../../colony_drift/recalibrate.json)

Run python -m colony_drift.recalibrate in the run-colony-risk checkout. See witness. In a stationary world a rare young change gives forecasts 11 and outcomes 00. Both jobs fail. Counting them twice flips the address and loses eight more on the next, quite ordinary old change. Counting the encounter once gives state 01, then a correct prediction clears the pending mark. Same two providers, total losses 16 and 8.

The original 1/7 gate forecasts from age and the pooled 4/4 gate ignores it. Both come from risk.json. The two delayed cells in board (25 steps) keep a swap bit and a pending mark. The host routes age XOR swap to the old gate. A match clears the mark. A second consecutive miss consumes the mark and toggles swap. No clock announces a reversal. The host supplies encounter boundaries and the possibility that the only two regimes are exact reversals. The threshold is handwritten. A replacement should learn the grouping or alarm from feedback and survive correlated misses. No learned detector claim.

Expected total over 16 encounters including every wrong job and review. Common setup costs another 96 for each row and policy. Compiler and local scans unpriced. Both clocks return ordinary feedback before the next provider. The pooled gate waits with prompt feedback and buys 16 reviews when delayed. Other policies buy none.

| World and feedback | Frozen | Pooled | One miss | Count duplicate jobs | Two encounters |
|---|---:|---:|---:|---:|---:|
| Stable, prompt | 8 | 32 | 13.625 | 9.311 | 9.311 |
| Stable, delayed | 16 | 48 | 27.250 | 27.250 | 18.623 |
| Reversed, prompt | 32 | 32 | 15.875 | 15.570 | 15.570 |
| Reversed, delayed | 64 | 48 | 31.750 | 31.750 | 31.140 |

In reversed2.encounters, the mean loss after the change through the first swap is 15.707, including the triggering misses, zero if already swapped and capped at the horizon. Prompt costs 7.854. After encounter 10 the reversed address is active in 78.29% of histories and after 16 in 96.69%. The stationary twin ever flips in 19.26% against 88.19% for immediate. At the end 3.31% are still wrong about the regime. An unchanged mapping makes frozen best. No history proves a change.

This is a finite closed feedback calculation using fresh sessions for each transition and the actual OR consumer. The new state selects the next forecast, never the distribution of providers. A separate summation over all 65,536 ordered histories per condition agrees on cost and ever switching for the two-encounter rule. A mistaken frozen-control assertion initially expected 48 prompt units after reversal. Correct accounting is four times (one expected early miss plus seven late misses), or 32. No policy changed. Solo NEXT, same author for both checks, no independent reader. About two minutes from prediction through replay.

Keep one vote per independent observation. The next question is whether a creature can recognize shared evidence when two different provider names hide the same source.

~~~sh
python research.py start "Can the socket tell when two different providers share the same source of error? Keep the marginal error rates fixed and compare with independent twins." --by codex:colony-shared
~~~

<!-- came back -->
**Came back.** Each clause of the card ([card](1106-prediction-colony-reversal-from-ordinary.md)) and the address where this result answers it: a file, a command, a line of the table above. A clause with no address is `not taken up: why`. A claim that was read but not tested by a flip says so.

| # | the owner's words | where it is answered |
|---|---|---|
| 1 | Can ordinary job feedback tell the socket when its inherited age rule has reversed? | recalibrate.json board and reversed2.encounters.swappedAfter |
| 2 | Compare with pooling and a stationary twin | Expected total table and stable2 false turns |
| 3 | Charge the mistakes before it changes its mind | reversed2.encounters.untilFirstSwap and witness |
<!-- /came back -->
