## 2026-12-17 21:10 — HighLife from nine raw cells through a live colony

<!-- Lookup for this title (python lookup.py <words> for more):
  reflex L01 (you changed library/refbug.py) A part that wins alone can still lose inside the creature: the creature was limited by another part. **Do:** find the limiting part with a per-part control first, then swap on fres
  reflex L02 (you changed biped/growth.py) A board's gains are tuned around one part's quirks. **Do:** re-school the gains with the new part in the loop before judging a swap (field adders in the biped: ½x fixed, 1x worse u
  reflex L03 (you changed volumes/boards/fly-frozen-replay.json) Shelf parts fail far below their schooled input range: the adders ran cold (inputs 5-25x too small), so their floor error dominated. **Do:** read the schooled range off the datashe
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->

Prediction before fitting. Lookup led to the counting school and Oppenheimer to 2331-hive-ca. Reuse its HighLife colony genomes and replace the supplied count with nine binary ports repeated in growth order. I expect at least one frozen linear reader of 12 ticks across the 32 cells to learn the full rule. A single error rules out exactness. Cut cross-group links, compare raw linear sensors, and test fresh feedback boards. No part qualification.

## What happened

Starting revision a183c816. This is a fixed-rule cellular automaton. We
reused the three existing HighLife developmental genomes in
volumes/hive_ca/brains.json, including the formerly silent seed 11. The
bench checks each against the colony grammar and develops the same 32 sites.
New wiring fans out the nine row-major binary inputs to site i modulo nine.
We supplied the order and repetition, not a population counter. A direct
flash at each receptor replaces the old field carrying the supplied count.
The 12-tick delayed dynamics are unchanged. We compared every site and tick
with genome_colonies.signal by moving each receptor onto or away from its
source after growth. All 512 traces agreed on each seed.

We supplied all 512 patch labels. A fitted linear reader uses 384 live
values and a bias. Initial ridge fitting missed 48, 42, 9. Margin corrections
made every patch exact, including the 28 births at six. Cutting links
between groups after training caused 171, 287, 172 misses in seed order
11, 29, 47. Severing all links caused 164, 168, 178 misses. Fitting linear
least squares directly to raw cells missed 186. This tests the dependence
of these readers on communication, not whether another colony could adapt
after surgery.

On the same fresh 16 by 16 torus (NumPy RNG 999, density .35) each brain
ran every patch live for 200 synchronous generations and matched ca.ca.ca_step.
Cold restart reproduced every output. No answer cache or hive in the loop.
The colony settles afresh per patch. Only the board persists. There is no
claim of online adaptation or a new general-purpose intelligence.

## Where it breaks

We withheld 128 random patches (last 128 of default_rng(20261217).permutation(512))
and retrained from scratch on 384. The readers missed 57, 56, 53 of the
128 held out. The original colony genomes had already been selected for the
earlier count-based HighLife task. Full supervision solves the game without
showing that these readers infer a rule from sparse examples. Large weights
(up to about 279000) also warrant a precision check before porting.

Run python -m playground.highlife.train for the supervised fit (NumPy).
Run python -m playground.highlife.check for independent reference checks
with Node 22, NumPy and torch. See playground/highlife/training.json and
evidence.json. Keep these full-precision weights for the live playground.
A next test could infer which inputs are interchangeable from examples.
