# What should a designer refuse to forget?

> Keep following the light unless something gets in the way.

The light is visible and the path is clear. Two creatures follow it. Only one
has stored the bearing. Switch off the light. Can a later designer still choose
whether the creature should go on?

**Seed 2** gives an example. Cut the wire from site 5 to site 4, the choice
that maximizes the loop zeta score. The three outputs can now say (-1,0,0)
both when the bearing was stored and when it was absent. Even a perfect reader
given today's visibility and told about the blackout cannot decide whether to
follow from memory. Cut 2 to 3 instead and those messages separate. All five
cuts tied for most information kept every tested future question answerable
on this seed. This example was picked after the sweep.

There are two different unknowns here. An instrument can establish whether
the bearing was stored. Only the owner can settle whether to use it.
Among the [four candidate policies](LEAVES.md), ask about two situations.

1. The light is hidden, the path clear and the bearing available. Continue?
2. The light is visible, the path blocked and the bearing absent. Continue?

Each answer halves this particular set and together they isolate one reading.
Both initial visible, clear situations above get unanimous answers. Under a
uniform independent policy prior, even perfect world sensing gives zero bits
about that choice, while these two answers give two bits. An answer like
"detour" expands the vocabulary. The binary model has no such action.

## Choosing a change before learning the future question

This is an isolated synthetic experiment. The immediate job, seeing the light,
has its own perfect wire. The score asks how many policies a future reader
could implement from that wire and a delayed signal. The following are means
out of four on 128 networks, after fresh amplitude variation. Each column
starts over from the original network.

| Selection rule | Move inputs | Tune gain | Cut one edge |
|---|---:|---:|---:|
| Uniform within the menu | 1.85 | 1.77 | 1.80 |
| Radius nearest one | 1.85 | 1.90 | 1.93 |
| Largest log loop zeta at 1 | 1.85 | 1.66 | 1.69 |
| Same at 0.95 | 1.85 | 1.69 | 1.68 |
| Output entropy given visibility | 2.19 | 2.09 | 1.85 |
| Worst noise-adjusted pair margin | 2.16 | 2.12 | 2.09 |
| Information about the world given visibility | 2.15 | 2.38 | 2.36 |
| Best in hindsight for this count | 2.44 | 2.58 | 2.65 |

The loop scores tie exactly across input placements because the recurrent
matrix stays fixed. Radius near one helped modestly with gains and cuts.
The three leading routing averages are close. On all 127 Boolean questions
up to complement, information kept 35.5, 40.9 and 44.4 available respectively,
against uniform 19.5, 19.0 and 20.1. Gains and cuts selected by information
improved four-policy breadth over uniform by 0.61 and 0.55 with paired standard
errors 0.063 and 0.072 across seeds. Costs here count edits. Information
requires probes, while the spectral scores only inspect weights.

**Which distinctions deserve the capacity?** Scoring only pairs that differ
in memory raised availability of the remember policy from 47% to 84% versus
information routing, while availability of pause fell from 43% to 13%.
These count possible policies. No creature actually decided to pause.
A designer can specialize once the intent is clear.

The winner also depends on the instrument. With coarser quantization, margin
tuning kept 2.13 readings to information's 1.78. With angular jitter the
ordering reversed, 2.16 to 2.40. One extra tick reduced information-selected
cut breadth to 1.67 versus uniform 1.59 (paired SE 0.052). On the next 128
uncut networks, a reader calibrated at three ticks identified the world
on 29.0% of the same four-tick trials where recalibration achieved 63.5%.
Visibility alone gives 25%. A shift in how to read the signal explains
some of the failure. It does not show all the old information survived.

## A veto on pruning

On fresh seeds 128 through 255, recompute the choice after each cut. The
guard vetoes a proposed cut if two worlds distinguishable on calibration
would share a message afterward at either tested delay. It may stop early.
Each delay has its own decoder. Loss means at least one previously available
policy became impossible on the same fresh probes, even if a new one appeared.

