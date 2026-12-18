# Does the protective lineage survive without passage?

Owner: Let's move on to remove the scaffolding more and more

Queue 271, before running at 93f0ed40. Oppenheimer, L19 and the
[previous lineage](../2026-12-17/2342-turing-regulation.md) point to
two supports: transfer into fresh dishes and adding three cells at tick
four of each generation. Lookup returned no direct replacement. Reuse
the frozen seed 11, exact stamp detector and birth control. Keep the
reader separate from the dynamics. No pupil training.

Prediction: keeping debris will cost one or more exact copies. Check
the previous 0101 plus (16,11) and clean 0101 without harvesting, first
with the old challenge at tick 100 relative to the left daughter and
then with no injection. Remove wraparound. Next try a moving disturbance
launched at tick zero. Count only complete daughter words, test an
unprotected start, and reverse a candidate birth. A surviving fragment
or an incoming object that misses the target is insufficient. Report
search separately from fresh tests.

## Follow-up prediction after screening the single encounter

The first consequential suppressed birth was one cell away and two ticks
earlier than before. In a separate screen, a moving pattern did not replace
the first seed edit. Keep the edit explicit. If the frontier itself
carries the protective geometry forward, a train of four identical
approaches should allow the word to reach tick 480 without any further
handling. Space the gliders by (+8,-40) at tick zero: after 96 ticks
their motion (-24,+24) leaves (-16,-16), following the next daughter.
No tuning after the first launch. Test a one-tick advance or delay of
each individual glider. Compare the incoming neighbourhood just before
each predicted birth and check the whole word after the last passage.

## What survived removing the supports

[Animation](../../playground/highlife/free.gif) made from the frozen volume.
The view follows the same diagonal in each world. Nothing outside the
view is deleted. Yellow marks the observed site during each encounter.
Read words in an exact 17-square relative to a stamp origin. Decimal
5 means 0101, 7 means 0111, 0 means empty and -1 means other material.

1. **No transfers or periodic boundary.** Run the original 0101 with
   and without (16,11) on a blank plane. No copies are selected, trimmed
   or moved. To preserve the previous comparison inject the three cells
   at tick 100 relative to the expected left daughter. The extra-cell
   start kept 0111 at the left edge through 384 and forcing the blocked
   birth lost it. The original also kept 0101 at the edge despite damage.
   The earlier advantage in harvested copies cannot be assumed here.
   [Reference](../../playground/highlife/uncut.json) and
   [live through 192](../../playground/highlife/uncut-live.json).
2. **No mid-run injection.** Search 648 glider launches. An initial
   filter required the 17-square to be clean at 96. This labelled 576
   cases early, including gliders in the window before interaction.
   Of the other 72 cases, only the variant reached its expected word
   at 192 in 14, only the original in 18, both in 4, neither in 36.
   The original site and time did not reproduce the two-way switch.
   [First screen](../../playground/highlife/arrival.json).
3. **Remove that observation bias.** Instead require both boards at 96
   to equal their own unchallenged trajectory plus the independently
   evolved glider. In this alternative subset of 348, the corresponding
   counts were 64, 32, 6, 246. This is a changed inclusion criterion on
   the same launches. For variant-only successes with initial contact
   after 96, screen ticks 97 to 120 for three versus four neighbours.
   Among 174 overlapping candidates 162 forced births cost the variant
   its target, two blocks rescued the original, none did both. Select
   the first force-sensitive case. [Screen](../../playground/highlife/contact.json).
4. **Live check.** At tick 99 at (-3,-10), three neighbours came from
   the glider. Only the variant added (-4,-9), preventing birth. It
   delivered 0111 at (-32,-32) at 192 and (-64,-64) at 384. Forcing
   birth lost both exact targets. The original failed with or without
   blocking. [Live trace and initial coordinates](../../playground/highlife/free-live.json).
5. **No chosen mutation site?** Both mirror positions from the prior
   work gave 0111 at the 192 target with the chosen glider. The other
   113 single additions gave an empty target. In a separate attempt to
   replace the initial edit with a glider, 0 of 1,228 distinct launch
   settings passing the four-tick separation check gave exact 0111 at
   the specified 96 target. This bounded negative result leaves the
   initial variation supplied. [Panel](../../playground/highlife/free-panel.json)
   and [founder search](../../playground/highlife/founder.json).
6. **Four encounters per run.** With only the starting cells supplied,
   the variant had four neighbours and suppressed all four births at
   ticks 99,195,291,387. The original had three at each site. This can
   include a glider continuing on its own. Both live runs agreed with
   independent B36/S23 at every cell update. At 480 the variant delivered
   0111 at (-80,-80) and (48,48). The original delivered 0101 at
   (16,16) and (80,80). The full-plane scan checks the same orientation
   and clean 17-square anywhere. Two each. This is a location advantage,
   not a total copy advantage. In the scalar control, forcing any one
   of the four births or advancing or delaying any one glider a tick
   lost the exact (-80,-80) target in all 12 interventions.
   [All outcomes](../../playground/highlife/train-free.json).

The gliders carry timing in their initial spacing. The hand-built founder,
one edited seed cell, tuned approach and fixed learned local reader remain.
No timing tolerance or population selection demonstrated. Independent
verification pending. Next vary starting phases without choosing a winner
by a single location and measure spread over the full plane.

## Replay in order from the repository root

Node 22. Scouts are scalar. Live runs use the frozen reader on all
candidate cells and check the full set against an independent update.
The movie requires Pillow and samples the actual live frames.

~~~powershell
node playground/highlife/uncut.cjs
node playground/highlife/uncut.cjs live
node playground/highlife/arrival.cjs
node playground/highlife/contact.cjs
node playground/highlife/founder.cjs
node playground/highlife/free_panel.cjs
node playground/highlife/free_replay.cjs
node playground/highlife/train_free.cjs
node playground/highlife/train_free.cjs live
python playground/highlife/free_movie.py
~~~

The saved contact.json supplies the chosen launch for the panel and live
replay. Recheck its first force-sensitive entry against contact.cjs.
