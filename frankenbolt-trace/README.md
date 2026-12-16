# What outlasts a harmonic pulse?

[Prediction](../log/2026-12-16/0000-t1-phase-trace.md) | [State swaps](../pandora/phase_trace.mjs) | [Results](results.json) | [Encoder check](../pandora/phase_encoding.py)

The same validated stem received one altered pulse. The past side's higher modes rotated by 45 degrees in space. All later pulses, sensory input and motor copies remained identical. After four samples, separate control copies inherited only the shifted activation, transmitter levels, coordinates or the last two together. Unmodified restarts exactly reproduced control requests.

The three simulated histories reproduced the original 1,500 stem requests exactly. Two earlier physical recordings, octet shoebox 04 and 05, supplied fixed tilt-corrected accelerometer readings and encoded motor copies. The new brain generated its own pulses during replay. It integrated the measured packet intervals while the imagined branches and tissue kept the original model step. The physical clock and the twin clock differ. Compare by sample count. No measured velocity reached the stem. No physical commands were sent.

## A change in what carries the response

Each number below is the error of the transplanted response relative to the full change, pooled Euclidean norm across trials and both axes. Smaller is closer. 100% is the error from predicting no change.

| History and sample offset | Activation only | Transmitter only | Geometry only | Transmitter and geometry |
|---|---:|---:|---:|---:|
| Twin +4 | 6.7% | 100% | 99.5% | 99.5% |
| Twin +25 | 99.9% | 11.0% | 89.8% | 2.6% |
| BOLT replay +4 | 9.5% | 100% | 101% | 101% |
| BOLT replay +25 | 100% | 11.5% | 89.5% | 3.0% |

A small residual moves through the slower material state. At +25 the median request difference was only 0.000020 mm/s in 54 twin probes and 0.000031 mm/s in the 11 BOLT probes with enough remaining samples. This is a fading trace. The experiment does not establish a learned preference.

Across 13 BOLT replay pulses, 9 of 39 paired command samples at offsets 1 through 3 changed encoded heading. No speed code changed. At offsets 4 through 99, zero of 936 available comparisons changed either code. The comparison uses the 12-unit ceiling and gain 936, with a common heading placeholder when stopped. Windows overlap and are not independent trials. Real movement could change subsequent inputs.

    python -m pandora verify frankenbolt-trace
    python -m pandora.phase_encoding
