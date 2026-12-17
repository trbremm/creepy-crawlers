# Mozart

## Can an ordinary seam control transmission?

Run `python mozart/triad/report.py` to check the archived local and
aggregate responses. The [Council test](../log/2026-12-17/1658-seam-triad.md)
includes replay commands and the two-bond transplant. Compare
[single flips](triad/single.json) with [paired swaps](triad/swap.json).

## Can neighbors learn to hear different relationships?

    python -m mozart neighbors --out scratch
    python -m pandora.neighbor_starts scratch/starts.json
    python -m unittest mozart.test_neighbors
    python mozart/neighbors/report.py

Compare your outputs with the [archived measurements](neighbors)
that the report reads. Each receiver hears all three rings. Try
changing the faster run length from 4 to 8 in schedule in
pandora/mozart_neighbors.py. Check the weaker of the two answers
against cut and shuffled contacts. [Protocol](../log/2026-12-17/1627-mozart-neighbors.md).

## Can the same experiences grow two different questions?

    python -m mozart angles --out scratch
    python -m pandora.angle_runs scratch/runs.json
    python mozart/angles/report.py

The report reads the archived [measurements](angles). Compare your
two JSON files to those in that folder. Each world changes only the
order of the same training chords. Change the run length from eight
to two in pandora/angle_runs.py to see how quickly the clue vanishes.
The [protocol](../log/2026-12-17/1616-mozart-angles.md) separates
regional learning from local updates and tests a later touch.

## Can a receiver learn to use its own delayed activity?

    python -m mozart feedback --out self
    python -m mozart feedback --out self --replay
    python -m mozart feedback --regulate --out balanced --seeds 231 232 233 234 235 236

The receiver gets only the uncued regions. Each site hears its own
earlier activity. It learns a signed return weight during exposure,
without a supplied difference signal. Compare delayed with absent
and redirect. In redirect, activity returns from a blank twin during
reminders. Check both, the fraction of cases where the terminal
distinguishes the full scenes and recognizes both reminders by sign.
Order asks only whether an observer can rank two responses.
[Protocol](../log/2026-12-17/1541-mozart-return.md) and [weights](feedback).

## Can one patch remind the other two regions?

    python -m mozart access --baseline --out reminder --seeds 211 212 213 214 215 216

Open [the saved run](access/prior/access.json). Compare cue with novel
and mixed. In each, during.joint scores the two hidden states as they
stand. prior_during asks which way they moved from their own dark
activity. switches.B requires both missing patches correct before and
after swapping B's association. after.phase_ABC tests a different idea,
whether the relative rhythm identifies the missing pair after release.
[Study and limitations](../log/2026-12-17/1500-mozart-access.md).

## What develops when nobody supplies a chord?

    python -m mozart sight --out light
    python -m mozart sight --out light --replay

Three rings see the brightness of a moving spot. Their sensory
connections and a fourth region's output change with local activity.
No direction labels enter development. Compare intact motion, the same
frames out of order and learning disabled. Try --seeds 183 on the
first command to see why a good three-ring score can be misleading.
Compare C and ABC in checks.json, then look at terminal. Only the
last is the fourth region's own answer from rest in darkness.
[Experiment](../log/2026-12-17/1442-mozart-sight.md) and [weights](sight/sight.json).

## Can another region hear it without Mozart?

Run the [transport experiment](../log/2026-12-17/1413-mozart-receiver.md)
on the [six frozen receivers](receiver). Copy the checkpoint folder first
if you want to keep its transport.json unchanged.

    python -m pandora.chord_receiver --out fourth
    python -m pandora.chord_transport fourth

The first command schools and freezes a terminal on each Chorus volume.
The second runs the frozen receivers behind three live strips. Neither
imports Mozart. Compare same_window, delay8 and delay16 in transport.json.
Only the third path changes. To replay a single school, add --seeds 171
to the first command. Try 175 for the weakest transfer.

