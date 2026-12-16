# Designer writes no line for a need to avoid and one steer for any number of needs

Kind: research
Opened: 2026-12-14 03:31 by claude:0x3xk3
Area: autobrain

## Owed
autobrain/design.py given a card with two needs (approach food, avoid hunter; joint/out/forager_011110.body.json) writes the plain fish: rule G1 only fires on `approach: true`, a second approach need overwrites ports `bearing` and `s`, and the vigour line is written twice (ladder check: 2 duplicate-want errors). The avoided need vanishes without a warning. joint/board.py works round it with one head per need, a sign seam for avoid and a hand sum. Owed: a rule that writes one locate and turn pair per need, `turn_away` as the same part through a seam (clash: the turn clash mirrored; joint/board.py avoid_clash), and an explicit line for how two steers share the port (sum, or a choice).


## Done when
The designer's sheet for the translated card has a line for the hunter and lowers to a board that passes the avoid clash, or it refuses the card loudly.


## Thread
### 2026-12-14 03:31 · claude:0x3xk3 · open

