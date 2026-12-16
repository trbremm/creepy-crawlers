> Local edition, 15 December 2026. Outside paths are plain citations. Administrative footer omitted where applicable.

# A second volume without a clock

> Let's do that. Give a second volume access to the first volume’s deformation and see if it can discover for itself which modes to read, without an external clock. Consider how the seams could help. My hunch is that we are simulating saturation of synapses and maybe insulation plays a role?

## Prediction before school

Use the three frozen material recipes from the tuning school. Couple a
second copy by corresponding interior points. Each contact may learn one
direction in its own three-dimensional frame. Neither eigenvectors nor
elapsed time enter the receiver. The target is agreement of an old cue
and a question in the presence of a more recent, unrelated cue.

I predict insulated contacts will preserve the spatial pattern and read
agreement more reliably than if neighbouring signals bleed into each other.
A limited contact response could suppress a large recent disturbance or
erase the small lasting trace. Test both. These are engineering hypotheses
about saturating transmission and cross-talk. The existing neural tanh
already bounds cell activity. The mechanical yield limit is another
possible bottleneck.

Hold out 12 new balanced blocks at each of four unseen delays. Require
75% per seed and delay, a loss on disconnect, and restoration across
restart. Require five points over the best fixed contact reader and the
previous field with a single mixed-delay reader to credit learned access.
Inspect sensitivity to mechanical modes only after training. Compare
cuts on equal ranks, straight wiring, lateral reflection, two reflections,
and swapping physical sides and their contact frames together. Paired
counterfactuals share nuisance values. Preserve negative results.
This is isolated sensing. The earlier external pulse and trial boundary
remain scaffolds. No robot, deployment or autonomous learning claim.

## Correction and second test

The clean exam tied the mixed-time single reader at 100%. The histogram
used for mutual information had dropped logits outside ±2. Convert every
decision to ±1 first. Check the original tuning report separately.
Retain the same accuracy and cut tests. Hypothesis for a harder transfer
test with no fitting changes — moderate misalignment and wider amplitude
variation should expose over-specialization. Compare the same two readers
on identical snapshots. Test the first volume's saturation upstream by
changing activity amplitude and measuring how much secretion clips.

## Result · 15 December

The owner added a constraint during design.

> In that sense a signal should always deform a volume in some way, and plasticity and elasticity will modulate

Both displacement and question apply forces to the second cloud. Its
six equal integration steps use the linearized bond law of the matched
source. Elastic stiffness rescales restoring force. Plasticity moves
bond rest offsets toward excess strain, bounded to 6% of initial length.
An incoming signal may cancel another force. No general law about every
signal in Pandora follows. The existing source and other kernels are unchanged.

The [paired recipe](../../mendel/receiver.py) develops two corresponding
point clouds through the prior interpreter. The [receiver](../../volumes/receiver.py)
has one local direction and gain per interior point. These 48 coefficients
and a linear head are trained together offline against agreement labels.
Local displacement drives the shelf field's recurrent cells. There is no
direct path from the question or the first cloud into the final head.
No language model participates. A single fixed interrogation samples
the donor at a time chosen by the test. The donor stays still during
the six receiver steps. This leaves continuous interaction untested.

Six balanced blocks at 60, 200, 450, 950 and 1800 ms teach each seed.
Twelve fresh blocks at 100, 300, 600 and 1500 ms supply 384 judgements per
seed. The same nuisance draws repeat across delays and clouds. Single
means a ridge head on the first field trained at all five training delays.
Fixed contacts use three frozen initial directions per seed with a trained
head. The best reaches 91.4%, 99.2%, 97.9% respectively.

| Test | Paired | Single |
|---|---:|---:|
| Clean exam | 100% | 100% |
| Fresh matched repeat | 100% | 100% |
| Rotate both cues ±15° while holding question fixed | 93.4% | 71.0% |
| Amplitudes 0.11–0.75 | 96.9% | 96.4% |
| Amplitudes 1.3–2.0 | 93.2% | 76.0% |

The paired receiver passed the absolute screen but missed the comparative
bar. The second test used six new blocks per condition. Its rotation
advantage is exploratory. The paired reader has more parameters and
access to raw displacement. A matched-capacity control is still needed.

## Where a signal gets lost

| Frozen intervention | Mean agreement |
|---|---:|
| Clamp the second cloud, disconnect the first, or omit the probe | 50.0% each |
| Reverse the point addresses | 53.7% |
| Mirror lateral displacement alone | 65.2% |
| Two seams or mirror tissue and receptor frames together | 100% |
| Half neighbour mixing | 79.2% |
| Same mixing with displacement norm restored | 80.3% |
| Same attenuation with directions preserved | 99.8% |
| Moderate / severe contact saturation | 88.8% / 50.0% |
| Half / double stiffness | 95.9% / 79.3% |
| Allow rest offsets during the six steps | 99.1% |
| Carry rest offsets into the same / shifted case | 92.0% / 86.6% |

Contact mixing uses the mechanical neighbourhood. It hurts even when
energy is restored. A smooth contact ceiling and the existing tanh in
each cell are separate operations. Replacing tanh with a linear response
without retraining gave 59.6%. This changes both nonlinearity and gain.
The source secretion ceiling did not engage at training amplitudes.
An isolated horizontal input at 1.3 and 2.0 clipped 37.5% and 62.5% of
positive sites. These checks do not identify biological synaptic saturation.
Plastic offsets persist after release, and the shifted-case stress test
shows possible interference. No receiver benefit from persistence yet.

Removing the slowest 12 source modes gave 77.0% against 91.1% for the
fastest 12. Rank by training-set logit change per displacement removed
and cut the top 12 for 69.9%, bottom 12 for 76.1%, random 12 for 69.8%.
These cuts differ in energy. We have evidence for a distributed spatial
readout, no clear special mode subset. The next comparison should match
removed energy and train with cross-talk before inferring a need for insulation.

The [prior report](volume-tuning.md) now uses binary decisions for the
information statistic. Agreement changed from 0.664 to 0.616 bits in the
first volume. The clean paired reader gives one bit on balanced trials.

## Reproduce

Use fresh directories. The local browser lab reads the saved first block
and recomputes all 32 responses as its controls change.

~~~powershell
$env:OPENBLAS_NUM_THREADS='1'
python -B -m pandora.receiver_cases spawn/local/new-cases
python -B -m pandora.receiver_school spawn/local/new-cases spawn/local/new-heads
python -B -m pandora.receiver_exam spawn/local/new-cases spawn/local/new-heads
python -B -m pandora.receiver_exam spawn/local/new-cases spawn/local/new-heads --verify
python -B -m pandora.receiver_transfer spawn/local/new-heads
python -B -m unittest pandora.test_receiver pandora.test_tuning pandora.test_strain
~~~

[Saved readers](../../volumes/results/receiver_01) ·
Interactive lab (original reference `../../docs/energy/tuning.html#receiver`)
