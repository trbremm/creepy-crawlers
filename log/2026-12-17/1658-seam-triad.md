# Can experience make a third region control passage across a seam?

Before scoring at 5d5b024c. Intervenability. Lookup seams bend
polarity found L232 on checking uneven strain and silence. Use
Mendel's unchanged t1-seam-v1 with Pandora's network-blocked ring
worker, the earlier seam birth rest and freeze controls and the
Council's four-fork contrast. No genome change. No physical body.

Use both directions of every adjacent pair of signed position,
velocity, acceleration, accelerometer, attitude and gyroscope sites.
Call these A and C only in the observer. B is every other immediate
neighbor of A. Measure B bend before motor aggregation. Expect
nonzero A transfer but no modulation at rest in constant light.
During imposed motion a flip can affect subsequent habituation.
Predict some acute effects but no reliable learned control.

Train with equal and opposite pairing of A and C signs, balanced
shuffled order of C and frozen development. Wait 30 seconds. Test
A present minus absent with C present and absent. Require a change
between C conditions of at least 20% of absolute A-alone transfer
(minimum transfer 1e-5), direct C response below 10% of A-alone.
Require opposite modulation for the two paired histories, same
direction within each history at 1 and 2 s, and failure of shuffled
and frozen-development controls to qualify at both times. Freeze
test flips separately. Also check aggregate field input and restart.
Count all triplets, not only the best. This is a screen for learned
control, not an independent verdict.

## What the five checks established

Einstein and Cajal checked the local equation. Swapping the endpoint
order preserves both endpoint degrees and their mean. With velocity
zero and light constant, the receptor and trace terms are independent
of orientation. In that case bend is affine in the port signals. For
a three-bond star with outer leaves, a perturbation δ in one bond
adds exp(−dt/recovery) × (1−exp(−dt×diffusion)) × δ/6 to the next
bend of another regardless of polarity. A flip takes effect next tick.

Chomsky supplied a counterexample for the aggregate field. Independent
x and y contributions of 1 in the normalized input give x/drive
of .861 alone and .652 together even though y alone produces zero x.
Mendel located independent existing contacts 36, 37 and 49. On 37
each neighboring bend enters the seam contrast at weight 1/20.
Mozart identified the 0.42 s recovery, 1 s load smoothing and 3 s
familiarity renewal. A sign can persist at zero load indefinitely.
His silent bound assumes absent ports. Here the ring and port presence
signals remain, so measure residual load instead of assuming zero.

## Reproduce

    python -m pandora.seam_triad scratch/probes.json.gz
    python -m pandora.seam_triad scratch/swap.json --swap
    python -m pandora.seam_triad scratch/single.json --single
    python mozart/triad/report.py scratch/probes.json.gz

Compare decompressed data to mozart/triad/probes.json.gz. The Python
entry validates the unchanged Mendel genome, keeps the grow function
of Pandora's seam worker and replaces only its command loop with the
test harness. No network, hive or external reader in the signal path.
At 10 Hz warm 2 s, train eight alternating 2 s blocks at ±1 native
scale on A, with imposed x motion ±.05 following A. C follows A,
opposes A or takes the fixed balanced permutation ++−−−++−.
Locked freezes signs throughout the matching history and wash.
In the matching arm checkpoint mid-block and compare the continuation
through six further samples exactly, including rings. Keep the two
port presence signals throughout, even with zero values. These are
independently injected sensory channels, not a physical trajectory.

After 30 s at zero port values and zero motion, clone the full state
for each test, releasing the developmental lock. For 20 ticks hold
the two port values at 00, 10, 01 or 11 in native scales. Repeat
at rest, with imposed ±.05 x motion, and with +.05 motion and test
flips disabled. All measurements use constant light. B is unforced
by A and C but can receive other background inputs. Each local row
records B10−B00, B01−B00 and (B11−B01)−(B10−B00). Field is the norm
of the same interaction on the two normalized motor field inputs.
No fit or threshold selection from the outcomes. Adjacent triplets
overlap and are not independent replicates.

Exploratory follow-up after the screen. A24, B21, C98 showed
−.001843 interaction vs .005362 transfer at 2 s in reverse motion.
Predict signs alone transplanted between matched and opposite trials
carry the difference. Try all 16 balanced one-swap variants of each
C pattern, leaving A unchanged. Expect weaker effects than exact
pairing. This postselected check cannot rescue the original criterion.

## What happened

Zero of 395 ordered triplets across 28 directed sensory pairs passed.
At rest, median absolute A transfer was .002436. The largest local
interaction was 8.9e−16 despite all 224 aggregate measurements
exceeding 1e−10. In positive motion, disabling flips at probe time
kept interactions below 7e−16. With flips enabled, local interactions
reached .02153 after matching. No positive-motion triplet cleared
both amplitude and leakage requirements at either time.

In reverse motion at 2 s the acute criteria passed for 18 matched,
13 opposite, 13 permuted and 20 development-locked triplets. At 1 s
all four counts were zero. Acute control is possible without prior
adaptation. Matching versus opposite left different signs in 9/28
pairs. Peak remaining absolute load was .04649, below .10 but not
zero. All 28 mid-development restarts matched exactly. No network
attempts. One board, imposed motion and synthetic port values only.

### A relationship between two seam orientations

At A24 → B21 with C98 in reverse motion after matching, C alone
changed B by −.000156. It reduced the extra B response to A from
.005362 to .003519 (34.4%). The opposite history gave interaction
−.00000905 and much higher direct C response. The two conditions
reproduced exactly in the focused replay. Switching off flips during
the matched probe reduced interaction to roundoff.

Only signs 92 and 98 differed. Copy just those signs into the opposite
state and the interaction became −.00184321, near the matched
−.00184323. Copy in reverse and it became −.00000905. Then flip
just one of the two in each background. All four mixed cases had
interaction at or below 1.2e−16 in magnitude. Both orientations
together set up this particular effect. No claim that these are the
only necessary bonds or that the mechanism is irreducibly triadic.

Only 5/16 matched one-swap variants and 0/16 opposite variants
qualified at 2 s. Median interaction in both sets was near zero.
This selected result is compatible with a history-dependent latch
and ongoing motion-dependent switching. No general learned routing,
spontaneous role assignment or smaller genome demonstrated.
Next hold this geometry fixed and vary motion timing on unseen
histories. Independent verification pending.
