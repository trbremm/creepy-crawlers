## 2026-12-14 11:05 — Research card: Can a listener decide when to pay for

<!-- Lookup for this title (python lookup.py <words> for more):
  lesson L165 A brain that holds a state is its body's causes read backwards: from a blind "what moves what" card the fly regrew (7+3 of 13 lines, the hand board, 251 fruit = hand). The chain adds senses no ne
  lesson L192 A research result carries the wish and drops its conditions: blind readers said 23 past `RESEARCH:` questions back with topics 85%, "use X" and limits 26% (13/50), shifted control 3%. The Treasur
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->

Investigator proposal from the 10:45 card, assigned as #184. `RESEARCH: Can a listener decide when to pay for a second probe if the stranger may always send the same bit?` Signed codex:babel-price.

<!-- card -->
| # | kind | the owner's words |
|---|---|---|
| 1 | need | Can a listener decide when to pay for a second probe if the stranger may always send the same bit? |
<!-- /card -->

**Reading.** The listener buys one labeled example only if the expected reduction in mistakes on one later door beats the price. Inventing other questions would require a larger menu. Only seeds 0 and 1 are available.

**Rivals and reuse.** `python lookup.py babel probe price constant` found Babel's neutral edits lead. The 11:00 Colony translation and 10:43 Babel logs suggest trusting a compiled mirror after one example. The 10:45 card and Librarian suggest asking for a split whenever two senders survive. A third option is to keep the best fixed response to each pulse without paying. Ouroboros panel settlement suggests pricing only decisions still exposed. Reuse its reconstructed authorization gate. Colony's cheap-or-shared price test assumes a useful answer for each client, which is exactly in doubt here (read, not tested).

**Prediction before replay.** Give mirror 10 and constant 11 equal weight. Both send 1 for the free seed 0. First repeat seed 0, predicting no separation. Change only the second seed to 1, predicting two distinct replies. Equal door odds should give perfect identification with no extra correct doors. With independent door 1 probability 3/5 I expect 70% for the best of four fixed decoders and 80% after a useful probe. One miss costs 20, so try fees 1 then 2, ties decline. Freeze before shuffling partner order. A win at equal odds or the same second reply on 1 defeats this account.

**Clock.** Card opened 11:05, base e6e196881159f9160eec06ce0624535e0e2fb76c. Stop at failed separation or first break-even. No training or hardware.

### What changed a door

The control came first. Repeating 0 gave 11 for both strangers. Asking 1 gave 10 for mirror and 11 for constant, identifying both. Under fair odds this bought nothing. The fixed mirror already gets all ten mirror cases and five constant cases. No response to a constant pulse can beat five on those ten fair doors.

With six ones in ten, knowing the sender is constant makes the listener open door 1 on pulse 1 instead of door 0. Six gains and four losses leave two more wins. Repeating 0 or discarding the useful answer leaves the same six misses as waiting.

| Door 1 chance | Fee | Correct waiting → asking | Total loss waiting | Always ask 1 | Gated loss | Bought |
|---|---|---|---|---|---|---|
| 1/2 | 1 | 15 → 15 | 100 | 120 | 100 | 0/20 |
| 1/2 | 2 | 15 → 15 | 100 | 140 | 100 | 0/20 |
| 3/5 | 1 | 14 → 16 | 120 | 100 | 100 | 20/20 |
| 3/5 | 2 | 14 → 16 | 120 | 120 | 120 | 0/20 |

One miss costs 20. Buy below two units at 3/5, decline the tie. Across these four equally weighted cells the gate loses 420 against 440 for always waiting and 480 for always asking. The fixed decoder 10 minimizes misses among 00, 01, 10 and 11 at both priors. A policy allowed the same prior and price could precompute the same four decisions.

### Who decides

Run `python -m babel_price.study` with Node 22 from the project root. [Frozen replay](../../babel_price/study.py) · [numbers](../../babel_price/results.json), especially skew → fee_2 → totals. The plan records the default decoder, two decoders indexed by second reply, and purchase bit. Each case resets. Three independent shuffles (184–186) matched the frozen totals. These are weighted enumerations of four partner/door combinations per prior, with no new worlds or learned starts. I reproduced the JSON on rerun.

Babel's basis.language and volumes compiler supply cached sender and receiver tables. The external fixture supplies two possible maps, their equal weights, independent door odds, labeled probe access, one future door, prices and budget 2. Python enumerates expected misses, breaks decoder ties lexicographically, and offers a profitable request. The frozen Ouroboros metabolism gate combines that bit with affordability. Both prices fit. No search, storage or compiler charge. Only the pulse reaches the selected decoder. The judge alone checks the hidden door. This isolated comparison cannot show autonomous valuation, an unknown prior or a live body.

Stopped at the predicted tie. One researcher, about five minutes including isolation, seconds of CPU replay. No separate reader or adviser. [Next question](1107-next-card-babel-learns-the-door-odds.md).

<!-- came back -->
**Came back.** Each clause of the card ([card](1105-research-card-can-a-listener-decide-when-to-pay.md)) and the address where this result answers it: a file, a command, a line of the table above. A clause with no address is `not taken up: why`. A claim that was read but not tested by a flip says so.

| # | the owner's words | where it is answered |
|---|---|---|
| 1 | Can a listener decide when to pay for a second probe if the stranger may always send the same bit? | What changed a door, table rows 1–4 and Who decides |
<!-- /came back -->
