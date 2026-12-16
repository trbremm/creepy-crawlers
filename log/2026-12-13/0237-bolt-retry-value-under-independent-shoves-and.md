## 2026-12-13 02:37 — BOLT retry value under independent shoves and delivery

Parent audit confirmed 376/8/268 prompt, delayed and interfering rebound admissions per 480 phase cases plus 77/51/53 of 82 delivery classifications and one missed rescue per shove condition. Verdict. Those shoves depended on hidden delivery. Treat prior numbers as adversarial stress only.

Challenge. Does signed progress help choose an action when both shove directions occur independently of delivery? At 100 ms, progress p is the last 100 ms x displacement in millimetres signed along initial motion. Change subtracts the preceding signed displacement. Progress retries at p >= 6. Change also requires delta >= -2. Frozen acceleration retries at signed body acceleration <= .02214105627 g. Current motion sign determines the actual opposing 50-unit hold. Same initial eligibility and five 20 ms steps per hold as before. Steering and original knock cue retain privileged 20 ms inputs.

Each fresh eligible start saw no push and either x sign for one or five updates, crossed with a drop or lost receipt after delivery. A push adds .035 g equivalent velocity per step to rim and body. No labels enter decisions. We assert identical pre-action packet histories between zero and half continuations. Score original starting-line retreat at second tap +80. Trials share conditions. Counts describe an experimental grid, not incidence.

34 of 60 starts eligible, 17 each for seeds 1 and 3 and none from seed 2. In 340 conditional branches:

| Rule | Retreats | Rescued | Lost vs zero | Wrong-way ticks | Retries | Extra squared effort per wheel |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Never | 281 | 0 | 0 | 0 | 0 | 0 |
| Always | 300 | 19 | 0 | 21 | 340 | 4250000 |
| Acceleration | 298 | 17 | 0 | 0 | 161 | 2012500 |
| Progress | 300 | 19 | 0 | 21 | 337 | 4212500 |
| Progress and change | 299 | 18 | 0 | 0 | 278 | 3475000 |

All rescues after drops. All wrong ticks after delivery. With retry interpreted as a guess of drop, acceleration classified 279/340 and progress with change 210/340. Action and diagnosis diverge. Adding change reduced wrong ticks and effort vs always but lost one return vs acceleration and gained two others. A replacement fails the preservation and effort requirements. Example 139158 drop with sustained negative push, p 8 and delta -3. Acceleration recovered +3.56 to -4.90 mm. Change declined.

Exploratory disagreement table. Both retry on 153 branches with 16 rescues. Acceleration alone on 8 with one. Change alone on 125 with two. Both decline on 54 containing all 21 wrong-way ticks. Freeze either permitting a retry and check separately.

Run node volumes/bolt_pascal/crossed.cjs NEW.json and node volumes/bolt_pascal/check_crossed.cjs NEW_REPORT.json. The checker reads preserved results/crossed.json and verifies every pre-push packet prefix, balanced grid, choices from sampled positions, direction and effort. Saved results/crossed_check.json includes channel, width and sign breakdowns.
