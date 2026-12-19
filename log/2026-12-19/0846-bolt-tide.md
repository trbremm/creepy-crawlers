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

## The ambiguous first roll

Run python -m pandora.tide_match with the flags below. Each of 80 trials per
seed and body branches after exactly eight familiar rolls and one changed roll.
One branch stays, one reverts. The reader is frozen and restarted at each
trial. Both receive the identical measured prefix. The script asserts
identical outputs through that prefix. No predictor can identify the branch
then. Score the next response after observations nine, ten and eleven. The
pooled baseline picks one best rate over the three decisions per test.
Individual rows also have their own stronger retrospective rate.

- Default, seeds 641, 673, 709. Mixed training lost 26.10% and 64.52% pooled.
- --retrain, seeds 811, 829, 857. Training on 500 ambiguous blocks still
  lost 9.24% and 8.53%. Each block introduced a new baseline too.
- --relative, seeds 911, 941, 971. With 220 blocks the three coordinates
  now encode absolute pairwise differences. Each site accumulates the squared
  change and its product with the following correction. Their ratio estimates
  the fraction of a change that reverses. This local regression rule is given.
  The coefficients are learned. After the second observation the field won
  5.97% and 10.70%, after the third 11.97% and 15.46%. Every seed won both.
  The first prediction cost enough to lose 2.37% and 2.59% pooled.
  Add --control for the original residual reader on exactly the same data.
  It lost 12.47% and 15.88% pooled.
- --relative --continuous, seeds 1103, 1123, 1151. Carry the last physical
  response level into the next training block. This removes extra permanent
  changes at arbitrary block boundaries. Add --reset to put them back using
  the same draws and test sequences.

Continuous training won all six pooled tests. With 240 paired trials per
body it cut error by 9.17% for Yin and 11.83% for Yang. Reset training lost
2.33% and 1.27% on the same sequences. Duplicating the middle roll over
the oldest during readout lost 20.42% and 28.86%. That intervention breaks
the learned address, so it cannot rule out a separately trained shorter reader.
The continuous first prediction still lost 2.76% and 5.18% against a rate
chosen specifically for that moment. Second gains were 1.18% and 3.81%,
third gains 2.77% and 8.12%. The pooled comparison rewards adapting across
moments. Carrying the level also changes dwell times and the frequency of
changes. This leaves the precise cause open. No autonomous discovery of a
surface identity or general advantage over other adaptive methods is implied.

## Moving bodies

Run python -m pandora.tide_life. Use the first successful Tide card, without
pretraining, in the small arena with a changing response every six seconds.
Each hemisphere learns from its own completed movements. The exposure window
here ends at feedback and can differ from the open-loop window. After 36
simulated seconds and a normal dream, preserve all four learned fields,
clear short histories and replay another 24 seconds in a separate process.
The recorded summaries, active angles and first hemisphere readings matched
the uninterrupted worker in all six cases. Then remove only learned sites at
dawn and allow relearning. Four of six changed travel to four decimal places.
Yin occupied 5, 4, 5 tiles in both conditions. Yang occupied 12, 6, 12 with
the field and 14, 14, 9 after erasure. Maximum angle differences compare
ordinal moving frames, which can get out of step. Two Yin runs differed by
less than one degree. This isolates an influence on decisions. It cannot
establish better navigation or a benefit of sleep over rest. The subsequent
relative reader has only been tested on fixed roll sequences.

Synthetic aggregate records are under pandora/results. Run python -m pandora.tide_check to audit counts and summarize them. The next check is
to measure the relative reader during self-chosen turns against an erased
twin, including slips near walls. Hardware and the ongoing long dream run
remain unchanged.