| Three successive cuts | Mean breadth at 3 / 4 | Networks losing an old policy at 3 / 4 |
|---|---:|---:|
| Uncut | 1.85 / 1.73 | 0 / 0 |
| Weakest magnitude | 1.77 / 1.80 | 12 / 6 |
| Smallest absolute change in log loop zeta | 1.70 / 1.56 | 21 / 18 |
| Most information at tick 3 | 2.52 / 1.70 | 7 / 26 |
| Mean information at both ticks | 2.37 / 2.35 | 10 / 11 |
| Same with veto | 2.39 / 2.33 | 5 / 5 |

The guard stopped after one cut twice. On the 126 matched complete triples
the last two rows still lost policies on 10 / 11 versus 5 / 5 networks.
The guard changed mean breadth by only +0.02 / -0.02. Its attraction is
continuity of existing abilities. The event counts are small and the guard
still missed losses on fresh inputs. This is a lead for replication.

## Reproduce or change the experiment

From the repository root run

~~~text
python -m agent_shelf.information.criticality
python -m agent_shelf.information.protect
python -m unittest agent_shelf.information.test_criticality
python -m agent_shelf.information.criticality --seed 2
~~~

Compare [single edits](information/criticality.json) and [successive cuts](information/protect.json).
The seed trace lists edges as [receiver, sender]. Inspect fresh worlds 4 and 6
for cut indices 14 and 10. Change the threshold in [criticality.py](information/criticality.py)
or the two delays in [protect.py](information/protect.py) and rerun.

* Each reset pulse puts signed visibility, memory and barrier at sites 0,2,4
  before tanh. Six placements permute these inputs. Three of six incoming
  weights per site are Gaussian, the rest zero. Normalize the matrix to unit
  spectral radius. Iterate h = tanh(g W h) three times, read sites 1,3,5
  as minus, zero or plus with thresholds ±0.18. Eight gains span 0.5 to
  2.1. Default gain is one. Cuts remove one of 18 weights without rescaling.
* Each world supplies a clean pulse and eight independent calibration pulses
  with component amplitudes uniform from 0.55 to 1.45. Estimate conditional
  mutual information by subtracting mean within-world code entropy from
  code entropy given visibility. Margin takes the best coordinate's absolute
  mean gap divided by 0.18 plus both standard deviations, then the worst
  same-visibility pair. Single edits average ties, repeated cuts use the
  first maximum. Scores never receive future answers.
* Test 16 new pulses per world shared across candidates. Separate challenges
  rotate the memory/barrier vector by up to 0.45 radians within its quadrant,
  increase the threshold to 0.30, multiply weights independently by 0.9 to
  1.1, or wait another tick. The last three reuse fresh amplitudes. Rotation
  is a synthetic geometry control. The fixed reader takes the nearest clean
  ternary prototype in Manhattan distance within visible class, lowest ID first.
* The **incidence zeta** from [breadth.py](information/breadth.py) counts a
  goal when its required pairs are a subset of the separated pairs. Two
  worlds separate if their sampled code sets are disjoint including visibility.
  This works even for nontransitive overlaps. A reader can then give every
  sampled code a consistent answer for each known toggle of one cue or none.
  This is an existence test on the sample, with unlimited lookup capacity.
  A separate table test checks it. No extrapolation to unsampled inputs follows.
* The **loop zeta** uses the [ring study](../zeta/loopzeta.py) convention
  -log |det(I - z g W)| at the zero state, flooring absolute determinants
  at 1e-12 after an exact pole. This is a determinant score even outside
  convergence of the loop expansion. Radius one is a local linear criterion.
  Neither calculation establishes a phase transition.

The next test is whether a frozen volume can keep a bearing over a real
occlusion with a changed read time. Check both the old and recalibrated
reader before adding a memory leaf. Nothing here measures LLM internals
or establishes that a volumetric brain works this way.
