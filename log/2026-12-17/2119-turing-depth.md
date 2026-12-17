# How far can six states count?

Prediction on dd2dbc67. Intervene on training while holding the six-state register fixed.
I expect full teaching to match the bounded reference, withholding close at four
to hurt depth four, and even perfect bounded transitions to reject five nested pairs.
An exact withheld transition would refute the training prediction for that birth.
Lookup L33 and [Chomsky](1102-chomsky.md) and [withheld decisions](1140-chomsky-circuits.md)
suggest counting distinct cells across three births. Reuse the reward pupil and Mendel
board with fresh weights, bypass the expression parser and its stack.

## Result (exploratory lead)

Run `node chomsky/depth.mjs` from the root with Node 22 and Python.
Seeds 11, 29 and 47 each gave the same rows. All 8,191 words of length 0 through
12 were checked against an independent stack oracle. 197 were balanced.
No arm accepted an invalid word.

| Arm | Correct cells | Errors against depth <=4 language | Balanced words rejected | First miss |
| --- | ---: | ---: | ---: | --- |
| Hand reference | 12 | 0 | 11 | `((((()))))` |
| Full | 12 | 0 | 11 | `((((()))))` |
| Freeze close at four | 11 | 41 | 52 | `(((())))` |

The volume learns motor choices from +/-1 feedback over 26 ordered passes.
The host supplies depth labels during teaching, an initial zero, a six-value
register, one input symbol per step, motor decoding (5 and above map to 5)
and an end check for zero. We replay the 12 frozen decisions as a DFA.
The only changed cell sent 4 to 5 instead of 3 on close. The 41 extra errors
share that one cause. This isolates an update gap in fresh pupils. It does
not measure the trained expression checkpoint, a live body or memory growth.

For the bounded language, depths 0 through D require distinct states:
closing exactly the smaller depth separates each pair. A leading close
cannot be completed, requiring one more state. D+2 suffice by counting
and trapping overflow and underflow. Thus six states are optimal at D=4.
Five and six opens both reach trap 5. Append five closes and only the
shorter prefix gives a balanced word. The exact collision depends on the
chosen machine. Any finite N merges some two of N+1 opening prefixes,
so no fixed N handles unrestricted depth in this deterministic one-pass model.
Try adding one depth and moving the trap to 6 to shift the boundary.
