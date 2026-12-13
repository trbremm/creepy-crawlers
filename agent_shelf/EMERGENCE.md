# The wrong answer between two right ones

Give a frozen network **001** or **010**. Both contain one positive cue.
In two trained clouds, either history led to the right final answer on
all 4,096 fresh continuations. Replace their 24 internal values by the
coordinate-wise average and **every continuation fails**.

In seed 442 the average still says odd, with a large positive score of
8.57. Append either cue and the answer remains correct. Append any two
cues and all four answers are wrong. This is a useful test for an autonomous
designer that wants to compress two apparently interchangeable states.

![Measured survival of odd and even histories under mixing](emergence/sheets.svg)

Each panel is a sheet through a 24-dimensional state space. Its corners
are the frozen states after four actual histories. Move horizontally to
mix each row, then vertically to mix the rows. The centre gives all four
histories equal weight. Colours show the fraction of correct answers
after 29 additional cues. The sheet between the corners is an intervention.
Ordinary inputs need never take the network there.

The orange bands led us to the midpoint on the upper edge of the odd
panels. We chose the example on 128 continuations and tested it again
on 4,096 new ones per seed. The two selected networks are striking cases,
and the other four show how much results depend on training.

| Seed | 001 correct | Midpoint correct | 010 correct |
|---|---:|---:|---:|
| 442 | 4096 | 0 | 4096 |
| 443 | 4096 | 4026 | 4096 |
| 444 | 4072 | 14 | 4067 |
| 445 | 4060 | 966 | 4060 |
| 446 | 4096 | 0 | 4096 |
| 447 | 4096 | 3048 | 4096 |

The regions preserving the answer on these trials are nonconvex in the
two selected models. An unsuccessful straight line leaves open whether
a curved path connects the successful regions.

## Did conditional reversal develop?

The [earlier cube experiment](PRIMITIVES.md) showed why a one-bit reader
needs conditional reversal to track parity. Here a network sees a sequence
of signed cues and learns from **only the final odd or even answer**.
There is no intermediate parity loss, gate instruction, feedback from the
answer or decoder trained afterward. Zero is presented as a negative cue.
The desired behavior is to keep the current answer on zero and reverse it
on one. The network has 24 continuous states, so success does not imply
a literal one-bit circuit inside.

Two scout seeds (440 and 441) solved the short binary words in every
nonlinear arm but degraded on longer ones. We kept both runs and compared
six further paired seeds (442 through 447) below. All rows use the frozen
trained readout. Accuracy is averaged over starts.

| Arm | Lessons | 10 cues | 14 cues | 32 cues |
|---|---|---:|---:|---:|
| Linear, 10 incoming | 2–5 | 50.0% | 50.0% | 49.8% |
| Local, 4 incoming | 2–5 | 71.5% | 61.7% | 51.3% |
| Local, 10 incoming | 2–5 | 78.3% | 67.4% | 52.5% |
| Rewired, 10 incoming | 2–5 | 81.5% | 71.2% | 53.6% |
| Local, 10 incoming, mixed | 2–10 | 99.97% | 99.8% | 97.8% |
| Local, 10 incoming, staged | 2–10 | 100% | 99.998% | 99.7% |

We tested every unit-amplitude word at lengths 2 through 10 and 14, then
4,096 sampled words at 32 per seed. The short school missed the 99% transfer
prediction. All six staged and four mixed starts cleared 99% at both 14
and 32. The staged mean advantage at 32 was 1.93 points with paired
standard error 1.66 points. Three ties, one 10.18-point win and two
smaller wins leave the benefit of ordering uncertain. Only staged versus
mixed holds every training example and the number of recurrent ticks fixed.

For staged models, every nine-cue prefix followed by zero preserved the
answer and every one reversed it. Inserting six zeros or six ones between
a three-cue prefix and a two-cue suffix preserved correct behavior on all
32 combinations per insertion. Moving the frozen output to a side tracker
(initial side followed by 29 indications of crossing a seam) gave 99.85%.
This reuses the same mathematical relation. Transfer to unrelated functions
is open. The result also depends on input scale. Uniform magnitudes from
.75 to 1.25 gave 98.2% at 32, while weak magnitudes .35 to .65 gave only
62.5% at ten.

## Which geometry appeared?

We considered two different tetrahedra. One consists of four histories
with the same final answer. The other uses four mean responses grouped
by prior parity and the arriving cue. We computed volume from the Gram
matrix of three edges in the full state space. Quality is six times the
square root of two times volume divided by the cube of RMS edge length.
A regular tetrahedron scores one. We required quality at least .8 and
edge coefficient of variation at most .2, for both quartets when applicable.

