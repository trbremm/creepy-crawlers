## 2026-12-13 07:52 — BOLT first rebound timing and phase across fresh starts

Parent reproduced 9/5 wins on raw/approval, 10/6 on synchronized steering, zero strict true losses, four/two distinct slick starts, 16 inappropriate early brakes costing 12.437 mm, no approved interventions on these positive-tail cases. That timing result was confined to those fixtures.

Challenge. Can the first rebound recover useful time without acting on a rejected peak? Fresh 30 starts across seeds 1-3 and both available floors. Independent simulation world per start. Seeded angle, gap from 45/48/49 and odometry phase. Eleven histories each. Native pilot memory receives the same delayed decision at +40 ms in every experimental arm. The fast arm requests a brake at +20 ms if the first signed projection passes -.10, else requests at +40 ms on approval. Add 20 ms dispatch for commands at +40 or +60. Raw commands begin at +20. Every override lasts five ticks. Repeat steering restarts at +160 ms across the compared arms. A matched zero replaces each brake on the same eligibility and command interval. Stock uses the original unmodified pilot without those locks. Ordinary below means delay and synchronized locks, no override.

The local voter sees synthetic 20 ms packets and ideal heading alignment. A missing tail sample abstains individually. The pilot itself keeps all packets. A failed gate with only one available sample provides insufficient evidence even though the runner's generic status field says veto. The separate motion estimate uses only rounded synthetic position and heading, capture every 100 ms and delivery 20 ms later. The raw onset freezes signed progress. Rechecking all five capture phases on each start changed no command or eligibility, despite latest samples aged 20-100 ms. Identical command schedules reuse one live trajectory after prefix checks. This tests motion sample age only. Local pulse capture is not demonstrated on a 100 ms host.

| Correct out of 30 | Stock | Ordinary | Raw | First pass | Full approval | First pass dispatch +40 / +60 ms |
|---|---:|---:|---:|---:|---:|---:|
| Canonical |23|20|27|26|25|20 / 0|
| Delayed |23|20|27|25|25|1 / 19|
| Canonical missing first |23|0|0|0|0|0 / 0|
| Canonical missing second |23|20|27|26|25|20 / 0|
| Delayed missing first |23|20|27|25|25|0 / 20|
| Delayed missing second |23|1|1|1|1|1 / 0|
| Positive distractor |7|30|30|30|30|0 / 0|
| Matching biphasic interference |7|10|3|4|5|20 / 0|
| Short, expired, single individually |30|30|30|30|30|0 / 0|

All matched zeros scored as ordinary in these rows. On canonical repeats 30 approved locally, 20 met motion eligibility. No short repeat met it even though all approved. In 160 raw interventions the second signed reading changed in 120 with no admission flips. In the first world the value fell from .124 to .035. The raw arm changes its own sensory evidence. First pass and full each issued 101 commands, with no change to readings by the approval deadline.

On canonical repeats fast gained six against matched zero, three against stock and one against full approval, losing none. That extra case was slick world 368375, seed 3, gap 45, moving the endpoint from +3.211 to -1.832 mm. Its matching interference reversed the benefit. The ordinary pilot already scored 15/15 nominal and only 5/15 slick, with all ten failures motion eligible. No nominal opportunity existed. Across 330 fixtures fast gained 22 and lost six against ordinary (six underlying starts on either side), gained two and lost one against full approval (one start), gained 33 and lost 48 against stock (26 starts on each side). Tally depends on case mix, especially repeated masks.

Verdict. First-pass timing recovered one of two extra canonical raw successes over approval. There is no evidence for a general advantage here. The decisive packet dominates timing. Next compare a predeclared unknown-tail fallback against stock and full approval when only the validator misses a sample. Can native onset preserve genuine repeats without admitting equally incomplete interference? Verify loss metadata is available before use. Separate a missing packet from a received packet without rebound. No deployment.

Reproduce with node volumes/bolt_pascal/first_pass.cjs NEW.json and node volumes/bolt_pascal/check_first_pass.cjs on preserved results/first_pass.json. The latter reconstructs all five motion estimates per start, approval and dispatch times, matched steering restart and paired outcomes. Simulation only.
