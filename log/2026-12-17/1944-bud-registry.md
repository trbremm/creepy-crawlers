# Which bud bits survive a grown sheet?

Prediction at c1da37ff, lab 221, issue #447. L190 says to count losses in both directions. Reuse joint.translate and genome.check.grow. I predict all 64 retain both intent bits in the signed turn lines after removing identifying text. Only the rider will return six bits, and no rider flip should change a sheet. A missing or misassigned turn, or any tissue-only sheet change, would overturn that.

## Result

At prediction commit 72768a38 the general designer contradicted the
prediction. Of 128 needs on 64 stock fish it supplied 64 toward turns and
zero away turns. For 010000 only the food eye had a turn. Treating the
missing hunter turn as a negative sign would credit a behavior never wired.
This is the existing #446 limitation.

The joint board has a separate route. On each card replace name, sentence
and source with constants, follow the twelve eye wires into each organ,
read its signed scale and reconstruct needs for genome_from_card. Repeat
with the needs reversed. Read no descriptions. Across all 64 inputs the
plain card and joint board return both intents with four missing values.
Forcing both signs positive leaves 16/64 exact intent pairs. Flipping food
or hunter alone changes joint modules on 32/32 edges each.

The plain card returns all six in 0/64 cases. The optional numbers.rider
returns six in 64/64, yet removing it changes neither designer output nor
joint modules. All four tissue fields score 0/32 wiring changes each.
This is a finite translation and wiring audit on one stock body. No live
behavior, learned interpreter or other dialect is qualified.

## Replay and handoff

Run `python genome/check.py` (already in repo-checks). Inspect the bud
object in [the report](../../genome/results/conformance.json).
[Audit](../../genome/bud.py) compares every single-bit pair and checks
levels against residue and rider. The normal check passed and reproduced
the report. Two in-memory faults were refused. Reverse fire.gain levels
in the registry passed to audit and 000000 fails. Force compose to use
seam=[1,1] throughout and 010000 fails on the reordered needs.

Run `python genome/check.py --admit food.away` (trial) or substitute
fire.gain (margin). The initial --admit tissue reported no body-card row.
For #444 use the existing joint.translate.TISSUE order and levels documented
in [the registry](../../genome/words.json). Test a consuming path against
this unread rider baseline before proposing a body-card word.
