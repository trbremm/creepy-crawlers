# Can the Kraken discover a rhythm that keeps plasticity available?

Prediction at a2275400. L231, the material tape and the Cajal observer point to a risk. Fast oscillations can leave smaller traces than clustered samples, but tonic cells saturated in the live test. Pandora growth and lookup gave no complete supplier. Reuse Kraken plastic contacts, material, roaming Cajal and exact live restart. Give each cortical cell three initially silent delayed self contacts and a local reinforcement signal favouring current activity and penalising squared elastic strain. Predict fewer saturated sites and greater fluctuation with learning than with the same exploration frozen. Reject a rhythm explanation if lower activity or changes in mean explain the result. Expect early writes may be irreversible. No reward for a frequency, direction, food location or motor output.

Test one uninterrupted upbringing, matching noise with updates disabled, then replay only learned connections without exploration in a fresh body and compare to no added connections. The latter is a diagnostic of acquired weights, not a second childhood. Count near-limit rest, activity, motor work, usable writing in both directions and travel separately. Reorder identical values in fixed replay. Check Cajal's chosen sites against frozen and random probes on withheld windows. Keep old material unchanged.

Follow-up after seeing the live training arms only. All three live runs had fewer sites at the strict limit than the old parent. To test whether the actual addresses of the learned weights matter, rotate the three delays within each cell in both directions. This preserves weight values and response to a constant history. I expect at least one rotation to undo part of the effect. Compare after 16 s, measure sign changes and RMS on the last eight. Count available writing separately because just below the limit might be almost useless.

## Reproduce

From the repository root, with Node and NumPy, use unused directories OLD and NEW. The original material-v1 tapes supply the parent. The browser has the same settings for seed 11. Select Learn from strain, then Restart with exploration only to disable credit. This selector runs the new circuit alongside the previous glands and always starts in arms-only water.

    python -m pandora.kraken_material OLD
    python -m pandora.kraken_rhythm NEW
    python kraken/rhythm_report.py NEW OLD
    node kraken/rhythm_swap.mjs NEW 0
    node kraken/rhythm_swap.mjs NEW 1
    node kraken/rhythm_swap.mjs NEW 2
    python kraken/rhythm_film.py NEW

The optional film uses Pillow, imageio-ffmpeg and Windows Segoe UI. Small records, weights, visits, comparisons and movie live under kraken/results/rhythm-v1. The raw double tapes and positions regenerate with the commands above.

## What was supplied

Pandora uses Mendel to validate a child of the saved elastic and plastic genome. The extra three local contacts per original cell start at zero and return that cell's own last three outputs to its input, with delays of 20, 40 and 60 ms. During learning they receive independent signed perturbations of magnitude .48, held for a locally drawn 5 to 9 ticks. Credit is .18 times squared activity minus squared strain (bend minus rest). After the interval, each weight adds .8 times its perturbation sign times the difference between average credit and a running baseline. Each is bounded to plus or minus three. This is a supplied local reinforcement mechanism. The desired frequency, phase, weight sign and motor output are unspecified. The creature has no saturation counter or access to Cajal. Retain the old material law without centring or changing the threshold.

Study three paired scenarios (seed and radians 11/0, 29/+.37, 47/-.29). Each 56 s swim has body feedback. The matched no-credit copies generate exactly the same exploration sequences but keep new weights zero. Read-only copies inherit just the acquired contacts in fresh bodies with no new perturbation or update to these contacts. Prior forms of plasticity stay enabled in all conditions. Assert identical state over 50 steps across restart, including local random generators. No jet or network calls.

Saturation means absolute rest at least .34999, cap .35. After settling bend to rest, probe two copies with separate 400 ms loads +1 and -1. Count sites that can still move rest by more than .02 in **both** directions. This is writing capacity, not recall. Reproduce the live rest vector in a separate Python recurrence. Shuffle whole population samples within each second, or sort each cell's values within the second, retaining every value, mean and RMS. These are isolated writer tests. Sorting deliberately disrupts intercell relationships. Last-eight-second spectra use pooled centred power with 50 Hz sampling. A peak at 25 Hz means alternating steps at the numerical limit. No inference of a continuous 25 Hz biological oscillator.

The original Cajal observer has three independently permuted maps and sees spans over ten samples. Reward a span above .25 for 180 choices. Compare the next 60 against frozen and random choices. Inspect the favourite address from these 60 over the final withheld 400 ticks. The film uses the first viewer of layout zero. Offline analysis has access to full recordings, Cajal has no saturation labels.