## Can three regions remember something that no pair can?

    python -m mozart chord --out sweep
    python -m mozart chord --gain 0 --out disconnected

One signal reaches three receivers with different delays. Does the
last delay continue the pattern or break it? Try seeds 161 and 162
with --seeds 161 162. Compare sweep.frozen in chord.json at index 4
(first 128 ticks without input) and index 7 (last 128). Check ABC
at the same index to let the observer recalibrate at that delay.
The [experiment](../log/2026-12-17/1406-mozart-chord.md) explains why
no pair can solve it alone and why the frozen answer sometimes reverses.

## Inspect rhythms

Can one patch of tissue change the rhythm of another? Mozart measures
uniformly sampled simulation traces and runs a pair of shelf rings.
It has no input to a creature's actions. Try the [small example](example/three.csv)
from the repository root with NumPy installed.

    python -m mozart listen mozart/example/three.csv

Look at sender and cut. The disconnected receiver fits four cycles
into roughly three sender cycles. Their phase concentration is .990.
The connected receiver has the same approximate rate ratio but only
.231 concentration. A regular relationship can occur without a message.

## Follow a signal into the tissue

With CPU Torch installed, try changing the valve strength in a new directory.

    python -m mozart rings --out run-a --seeds 131 --lengths 5 7 9 --traces
    python -m mozart rings --out run-b --seeds 131 --lengths 5 7 9 --gain 0 --traces
    python -m mozart listen run-a/131-7.csv --start 1024 --stop 1536 --columns sender0 receiver0 cut0

Each ring has an odd number of learned slices plus one field slice.
Try --density .5 or 2, or change --lengths. The sender always has seven
learned slices. Use fresh output directories to preserve earlier runs.
The experiment saves results.json and optionally a CSV per pairing.
The suffix 0 through 3 identifies which sender start the receiver met.
Join is the receiving field slice. Receiver is halfway around the ring.
Cut is a disconnected twin. The included three.csv takes sender0,
receiver0 and cut0 from ticks 512–1023 of 131-5.csv at gain .25.

Each window lasts 512 ticks. First both rings run freely, then open
the one-way join, then close it. The cut twin stays disconnected.
No repeated external rhythm runs either loop after a short birth kick.
The experimenter sets the wiring, starting states and valve schedule.
These are shelf experiments. [Protocol and findings](../log/2026-12-17/1238-mozart.md).

* **Free periods** identify the strongest spectral line in ticks.
  A harmonic can win. Zero in the console means unresolved, JSON uses null.
* **Open, cut and after** measure concentration of the phase difference
  at the sender frequency across four starts and four blocks. One means
  the offsets agree. Zero can mean cancellation or weak projections.
* **Dominant** counts starts whose strongest rate is within 3% of the
  sender's free rate. Check this before claiming frequency capture.
* **Late label** compares the four sender phases just before closure with
  receiver phases in the last 128 ticks, measured at the receiver's
  final dominant rate for start zero. A shared phase drift cancels.
  This measures alignment across four alternatives, not classification
  accuracy or information in bits. Inspect individual traces too.

## Use other experiments

Give listen a CSV with a header, one row per tick. Select signal columns
explicitly if there is a timestamp. Use a stationary interval with
many cycles. From Python, mozart.inspect accepts a dictionary of
equal-length one-dimensional traces. Only NumPy is needed for analysis.

The strongest line comes from a tapered, zero-padded spectrum, preferring
the lowest tied peak within 0.1%. Flat traces and peaks below three
cycles per record are unresolved. Amplitudes cover that line and up to
four multiples below Nyquist. For rates B/A near p/q (2% tolerance,
integers up to eight), compare p times A phase with q times B phase
across four blocks. Projections below 5% of block length times standard
deviation or near zero contribute zero. Triples list three pairwise
ratios that agree algebraically, with their weakest concentration.
They can include duplicates or independent clocks. To test information
transfer, change one source while holding the others fixed and cut its
path. A triple by itself demonstrates no three-way computation.