* **Activity.** Both history quartets met the criterion in six of six
  staged clouds, including after averaging 64 amplitude variants per word.
  Their mean lower quality rose from .499 to .849. Four of six transition
  tetrahedra met the criterion. However the true parity split ranked first
  by lower quality among 35 balanced partitions before training and
  averaged rank 11.8 afterward. Five of six short local10 clouds also
  passed the history shape test while failing long transfer. Regularity
  alone is a poor detector of the computation.
* **Physical space.** We mapped each history to the centre of positive
  activation above each neuron's own eight-history mean. No staged cloud
  passed either tetrahedron criterion there. We compared with 99 shuffles
  of the positions per cloud. Restoring initial coordinates with learned
  weights and neighbour identities held fixed reduced long continuation
  accuracy from 99.83% to 86.89%. Moving the points changes link gains.
  The intervention does not isolate a special spatial pattern.
* **Populations.** All staged starts had groups with opposing preferences.
  Replace six units (three most selective in each direction on length four)
  by their values from an opposite-parity three-cue history. The final
  answer after two further cues changed 24.5% of the time versus 23.8%
  for 64 substitutions matched by RMS activity bins. No convincing evidence
  singled out those units as the mechanism.

## What survives a change of state?

For each seed we continued each of eight real states with the same 512
suffixes. In staged networks, same-parity states agreed 99.89% of the time
and opposite-parity states disagreed 99.65%. Replacing the eight states
by two parity averages retained 95.1% accuracy, one global average gave
50%, and a one-time Gaussian perturbation with standard deviation .3
gave 99.46%. Different perturbations have different sizes.

A separate comparison matched displacement length per history. Moving
75% toward the odd mean yielded 80.4% correct versus 91.4% moving equally
far in random directions. At 100% the ordering reversed (90.6% versus
82.4%). We used 256 new shared suffixes per seed. Random displacements
were unclipped and can exit the usual tanh range. The risky region can
lie partway to an otherwise useful average.

**Design implication.** Before merging two learned states, try the actual
replacement with shared future inputs. Matching the current output, one
transition or even the behaviors of the two original states does not
establish that their average is a safe replacement.

## School and replay

This is an isolated research model inspired by the lab's tanh recurrence.
Each of 24 random points in the unit cube has a trainable displacement up
to .15 per axis. Neighbours are chosen at initialization. Each weight is
a learned signed gain times exp(-1.6 times squared distance). The shuffled
control exchanges sources while retaining in/out degrees and the original
distance slots. Each point hears the cue with its own learned coefficient
and bias. One synchronous update per cue starts from zero. The output is
a learned affine scalar. No fixed tetrahedron, parity gate or update rule
for a parity bit was installed. Point count stays fixed.

All starts received 800 Adam updates at .025, 64 examples per update,
logistic terminal loss and gradient clipping at one. The short arm cycles
lengths 2–5. Staged batches use uniform lengths 2–4 for 200 updates,
2–7 for 200, then 2–10 for 400. Mixed shuffles those same batches.
Incoming links count 96 or 240 logical transmissions per cue. The code
uses dense matrix operations. These are connectivity budgets, not measured
energy. No density sweep, continuous resampling, live animal or ready part
claim. The linear arm uses the same wiring without tanh.

From the repository root, the first test uses only Python and replays
the two-step failure with independent scalar arithmetic. The remaining
commands use CPU PyTorch. The frozen runs used PyTorch 2.6.0.

~~~text
python -m unittest agent_shelf.emergence.test_reversal
python -m agent_shelf.emergence.edge
python -m agent_shelf.emergence.assay
python -m agent_shelf.emergence.transfer
python -m agent_shelf.emergence.sheets
python -m agent_shelf.emergence.plot
~~~

To retrain, run the three commands below in a separate checkout if you
want to preserve the saved weights. They overwrite the local checkpoints.

~~~text
python -m agent_shelf.emergence.school --scout
python -m agent_shelf.emergence.school
python -m agent_shelf.emergence.long
~~~

[Scout](emergence/scout.json) · [Short checkpoints](emergence/replication.json)
· [Long checkpoints](emergence/long.json) · [Measurements](emergence/measurements.json)
· [State swaps](emergence/transfer.json) · [Grids](emergence/sheets.json)
· [Fresh edge check](emergence/edge.json)
