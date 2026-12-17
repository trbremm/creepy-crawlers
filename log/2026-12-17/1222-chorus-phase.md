## 2026-12-17 12:22 — Can the earlier beat survive a common ending? (#608)

Prediction from caeafba7. Lookup river branching offered a selector,
not a phase probe. Reuse L233's Chorus replay and the question in
[the river study](https://github.com/trbremm/creepy-crawlers/blob/334b2335/log/2026-12-17/1211-question-rivers.md).
What distinction survives before and after combining signals?
These are parallel observations, not identified river paths.

Move eight earlier beats by −4 or +4 ticks with identical signs,
then give both histories two identical beats and silence on the pulse
port. Also move just the last of the eight. Use matched continuations.
I expect phase history to be more recoverable from separate sites
than the mean, but no sustained travelling beat.

Fit a fixed projection from the difference in absolute activity at
the two beat phases during earlier regular stimulation. Look for its
reversal eight ticks apart during silence. Require positive early-minus-
late history contrast at +12 and +28 after the common ending and
negative at +20 and +36, all four mean directions and at least 5/6
assignments each. Require larger mean alternating contrast than the
one-shift control in both cycles. Check a driven cycle on fresh inputs.
Separately ask whether the two histories remain distinguishable with
a new projection fit for each delay. That observer is given elapsed
time. It cannot establish an echo. All probes offline.

Before a follow-up, boards 121–123 gave about 54% phase ranking
at sites vs 49% after averaging, without sustained reversal. Return
to L233 and Boundary's two paths. On fresh 124–126, draws 13/14,
fit the same separate time probes. After the last common beat
exchange pressure and load between paired continuations, leaving
site activity in place. If feedback carries the distinction, expect
the ranking to reverse. If activity carries it expect above half
despite exchange. A near tie leaves the source unresolved.

### The driven phase was clear. It did not repeat reliably.

At 300 observed sites the fixed probe separated the two phases
by +4.666 and −4.680 during stimulation, with the expected direction
on all six assignments. After two shared beats, its early minus late
response in silence was tiny and missed the predicted reversal.

| Ticks after final pulse | +12 | +20 | +28 | +36 |
|---|---:|---:|---:|---:|
| Eight beats shifted | .00112 | −.00017 | .00315 | .00241 |
| Expected direction, out of six | 4 | 4 | 4 | 1 |
| One beat shifted | −.00147 | −.00039 | −.00209 | −.00127 |

Neither spatial half, mean absolute activity nor the existing pooled
lag-16 reader passed either. This samples two phases per cycle. It
does not exclude waves at other delays, speeds or spatial orientations.

### The apparent advantage before averaging did not replicate

Which paired member had the earlier train? Chance is 50%. With a new
direction for each delay, boards 121–123 averaged 53.86% across the
four silent probes from separate sites, 52.95% and 53.69% from the
two halves, 49.44% from their overall mean and 48.91% from the reader.

| Fresh boards 124–126 | +12 | +20 | +28 | +36 | Overall |
|---|---:|---:|---:|---:|---:|
| Sites | 53.99% | 51.74% | 47.74% | 47.40% | 50.22% |
| Feedback exchanged | 53.99% | 50.69% | 48.61% | 47.05% | 50.09% |
| Mean | 51.91% | 50.35% | 50.35% | 50.69% | 50.82% |

Only two of six fresh site assignments averaged above half. With
no reliable distinction to move, exchange cannot locate its carrier.
Pulse load multiplies zero in silence and fast load is shared, so the
effective intervention is the pressure swap. The earliest site probe
was 54.86% then 53.99%. Treat this as a lead at one delay, not a
repeated beat. Next vary the number of common ending pulses from
zero to two to ask when earlier phase stops being recoverable.

### How to rerun

From the repository root with OPENBLAS_NUM_THREADS=1, NumPy 2.5.4

    python -m pandora.chorus_phase
    python -m pandora.chorus_phase_fork
    python -m unittest pandora.test_chorus_phase pandora.test_chorus_echo pandora.test_chorus_irregular pandora.test_chorus_rhythm pandora.test_chorus_return

[Probe](../../pandora/chorus_phase.py), [rows](../../chorus-arrow/phase.json),
[fork](../../pandora/chorus_phase_fork.py), [fresh rows](../../chorus-arrow/phase_fork.json).
Fourteen tests passed. Each board uses both port assignments and
the original Mendel recipe and live Boundary. Reset each trial.
Each draw contains 96 pairs with identical fast stream, pulse signs
and noise within pairs. Pulse height 4 at ticks 16 through 128 by
16, shifted as above, followed by ticks 144 and 160. Fast and noise
continue. Draw 11 fits, 12 tests. Negative offsets −52 and −44 are
the two driven probes relative to 160. The one-shift arm has not
diverged at those probes. No switch, feedback from readers or hive.

For each observation take absolute values. Split sites at x=.5 for
the spatial comparison. Project onto the normalized difference
between driven early-minus-late vectors at the two offsets. For
ranking instead use the fit mean early-minus-late vector at the
same delay, awarding half for ties. Draws 13 and 14 repeat ranking
only on fresh boards. Keep the ranking directions fixed during
exchange. These paired tests share boards, trials across delays and
inputs across wirings. They do not measure autonomous event detection,
map physical tributaries or establish a live creature capability.
