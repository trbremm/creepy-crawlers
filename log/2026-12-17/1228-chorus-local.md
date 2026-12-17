## 2026-12-17 12:28 — Can a local rhythm cross a valve? (#608)

Before running from a8acff4d. I take a local wave to mean a repeating
pattern of site activity with phase tied to the input. L237 suggests
the existing one-way cut. Give pulses only to A. Observe A, B's
direct contacts and the rest of B. Keep fast and noise matched.
Check both physical directions, sever all crossings, and verify that
the source is unchanged and the recipient loses the distinction.

I expect a 16-tick component of absolute activity to follow phase
through the valve under drive. I doubt it continues for two missing
beats. Fit a complex pattern on driven cycles. Rank early vs late
histories on new signs and noise with that fixed pattern. Require
above 60% on average and above half in 5/6 placements per cycle.
For continued rhythm also require beating the last-shift-only control
in both cycles. Compare zero, one and two common final pulses at
equal time since the shifted train and after the last supplied beat.
Do not infer a self-sustaining oscillator from a driven response.

### Timing crossed the valve. One displaced pulse gave a similar tail.

| Where observed | Driven | First silent cycle | Second silent cycle | First silent cycle, only last pulse shifted |
|---|---:|---:|---:|---:|
| Source A | 100% | 75.26% | 49.74% | 73.96% |
| B directly connected to A | 100% | 82.29% | 50.00% | 83.07% |
| B without direct A input | 98.70% | 86.98% | 52.34% | 89.32% |

These are paired phase rankings. Silence here means zero common ending
pulses and the fast input still running. All six placements cleared
chance under drive at each location. Cutting every crossing made the
two B histories identical in every measured coefficient while
preserving A's paired differences exactly. The imposed valve suffices
for transmission. We did not test whether reciprocal links do as well
or whether the tissue learns a direction.

The strongest first silent score was farther inside B. A single
displacement matched or exceeded it. The second cycle missed the
60% threshold everywhere. A delayed response can look like the next
beat. The result supports transmission of timing while driven, without
establishing a free-running wave, a propagation speed or enhanced
memory downstream. Each group has a different number of sites.

### What happens if another beat arrives?

B sites without direct A input, eight shifts. Columns use the same
absolute times, beginning at ticks 137, 153, 169 and 185.

| Common ending | Window 1 | Window 2 | Window 3 | Window 4 |
|---|---:|---:|---:|---:|
| None | 86.98% | 52.34% | 54.69% | 48.96% |
| One at 144 | 88.54% | 55.73% | 52.08% | 52.08% |
| Two at 144 and 160 | 88.54% | 55.73% | 51.56% | 53.12% |

The first fully silent window starts one column later per extra pulse.
Much of the loss already happens without a new pulse. These numbers
give little reason to blame overwriting alone. Next, measure the delay
of one isolated pulse across successive link distances before calling
a later peak a repeated beat.

### Reproduce

    python -m pandora.chorus_local
    python -m unittest pandora.test_chorus_local pandora.test_chorus_phase pandora.test_chorus_echo pandora.test_chorus_irregular pandora.test_chorus_rhythm pandora.test_chorus_return

[Runner](../../pandora/chorus_local.py) and [scores](../../chorus-arrow/local.json).
NumPy 2.5.4, OPENBLAS_NUM_THREADS=1. Seventeen tests passed.
Mendel boards 127–129, both physical orientations of the x=.5 cut.
Pandora drives live Boundary. Remove B to A crossings, zero B's pulse
weights and leave fast weights intact. Contact means at least one
A input link. The other B sites can receive signals indirectly.
No external observer drives the board.

Reuse the [phase schedules](1222-chorus-phase.md). Displace the first
eight pulse times by −4 vs +4, or only the eighth. Within each pair
match signs, fast stream and noise. Fork from tick 136 for each ending.
At each site extract the 16-tick Fourier coefficient of absolute
activity. Fit the mean early minus late complex vector on 32 pairs
(draw 15), averaging four driven cycles starting at tick 57. On
64 new pairs (draw 16) rank by the real inner product with that
fixed vector, ties half. Index zero of each score array is the driven
average. Then four single windows per ending in table order. The
single-shift driven window precedes the displacement. Aligned windows
and the period are supplied to offline measurement. This is an
isolated assay, not autonomous pulse detection. Independent review pending.
