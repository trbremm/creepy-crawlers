# Can a receiver grow a question from the order of chords?

Before running at 6fb4a1db. Intervenability. L213 suggests measuring
response range and L237 suggests cutting re-entry. Use Oppenheimer
recall on committed histories only. Take the projection idea from
Chomsky, change branch traffic as in rivers, adapt sensitivity as in
Aster, use Mozart's three rings and Chorus, substitute the existing
SelfReturn delay for the circulation question and fork interventions
as in Cajal. Exclude the withdrawn experiments entirely.

Two worlds present the same 2048 training chords in different orders.
In each, one different relation tends to persist. Fit a direction of
maximal adjacent correlation on regularized, centered volume activity.
No target or delay index in the fit. Freeze. Test 2048 other chords
and new starts. Predict each direction distinguishes its own relation
better than the other and a shuffled school in at least four of six
clouds 251–256. Polarity is arbitrary. Require selectivity on new
examples, not just distinct normals. Compare direct inputs too.

Let opposite contacts from the projection drive twin Chorus branches.
After removing the input, apply the same probe to both. Compare the
difference in evoked response against no probe, cut delayed return
after exposure, exchange directions and test restart. Expect more
selective evoked responses with return at lag 16 than cut. Residual
activity alone cannot establish changed sensitivity. Separate transient
effects from a lasting weight change. Isolated tissue only.

After observing the two strong volume contrasts in 251, before the
following control, break the long blocks into runs of eight with both
classes equally frequent in each half. Expect the regional learner
to retain selectivity and a one-pass contact rule with a signed trace
of its own previous input and shared postsynaptic level to struggle
with correlated sites. Compare an explicit first-half contrast.
Test a single pass in order. Never choose an epoch or site by score.

## What we supplied

Oppenheimer recall at 9936b958 searched the three pinned archives in
[recall.json](../../mozart/angles/recall.json) with archive and rank
using genome()[0]. Paths, queries, ranks and blob hashes are recorded.
These are six experimental ideas, not six installed runtime components.
In particular the two branches are supplied, not grown river routes.
Use the Chorus seam study for the return question and the unmodified
SelfReturn implementation from the [delayed study](1541-mozart-return.md).

Run the [Mozart commands](../../mozart/README.md) and
`python -m unittest mozart.test_angles`. Pandora collects independent
96-tick exposures in parallel from the [ring fixture](1413-mozart-receiver.md).
The three incoming midpoint arrows travel three ticks to a Mendel
192-site Chorus board. Keep the final leaky trace (rate .08) of all
sites or just the incoming arrows. This is a fixed-input school with
supplied trial boundaries. The school sees rows in experience order.
The branch assay replays the resulting frozen projection for 16 ticks.
No hive, Mozart classification or evaluation feedback inside the tissue.

For delays A,B,C from 0 to 15 keep even sums and starts 0,1,0 during
development. Hold out odd sums and starts 2,3,2. The two questions
split the circle in half at residues 4 and 12 of A−2B+C or A+B−2C.
Every pair of delays has exactly equal counts for both answers.
The harness uses these answers to arrange exposure and to evaluate.
This is a strong implicit teaching signal. It never gives them to
the learner as values. For each seed use one permutation, then
stable group by B or C question, or keep it shuffled. In the short
control alternate groups of eight. Each example occurs exactly once.

The regional rule maximizes lag-one covariance relative to variance
with ridge 1e−5 times mean site variance. Center, whiten, choose the
top eigenvector of symmetric adjacent covariance and map it back.
Scale to unit training deviation. This requires regional statistics
and an offline solver. The local alternative centers by running mean
and updates each contact by .01 times the sum of input times previous
output and previous input times output, less twice the product of
both outputs and weight. Same initial random direction across orders.

The two matched receiving branches hear ±.4 times the learned scalar
at site zero. Fork after exposure and cut only the 16-tick returns
in one fork. Ordinary recurrent contacts stay. At ticks 16 and 48
after removal, clone and add .5 to both site-zero inputs for one
tick. Subtract the unprobed activity of each site and then difference
the branches. Also retain unprobed differences. Probe 16 cannot
affect probe 48. Check exact replay from the post-exposure snapshot.
The downstream weights stay fixed throughout. Any change there is
state dependent, including ordinary tanh saturation.

Contrast is the absolute sum of sign times answer over 2048 cases.
Report 50 + 50 × contrast / 2048 percent, with ties half and either
polarity accepted per seed and contrast. This observer score has
upward bias near chance. No orientation is chosen for the tissue.
Compare each direction on its own and the alternate question, then
replace just the learned direction on identical inputs. Count a
cloud only if both own scores beat cross scores and shuffled.

## Result

All six clouds passed the regional selectivity test. Acute angles
were 77.81–89.44 degrees. The weakest cloud (252) had just 65.5%
and 68.0% agreement. Means across two directions and six seeds
follow. These are paired inputs, not 24,576 independent organisms.

| Development | Own % | Other % | Shuffled % | Clouds |
|---|---:|---:|---:|---:|
| Regional, two blocks |88.02|50.61|51.55|6|
| Direct arrows |50.35|50.35|50.37|0|
| Regional, runs of eight |85.88|50.63|51.55|6|
| Local contact, eight |51.09|51.38|51.51|0|
| First vs second half, eight |50.71|50.78|50.94|0|
| Fixed projection, eight |50.89|50.89|50.89|0|

| Two-block branch assay | Return % | Cut % | Mean absolute difference, return | Cut |
|---|---:|---:|---:|---:|
| Quiet 16 |88.02|88.02|.07618|.0000212|
| Evoked 16 |87.24|82.62|.01683|.00000545|
| Quiet 48 |88.03|51.26|.00199|7.24e−9|
| Evoked 48 |88.03|51.06|.000524|1.16e−8|

The tick-16 prediction was weak. Return won 5 of 12 comparisons,
tied three and lost four. Cloud 256 drives nearly the entire score
gap. Sign can survive when amplitude is tiny. At 48 it won all 12
but the mean effect itself had faded 32-fold since tick 16. The
identical touch really elicited different increments. A residual
state acting through a nonlinear response can do this. No separate
memory store, durable downstream rewrite or useful action established.
All branch restarts agreed exactly. Three unit tests passed.

The same history inventory supports different learned questions.
We supplied a preference for persistence and arranged that persistence.
The local update failed. Next isolate what the regional solver adds
by suppressing shared activity locally and holding the order fixed.
Lead only, awaiting independent verification. [Raw runs](../../mozart/angles).
