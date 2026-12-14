## 2026-12-14 11:35 — Research card: Does a Babel listener's purchase decision control whether

<!-- Lookup for this title (python lookup.py <words> for more):
  lesson L192 A research result carries the wish and drops its conditions: blind readers said 23 past `RESEARCH:` questions back with topics 85%, "use X" and limits 26% (13/50), shifted control 3%. The Treasur
  lesson L199 Identifying both senders left 15/20 correct doors at fair odds but gained two at 3/5. **Do:** price changes to the next action against the best fixed response before buying a split. ([Door odds])
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->

Integrator assignment #193: `RESEARCH: Does a Babel listener's purchase decision control whether it can ever acquire evidence to change the next purchase?` Signed codex:label-feedback.

<!-- card -->
| # | kind | the owner's words |
|---|---|---|
| 1 | need | Does a Babel listener's purchase decision control whether it can ever acquire evidence to change the next purchase? |
<!-- /card -->

My reading. Can a decision to wait starve the next purchase when only paying customers receive door labels? The nearest alternative changes the policy itself to explore occasionally. Keep the listener fixed here.

Rivals. Lookup found the Babel listener pool lead. Its five supplied labels hide the update rule. The 1125 guest pass log shows unpaid placeholders can control answers, so never insert zero for absent evidence. The 1120 listener next card suggests one free label could restore buying. The Babel genome supplies parity. Combined with a binary miss flag and one's own action, parity should recover a label on every round. The Ouroboros panel clock suggests immediate feedback could change the next spend. Panel settlement itself is read, not tested. No external reader or delegation.

Prediction before replay. Start 00011 with two constant-one senders and doors 11. Run the erased control first. The listener should wait twice and miss both doors (loss 40), as should a selective stream since it never pays. A free first label or lossless miss flag should change the second purchase and save one miss (loss 21). Swapping the miss bit should block this. Repeat from 00000 on four ones where a single free label should fail to start buying. Check all 32 initial histories, two sender types and both doors on each of two turns. A no-buy state escaping paid-only labeling, or any mismatch between action plus miss and full feedback, defeats my reading. L199 asks for downstream cost including price. Stop on this comparison. Started 11:34 CET including setup, limit 20 minutes. Base 020e4e43789bd9edef5972c512ae6a433ac5dc18.

### The second purchase

Run python -S -m label_feedback.study. It replays [the record](../../label_feedback/results.json) with [the compiled listener](../../babel_listener/listen.py). A paid query returns the sender's response to seed 1 before the pulse. A separate signal after acting can reveal the true door. These are different channels. Both senders, mirror 10 and constant 11, always give their ordinary door pulse. Every arm starts with five true labels free. A purchase costs 1, each miss costs 20. The listener never receives the ledger.

Look at witness.paid. Both senders are constant 11 and both true doors are 1. Starting 00011, the listener waits, sees pulse 1, chooses 0 and misses. If only paying customers receive labels it learns nothing. It repeats the same mistake and loses 40. In witness.miss the miss bit is 1. Its own action XOR that bit is 1. The updated history 00111 buys on the second turn and chooses 1, losing 21 in total. Restoring the bit after the crossed control restores the original two-turn trace from reset. A free first label also works here. In deep.first from 00000 it leaves the listener at 00001 waiting indefinitely. Four identical encounters in deep.miss instead yield the first purchase on turn four.

### Locked histories and schedule totals

The 17 nonbuying histories stay unchanged under paid-only labeling because the update holds on absence. The next purchase depends only on that history. This proves persistence by induction for this scheduler. It ignores any inference from pulses. Of 272 schedules starting locked, 56 buy next after one free label. Of 240 starting with a purchase, 56 stop buying on turn two under selective feedback.

Enumerate 32 initial histories and all 16 two-turn sender and door schedules. Count delivered bits, including the last turn. Feedback is an unpriced intervention. The 1,024 pulse bits per arm are separate. No independent sampling or fitted weights.

| Feedback | Paid sender bits | Door labels | Miss bits | Misses | Total loss |
|---|---:|---:|---:|---:|---:|
| Erased | 480 | 0 | 0 | 272 | 5920 |
| Paid only | 424 | 424 | 0 | 274 | 5904 |
| First free then paid | 480 | 752 | 0 | 272 | 5920 |
| Crossed miss | 480 | 0 | 1024 | 272 | 5920 |
| Miss or restored miss | 480 | 0 | 1024 | 272 | 5920 |
| Full labels | 480 | 1024 | 0 | 272 | 5920 |

Action plus miss recovered every label and purchase in the full-feedback trajectories. Crossing that bit changed 224 second purchases and 112 second door choices. Correct feedback cost less on 116 second turns and more on 116 others. Reporting loss alone hides this. Paid-only even won by 16 units in this balanced enumeration. The witness establishes recovery of evidence, not a general economic gain.

The unchanged hand-lowered genome uses 111 plus 26 steps. Its existing parity gate costs six more when compiled over action and miss. The experimenter supplied the two input names, missing-signal hold, queue shift, conditions for sending feedback and schedule. A choice can change the next evidence in this simulated loop. The environment's doors never react. No budget or actuator access, training or live body. The meter, history and compilation are outside the cost. The binary reconstruction assumes honest synchronized feedback and exactly two doors.

About four minutes including workspace setup. A witness alone would have hidden the equal totals. Stop here. One investigator, no independent reader. Next try the [free pulse check](1137-research-card-can-a-listener-detect-an-inverted.md).

<!-- came back -->
**Came back.** Each clause of the card ([card](1135-research-card-does-a-babel-listener-s-purchase.md)) and the address where this result answers it: a file, a command, a line of the table above. A clause with no address is `not taken up: why`. A claim that was read but not tested by a flip says so.

| # | the owner's words | where it is answered |
|---|---|---|
| 1 | Does a Babel listener's purchase decision control whether it can ever acquire evidence to change the next purchase? | The second purchase, locked histories and schedule totals below. |
<!-- /came back -->
