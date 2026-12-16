> Local edition, 15 December 2026. Outside paths are plain citations. Administrative footer omitted where applicable.

# A tuning school for one volume

## Prediction before the runs

Scale down to the existing shelf field and a relay. Keep cell count fixed.
Two independently reversible cues should be recoverable from one deformation.
A rest length change should keep the old horizontal cue while a recent
vertical cue lives in elastic displacement. Ask whether the old cue matches
a new horizontal probe. The probe flips with stored values held fixed and
then the history flips at the same probe. A linear reader receiving only
the last internal cell activities must do the job. No interaction features.

Expect removing plasticity to lose the old cue and clearing transient
strain to lose the recent one. Require at least 75% for both bits and
agreement separately on each seed before calling this computation.
Require a five percentage point advantage over a fading link on agreement
before crediting a special benefit. If intermediate modes or readout
precision supply the effect, report that. Compare all cues balanced in
each nuisance block. Reserve 12 new blocks per seed for evaluation and
score simultaneous accuracy too. Tune on development alone. Keep the
external write pulse explicit. This is an isolated school, with no robot,
brain promotion or growth of additional tissue.

## First surprise and a correction before a second exam

The separate probe port gave 92, 91 and 92 correct agreements out of 96
but only 64, 64 and 52 old signs. All fading links scored exactly chance.
Their input port was silent at interrogation, so the trace had nothing
to multiply. Keep this as a routing failure. Repeat on new blocks with
the probe entering the original port in every condition. Predict that
the simpler links recover agreement. Also test whether knowing which
probe was used can unlock the old sign by reversing the agreement
decision for negative probes. This is external decoding, outside the
original linear test. Preserve the same thresholds.

## Follow-up prediction

If the recent cue masks an older trace, letting the volume settle should
make direct recall easier while losing the recent cue. Hold the exam
episodes and the frozen reader fixed. Change only the time after the
second cue. Use 0.1, 0.3, 0.6 and 1.5 seconds. A better result with a
refitted head alone would implicate the receiver. This is diagnostic.

## What the school tested

The [school](../../pandora/tuning.py) reuses the three sampled fly field
adders via Mendel's material reader and the shelf relay relay_avg_s3 for
the question. Two synthetic 0.4 s cues drive the same volume. An external
pulse 120 ms after the first cue lets strain change rest lengths. A gap
of 2.4–3.8 s follows that cue. The second cue has 60–190 ms to relax.
All eight combinations of old sign, recent sign and query share a draw of
amplitude and timing. Clear neural state, hold geometry fixed and read
four ticks later. This isolates what a shape can supply. There is no
online reader learning or autonomous release. Age, axis and pulse timing
are confounded by design. Swapping axes is an open transfer test.

Select contraction and clearance from four Mendel recipes using five
balanced training blocks and three development blocks. Fit centered
linear ridge heads for the three binary targets. The reference applies
the presynaptic term of the plastic link rule (original reference `../../neurons/plastic.py`)
to the input projection, choosing a decay from 0.25, 1, 5 and 20 s.
It is a hand-specified comparison. Keep weights fixed on 12 new balanced
blocks per cloud. The clouds see the same blocks. These 288 scores per
column are paired measurements, not 288 independent worlds.

| Source | Old | Recent | Agreement |
|---|---:|---:|---:|
| Rigid after reset | 50.0% | 50.0% | 50.0% |
| Elastic, no write | 50.0% | 89.6% | 51.4% |
| Shape before recent cue | 88.9% | 50.0% | 95.8% |
| Both histories | 56.3% | 86.8% | 91.7% |
| Fading input links | 92.7% | 76.4% | 93.8% |
| Existing two-number output | 50.3% | 50.3% | 55.2% |

All three correct simultaneously in 45.8% of deformed trials. The school
missed both acceptance criteria. The table gives each source its own
trained reader. The saved frozen comparisons also keep the full reader
fixed while changing its input. Removing recent strain in that test
leaves the old-sign decision at chance in every cloud.

## Which transformation survived?

Flip one input at a time in the same eight-case block. The agreement
decision changed on 83.3% of old-sign reversals, 1.4% of recent-sign
reversals and 98.6% of query reversals. The [audit](../../pandora/tuning_audit.py)
also computes all seven nonconstant Walsh contrasts. Multiplying the
decision by the known probe sign decodes the old sign with exactly the
agreement accuracy by algebra. This needs side information and supplies
no independent evidence of recall.

Average empirical mutual information between the agreement target and
the thresholded decision fell from 0.616 bits inside to 0.021 at the
arrow. The estimate uses the binary confusion matrix per seed. It depends
on the decoder, can be biased on small samples and cannot measure the
capacity of the entire tissue. Cell noise of standard deviation 0.0001
at readout reduced average agreement to 65.6% on one paired noise draw.

## Geometry, time and phase

As in the drum skin, diagonalize the physical operator. Here the anchored
spring matrix is 3I + 2JᵀJ, with J the bond-length derivative. Its 48
rates correspond to about 59–319 ms. Replay projections onto either
half of the spectrum. Separate readers still gave 94.4% and 92.0%
agreement. Each half carries related evidence. Randomly moving displacement
vectors among the 16 points per block preserves total displacement energy
and drops agreement accuracy to 50.3%. This breaks the spatial address.
It does not isolate a particular graph invariant or prove topology alone.

The live instrument (original reference `../../docs/energy/tuning.html`) sums patch overlaps
squared divided by each rate plus iω. Compare to a direct complex solve.
At 1 Hz lag is roughly 53–58 degrees. This is driven phase lag in a
damped material. The chemical graph and recurrent neural Jacobian are
measured separately. Two seeds still drift after 100 quiet neural ticks,
so those complex roots describe a local step only. Never infer a stationary
oscillator from them.

Correction on 15 December. The original histogram discarded scores
outside ±2. Thresholding all scores first changes 0.664 to 0.616 bits.
Recomputed the stored information from the saved decisions. Accuracy
and decisions are unchanged.

## The same shape reaches two different readers

The fixed full reader failed to recover the older cue as the second faded.
For a diagnostic, send the same cell states through the reader already
trained on the shape before the second cue. No new fitting.

| Time after second cue | Full reader, old | Full reader, recent | Full reader, agreement | Rest reader, old | Rest reader, agreement |
|---|---:|---:|---:|---:|---:|
| 100 ms | 58.7% | 91.3% | 92.7% | 50.0% | 50.7% |
| 300 ms | 50.7% | 64.2% | 83.7% | 50.0% | 55.9% |
| 600 ms | 49.7% | 52.4% | 76.0% | 52.4% | 53.5% |
| 1500 ms | 50.0% | 50.0% | 63.5% | 61.1% | 92.7% |

This crossover is the useful result. A reader can lose access to a
comparison still available in the tissue. Next test a fixed volume
receiver that senses relaxation locally. Withhold clock time and trial
labels. Compare against a single reader trained across delays and repeat
with axes exchanged before attributing the effect to timescale.

## Replay

~~~powershell
python -B -m pandora.tuning --out spawn/local/tuning-fresh
python -B -m pandora.tuning_delay spawn/local/tuning-fresh
python -B -m pandora.tuning_audit spawn/local/tuning-fresh docs/energy/tuning-data.js
python -B -m unittest pandora.test_tuning pandora.test_strain
~~~

Use --separate with a fresh directory for the original routing comparison.
[Saved readers, trials and spectra](../../volumes/results/tuning_20261214)
include both head-specific and fixed-head controls. Repeating the shared
port exam reproduced every stored response and decision exactly.
