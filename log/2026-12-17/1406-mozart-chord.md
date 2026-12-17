## 2026-12-17 14:06 — Does a sensation survive only in the chord? (#608)

Before running from 6f731eed. Intervenability. Lookup L104 recommends
a timing change preserving the task. Reuse Mozart's shelf rings and
L237's interior measurement. Two tests, same physical histories.

A contact sweeps across three sensors. Are its two successive delays
equal modulo 16 or does the third contact fall half a cycle away?
Vary starting delay and spacing over every residue. Each one and
each pair then sees exactly the same histories in either class. The
relation is explicitly in the stimulus. Test whether it survives in
the three independent regions. For comparison send one identical
early or late cue to all three. No sharing rule in that arm.

Expect phase A − 2B + C to retain the sweep distinction in some
clouds, and singles to read the common cue. Test 151–156 without
selecting clouds. Calibrate per cloud on different initial states.
Require at least 75% held-out accuracy on 4/6 clouds in the last
128 of 512 disconnected ticks, no single or pair above 55%, and
shuffling any region or cutting input at chance (45–55% averaged).
Report all failures. The offline observer knows the proposed phase
relation. It has no connection to the live tissue.

After 151–156, only two cleared the final threshold but all six
were perfect in the first disconnected window. Before 161–166,
freeze a second observer on the last connected block. Expect at
least four fresh trios to reach 75% in the first disconnected window
with it. Also measure only the second half of that first window
to exclude the immediate tail. Preserve every late failure.

### A short memory in the relationship

A reader frozen before disconnection identified the sweep perfectly
in 6/6 first trios and 5/6 fresh trios over the first 128 disconnected
ticks. Fresh trio 162 scored chance. Every single and pair was exactly
at chance in every window, by construction. The frozen reader on
fresh trios averaged 50.08%, 50.17% and 49.52% when A, B or C histories
were independently shuffled. Cutting the write gave 50%.

| Mean correct | First six | Fresh six |
|---|---:|---:|
| Frozen, ticks 1–128 | 100% | 91.67% |
| Frozen, ticks 65–128 only | 99.87% | 75.00% |
| Frozen, ticks 129–256 | 69.63% | 74.98% |
| Frozen, ticks 385–512 | 36.90% | 49.27% |
| Calibrated for ticks 385–512 | 63.58% | 83.33% |

The original late criterion **failed** on the first set (2/6 above
threshold). The fresh set cleared it with delay-specific calibration
(4/6). The shorter frozen prediction passed. The shorter window check
includes a full reversal on 166. In the last window 151, 161 and 164
scored 0% frozen and 100% with separate calibration on other starts.
For these cases a downstream reader could still extract the answer.
A missing distinction and a reversed one need different repairs.
Test a phase reference that tracks drift without a supplied delay next.

In the common cue comparison the three single readers averaged
91.67%, 87.50%, 91.67% respectively on fresh trios in the first
disconnected window. No evidence that this architecture spontaneously
hides a common cue from its individual regions.

### What supplied the chord

One live sender with a finite startup kick provides 512 ticks of
activity through three delayed copies at gain .25. Use all 16 starting
delays a and 16 steps d. The three delays are a, a+d, a+2d modulo 16.
For the other class add eight ticks to the third. The common control
uses all zeros versus all eights. This tests a patterned sensation,
not a single scalar distributed by a learned encoder. Each region
can remember its own contact. The two classes have identical multisets
of inputs for each individual and pair, so even an arbitrary decoder
of those local histories cannot beat chance on the balanced set.
Independent regions have no crosslinks. Match local starting states
across classes. Recombine completed responses only after simulation.
This is exact for isolated receivers. It would be invalid with feedback
between regions. No labels or classifier enter the live loops.

Use the same frozen wave_invert_field_s2 geometry recipe as the
[ring experiment](1238-mozart.md), seven learned slices plus one field,
density 1. Sender seed s, receivers s+1000, s+2000, s+3000.
Fit on the Cartesian product of warmed starts 0 and 1 and score on
2 and 3. That is 512 patterns times eight combinations per split per
trio, reusing local histories. These are not 4096 independent draws.
The common arm has 16 cases per split. No ongoing sensory drive after
closure. At the midpoint estimate a unit phase vector per region
at 1/16 cycles per tick, with weak projections zeroed. Multiply A
and C by the square of conjugate B. Common phase cancels. Assign the
nearest of two fitted complex means, ties half. Compare single phases,
pair differences and joint feature sets. The supplied offline observer
knows this relationship and window boundaries. No evidence yet of a
live decoder, a learned code, generality across density or body behaviour.

### Reproduce

    python -m mozart chord --out first
    python -m mozart chord --out fresh --seeds 161 162 163 164 165 166
    python -m unittest pandora.test_mozart_chord pandora.test_mozart

[Runner](../../pandora/mozart_chord.py), [initial](../../mozart/example/chord.json)
and [fresh](../../mozart/fresh/chord.json) scores. CPU Torch 2.6.0,
NumPy 2.5.4. Repeated the initial set after adding the frozen control.
Each array holds four successive 128-tick connected blocks, four
disconnected blocks, then ticks 65–128 disconnected alone. ABC fits
per block. Frozen uses only the last connected calibration. Independent
verification pending.