Additional prediction after initial replay. Reordering the entire learning history preserved more capacity than the recorded order, so the exact sequence was not optimal. The late population peak sits at 25 Hz. Test its timescale separately. On fresh tissue play the last eight seconds eight times versus holding each sample for 2, 4 or 8 ticks and looping fewer times to preserve total time and every value count. Expect less remaining capacity with slower playback. A critical alternative is just the lower signed means of the new signals. The pacing test holds those means constant. This is post hoc and separate from the live arm.

Check for loss of function on the 12 earlier one-food scenes using fresh bodies and acquired contacts, with zero contacts as control. These scenes did not determine the new learning rule. Predict the motor mantle still supports a majority of half-second contacts given its weak cortical readout. This is not a test of foraging.

## Results

Numbers in layout order 0, +.37, -.29. See kraken/results/rhythm-v1/report.json. The original parent reproduced its rest map from its saved tape. The new runs passed the restart test. All conditions used one lineage, the three seeds vary with layout. They are paired examples, not independent evidence across genotypes.

| Condition | At limit | Can still write both signs | Late strongest bin |
|---|---|---|---|
| Material parent | 210, 211, 210 | 46, 44, 45 | 9.625 Hz |
| Same exploration without credit | 232, 226, 226 | 24, 28, 28 | 9.625 Hz |
| Learning during the swim | 85, 71, 75 | 130, 107, 116 | 25 Hz |
| Fresh copy with learned contacts only | 21, 26, 30 | 186, 171, 171 | 25 Hz |

By one second the learners had 164, 175 and 172 cells at the limit. They recovered many sites while the body remained active. Late RMS rose from .857–.859 without credit to .939–.944 with learning. The mean absolute per-cell bias fell from .702–.717 to .113–.144 and the fraction of successive samples of opposite sign rose from .084–.099 to .609–.682. The dominant peak accounts for 55–73% of centred power and lies exactly at the discrete alternation limit. This looks like a route around strain afforded by the simulator clock. There is no demonstration of flexible tempo selection or generalisation to other update rates.

Cajal's active probes found a span over .25 on 535/540 choices, versus 451 frozen and 468 random. Exploration alone gave 387, 184 and 212. Five of nine learned-swim favourite addresses peaked at 25 Hz in the final withheld window. The movie's first viewer chose lobe 1 cell 31, whose strongest late frequency was 15.375 Hz. This is a local example. Cajal found fluctuations while the independent audit found the population peak. No observer was given a location or preferred beat.

### A limit to the explanation

Shuffling snapshots within seconds actually raised the live tapes' available counts to 191, 172 and 195. For the fresh copies with learned contacts the same intervention lowered the counts slightly to 180, 168 and 168. The intact ordering was not necessary for the improvement. The distribution of activity changed too.

Run `python kraken/rhythm_pace.py NEW`. On the late live tapes, slowing by factors 1, 2, 4 and 8 gave 197/189/186/208, 186/166/168/188 and 201/196/188/205 available sites. The half-speed comparison supports a contribution from timing. The slowest comparison reverses it in every layout. Bipolar activity can also move an existing resting offset back toward zero. The test only measures the final state. A blanket claim that faster is better fails. Next test a change of integration timescale with the physical delays held fixed, tracking time spent near the limits as well as end state.

The learner spent more motor work than exploration alone in all three pairs. Net displacement was .649/.441/.474 m versus .560/.420/.737 m with no credit. None ate. Useful locomotion and retained task memory remain open. The browser check at 390 px confirmed weight changes with learning, zero changes with credit disabled, and the previous material and active controls remained available.

For each i in 0, 1, 2 run `node kraken/rhythm_reach.mjs NEW i`. To regenerate the summary chart run `python kraken/rhythm_chart.py NEW` with Pillow and Segoe UI.

All three fresh learned copies and the zero-contact control held 12/12 for at least 25 ticks. This is a preservation check, not an improvement. In the 16 s address test, intact learned delays left 19, 26 and 30 sites at the limit. The two rotations left 38/43/48 and 61/76/44. Every change increased saturation despite preserving each cell's total learned feedback. This supports delay specificity. Rotations also alter activity magnitude and bias, so they do not prove a uniquely beneficial frequency.
