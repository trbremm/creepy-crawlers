# When should a new roll revise a memory?

Simulation lead, 19 December. Start at e8169ef57. Predict lower next-roll squared
error than the best constant update on fresh seeds of both Compass profiles,
retain the field across restart and test for a change in steering after sleep.
A recurring schedule might let the animal guess the next level from its
absolute response. A single slip might look identical to a durable change.

## Lookup and reuse

L32 and L36 prompted separating sensory preprocessing and evaluator information.
Reuse Compass Arena's short-roll profiles, Cord priority, Kraken pressure in the
first baseline and Voice axial pulse paths in the field readout. Mendel validates
the experimental cards. No physical commands, private histories or outside model.
All measurements below come from simulation.

## Three attempts

1. A delayed pressure gradient on peak response lost to constant updates on both
   bodies across development seeds 11, 23 and 37. See python -m pandora.context_probe.
2. Store three successive maximum distances from the start of each roll divided
   by delivered full-power seconds. Raw next-value pressure trained on a repeated
   staircase looked promising within schedule. On randomized new levels its pooled
   error was 40.55% worse for Yin and 26.99% worse for Yang. Relative coordinates
   alone also gave mixed exploratory results. See python -m pandora.return_probe.
3. Teach the field how much the next response tends to differ from the latest one.
   Train on 200 randomized blocks, alternating discrete and continuous response
   draws, including single disturbances. Freeze the field and clear pending history.
   Test 120 blocks per condition. Training amount, diversity, kernel and target
   changed together. These results credit the combination.

A hand-specified sparse 32 cubed field stores local activation mass, next
difference and signed credit. Neighbouring cells share a Gaussian input.
The next roll rewards the latest reading relative to the preceding reading
by normalized squared error difference. The two readouts share addresses.
The scalar forecast is diagnostic. The separate credit readout changes the
rate at which the existing direction traces accept a new observation.
The address encoding, update equation, three-sample span and coupling are
supplied. Voice carries the readouts. This does not establish that the wave
dynamics alone discovered the rule.

## Frozen open-loop assay

Run python -m pandora.return_probe --tide. Random headings and sample intervals,
a nominal 190 ms full roll and first 600 ms of sampled response in a large arena.
The examiner changes the displacement kernel and keeps the labels. Each profile
uses seeds 331, 419 and 557 with test offsets 10000. Familiar levels are
0.7, 1 and 1.3. Held levels are 0.79, 0.93, 1.14 and 1.22 within the training
range. Slip levels are 0.65 and 1.35. After 21 warmup samples choose the best
of 101 exponential rates on each test itself. Pool squared errors before
computing percentage reduction. Positive is better.

| Profile | Levels | Predictions | Field | Duplicate middle over oldest | Vent |
| --- | --- | ---: | ---: | ---: | ---: |
| Yin | familiar | 6531 | 5.53% | 2.19% | -16.64% |
| Yin | held | 6327 | 5.30% | 5.83% | -22.91% |
| Yang | familiar | 6605 | 9.49% | 6.47% | -10.66% |
| Yang | held | 6510 | 12.22% | 12.54% | -17.77% |

All twelve field comparisons won. The oldest coordinate helped on familiar
levels but slightly hurt on held levels. Held mean credit after a durable
change versus a slip was +0.275 versus +0.016 for Yin and +0.481 versus
-0.017 for Yang. These conditional means cannot prove identification at onset.
