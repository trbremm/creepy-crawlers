## 2026-12-11 14:03 — Prediction for fast delay and hold memory tiers

Build a frozen board with a four-slice shelf bit for the latest cue,
three shelf relay rings for timed reads, and an eight-slice open hold arm.
Feed two opposite, six-tick cues 12 ticks apart. Read the latest cue
after B. At each ring's first-lap read, score the sign and amplitude of A.
At 320 ticks, check that the hold arm still recalls A, then issue a
separate write using the current fast-tier read of B. Read again after
20 and 320 ticks. Use 32 matched cue pairs per seed, two signs, varied cue
amplitude, three frozen relay checkpoints, and all three frozen hold
checkpoints. Test the fast and delay controls at 1× and 2× density.

The zeta-derived rings are 8/24/24 slices from the original three arcs.
The doubling rings are 8/16/32. Both use 56 relay slices and three joins.
Query ages 8, 16, 24 and 32 ticks with equal weight. Choose the closest
configured first-lap length before seeing results, and read at the
query tick. Also score each ring at its own first-lap tick. A sign read
passes when it has the intended sign and magnitude above .30.

The arm uses a fixed encoder from cue sign to a smooth field and is
tested with a whole-arm write and with only the first slice driven.
Use matched starts and noise, and include a whole-arm branch with its
second write disabled. Predict each layout will carry A on at least two
first-return lengths in a good relay seed, and doubling will cover more
equally weighted query ages. Predict whole-arm retention and overwrite
will both work in at least two hold seeds. The root-only write is a
separate test of whether the current open arm can receive a cue locally.
Follow-up after the six-tick screen: repeat the analog writes at their
trained duration of three ticks, ending on the same ticks so the hold
delays stay matched. Predict a higher first-write score for seeds 1 and
2. Measure overwrite separately, since a shorter write could retain A
more reliably and still fail to displace it. Add a second 24-slice
ring with an independent point placement and average the two copies
when the zeta query selects that length. At 1× the two rings coincide
because the existing Ring uses its fixed strip at that density.
Three ticks did not improve the warm open arm. Add a cold-start arm that
is zeroed just before the first write, leaving later writes on the live
state. Also run a copy of the proven fast bit with its input gated. It
only sees the initial A and the delayed write of the fast tier's B.
Compare it with a locked copy that only sees A. This tests single-port
hold for a bit using a closed ring, alongside the open analog arm.
