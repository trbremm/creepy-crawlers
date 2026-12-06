# Two arms: blind, claim rule, mutual imagination, central brain. Predictions written before building (2026-12-05 13:40)

Setup:
- Redesigned muscles, 8 segments, hand-written arm brain.
- Bases at x = ±0.6 m; one mouth between them at (0, 1.5).
- The arms collide with each other (not with themselves).
- Streaming balls at 0.3 m/s, up to 3 at once.
- 30 games of 60 s per condition.
- Score = eaten − 2 × knocked away; also logged: clashes (time the arms touch each other).

Conditions:
- **one:** a single arm at x = 0 (same stream, mouth at (0.75, 1.45) as in the toy). The two-arm conditions use the new layout, so "one" is a reference, not a strict control.
- **blind:** each arm takes the nearest ball in its own reach, even if the other arm is after it.
- **claim:** each free arm takes the nearest ball the other arm isn't after.
- **imagine:** every 0.5 s each free arm tries its options in a copy of the physics for 1 s: each ball in reach, or wait. The other arm is played by its current goal, and the arm picks the best predicted outcome. Rollout score = 3 × eaten − 2 × knocked away − clashes + progress (tip nearer its ball, a held ball nearer the mouth) + 1 per catch.
- **central:** every 0.5 s one central brain tries joint assignments (ball or wait for each free arm) in the copy, with the same score, and gives each arm its job.

Predictions:
1. Two arms with claim eat more than one arm, but less than twice as much.
2. blind clashes the most and scores below claim.
3. imagine and central both clash less than claim.
4. central scores at least as well as imagine. It sees joint options that two separate planners can miss, but the difference is within noise (under 10%).
5. No hand-offs: none of the planners has a "pass" action.

## Added after the first results (14:20): controls written before running them

Question: is the gain from the arms imagining *each other*, or just from looking ahead at all?

New conditions:
- **selfish:** like imagine, but in each arm's "what if" the other arm is a ghost: it doesn't collide, can't catch, and isn't scored.
- **one-imagine:** a single arm with imagination.

Predictions:
6. selfish scores between claim and imagine, and clashes clearly more than imagine.
7. one-imagine beats one by less than imagine beats claim, in relative terms.

**Change (13:45, owner):** balls now collide with the roof (before, the collision bits let them pass through) and with a new floor at z = 0.4 m. Every condition is rerun with this change; the first table (res8_noceiling.jsonl) is kept for reference only.

## Results (14:35), with the roof and floor; 30 games of 60 s per condition, 8 segments

| Condition | Eaten | Knocked away | Score | Score per game (sd) | Arms touching (s, total) |
|---|---|---|---|---|---|
| one | 436 | 108 | 220 | 7.3 (6.1) | – |
| one-imagine | 525 | 69 | 387 | 12.9 (4.2) | – |
| blind | 494 | 106 | 282 | 9.4 (5.2) | 321 |
| claim | 529 | 69 | 391 | 13.0 (5.9) | 271 |
| selfish | 627 | 51 | 525 | 17.5 (4.3) | 259 |
| imagine | 718 | 19 | 680 | 22.7 (3.7) | 42 |
| central | 742 | 30 | 682 | 22.7 (3.4) | 46 |

Predictions:
1. **Held.** claim scores 1.78× one and eats 529 vs 436 (more, but under 2×).
2. **Held.** blind touches the most (321 s) and scores below claim (282 vs 391).
3. **Held.** imagine (42 s) and central (46 s) touch about 6× less than claim (271 s).
4. **Held.** central 682 vs imagine 680.
5. **Untested.** Hand-offs were not counted.
6. **Held.** selfish (525) falls between claim and imagine, and touches 6× more than imagine.
7. **Failed.** Looking ahead helps one arm as much as two: one-imagine / one = 1.76×; imagine / claim = 1.74×.

Reading:
- About half of the gain is plain look-ahead (claim → selfish, one → one-imagine).
- The rest is imagining the other arm (selfish → imagine: +30% score, 6× less touching, knock-aways 51 → 19).
- A central brain adds nothing over two arms that each imagine the other. Both run the same rule, so each predicts the other well; the coordination comes for free.
- Cost: about 6 s of computer time per 60 s game (roughly 20,000 imagined steps per game).

The first run without the roof and floor (res8_noceiling.jsonl) gave the same ordering: imagine 668, central 676, claim 392, blind 296, one 226.
