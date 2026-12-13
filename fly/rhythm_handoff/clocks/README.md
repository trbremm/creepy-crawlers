# Two wants learn when to update

![Three frozen clock pairs sampling identical changing inputs](../../../docs/volume/want-clocks.svg)

[Predictions](../../../log/2026-12-13/0005-prediction-for-locally-learned-want-rhythms.md) and [results](../../../log/2026-12-13/0009-local-clocks-develop-unequal-update-rhythms.md). Synthetic signal lead. The flight controller is unchanged.

## Try a pair

From this directory, create one pair at the start of a stream. Call each clock exactly once per tick. Values are signed deviations in [-1,1]. The return values are the held signal and a flag indicating a sample. A sample can repeat a value.

    from oscillator import load_pair
    a, b = load_pair(2)
    for want_a, want_b in [(0.3, 0.3), (0.3, 0.3), (-0.2, 0.7)]:
        print(a.step(want_a), b.step(want_b))

Seeds 1 through 3 are all available. Pass mixed=True for the follow-up school. No clock sees the other input, current phase of the carrier, or a switch cue. The oscillators draw on the same tick source. Only their phase and recent local change history persist. They start with one sample each.

## What was learned

At each tick compute d, the absolute change in this want, and h, the trace .875 times its previous value plus d. Advance a phase accumulator by sigmoid(bias + onset*d + memory*h). Each wrap samples the want. Hold it otherwise. The four learned parameters per channel set initial phase via sigmoid, bias, onset and memory. The clock architecture, trace decay and sample-and-hold operation are supplied. Timing differences receive no explicit reward. There is no penalty for repeated updates.

school.py optimizes two clocks jointly by evolutionary search. Each of three independent runs uses 20 generations of 20 candidates. Five survivors and a Gaussian proposal generate the next population. The winner of the final training batch is frozen. Each generation uses nine fresh 80-cycle sequences across three drift schedules, including random, smooth and independent inputs. Prefix lengths vary from 25 to 44 cycles. A single loss measures mean squared error against both current wants over the full stream. A vectorized analogue simulator is checked against the existing receiver every generation. It initially failed a sign check on channel B and was corrected before any reported training. The original school uses aligned changes. The follow-up delays changes by zero to three ticks in half the training episodes. Its target is the cycle mean.

## What was tested

The deployed replay uses the [nonlinear Pascal tree](../modes/README.md), the [frozen geometric phase receiver](../locking/README.md) and all three nominal-density twoway counter checkpoints. Eight ticks make one cycle. The 128-cycle tests use the same drift schedules as the preceding experiment. The two channels begin with 40 cycles of shared input in the random and smooth panels. They become independent for 88 cycles. The independent panel uses independent inputs throughout. Clocks continue across that boundary. Only the early reference gets the boundary to stop its fixed four-tick delay. On jittered panels the first independent cycle starts on time for matched scoring.

results.json uses seeds 81201 to 81236. The controls include immediate writes, four-tick delay, early delay, untrained initial clocks, exchanging clock weights, forcing the two inputs onto either one event train, removing local changes from the rate and rolling events by three ticks. The shared-event intervention reuses one clock's events on both channels. transfer.json uses 97021 to 97044 with paired aligned and jittered versions. Shifted and evenly spaced controls match pulse count for each channel using the full episode. They are retrospective controls. final.json uses fresh 153201 to 153236 and compares the two frozen schools. Its shifted and even controls apply to the mixed school.

Each row's analog and s1 through s3 vectors give whole, prefix and suffix mean squared error, then suffix error against interchanged targets and the fraction choosing the larger signed want on the suffix. Output ties score half. A swap requires lower interchanged error in at least two of three checkpoints. This is an episode-level diagnostic. summary.json and final-summary.json pool mean squared errors before taking the square root. Interval is stream ticks per sample, including the initial sample. Age is ticks since the last pulse. Changes excludes the initial sample. All streams share simulator ticks, and no live creature is choosing needs here.

## Reproduction

Use Python 3.13, NumPy and CPU PyTorch 2.6 in a copy alongside the same sibling modules. Run python verify.py for the saved results and an end-to-end counter replay. To regenerate everything run these commands in order.

    python school.py
    python replay.py
    python transfer.py
    python report.py
    python school.py jitter
    python final.py
    python render.py
    python verify.py

The first three training starts and all mixed starts are reported regardless of performance. The shared counter densities were checked in the prior modes experiment. No new density or compiler claim is made for these scalar clocks.
