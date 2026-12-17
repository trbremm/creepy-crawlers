## 2026-12-17 12:38 — Mozart listens to two living rings (#608)

Before running from 0a5acecf. L142 and L193 suggest changing loop
length and measuring actual period. Reuse library/clock_ring_probe.py's
CloudStrip, wave_invert_field_s2 and compose.Ring's single startup kick.
The fly scalar clock does not supply a tissue wave. Unlike the prior
Chorus assay, these are learned shelf strips, with a designed one-way
field join. No timing target enters the live rings.

Predict stronger phase capture for a 7-slice receiver than 5 or 9
when the sender has 7 learned slices, each plus a field slice.
Compare four sender starts against a fixed receiver and a closed
valve twin. A shared frequency alone could keep unrelated clocks in
step. Require sender-relative phase concentration above .8 across
starts and time blocks, exceeding closed by .3 in at least 2/3 clouds.
Check again after disconnection. For memory test whether receiver
phase still identifies the sender start relative to its own state
at closure, even if the free frequencies drift. Report failures.
Small integer period relations are descriptive leads only.

### A signal can enter a loop without taking over its rhythm

[Use Mozart](../../mozart/README.md) with the [ring assay](../../pandora/mozart.py).
The prediction of uniquely stronger matched alignment while connected
failed. Even detuned rings can have a coherent weak component at the
sender rate. In seed 131 at length five, the join scored .997 while
the receiver interior scored .741 and retained a dominant period of
12.23 ticks against a sender at 16.13. After seeing this at the join,
I added a midpoint probe and a descriptive 3% dominant-rate check
before the fresh run. The same tests at the join remain in the JSON.

| Learned slices | Open above .8 and .3 over cut | Sender rate dominant during coupling on all starts | After above .8 and .3 over cut | Late label above .8 |
|---|---:|---:|---:|---:|
| 5 | 5/6 | 0/6 | 0/6 | 0/6 |
| 7 | 6/6 | 6/6 | 2/6 | 4/6 |
| 9 | 6/6 | 5/6 | 0/6 | 0/6 |

For seven slices, after scores were .935, .711, .918 then .157,
.783, .776 on fresh clouds. The first set met the two-of-three rule.
The fresh set failed. Late labels of .985, .472, .999 then .564,
.988, .986 suggest relative phase can outlast strict alignment. This
last threshold is exploratory. Four starts share one receiver cloud.
Seed 141 had a free dominant period of 5.33 despite seven slices.
Some nine-slice rings showed a fast mode near two ticks. Keep all.

The [example](../../mozart/example/three.csv) contains a 4/3 rate
relation with .990 concentration even across a closed join. A tidy
ratio is not evidence that a message passed. Next perturb only one
sender start and ask a downstream part to recover it on unseen clouds.

### Rerun

    python -m mozart rings --out first --traces
    python -m mozart rings --out fresh --seeds 141 142 143
    python -m mozart listen mozart/example/three.csv
    python -m unittest pandora.test_mozart pandora.test_chorus_local pandora.test_chorus_phase pandora.test_chorus_echo pandora.test_chorus_irregular pandora.test_chorus_rhythm pandora.test_chorus_return

[First](../../mozart/example/results.json) and [fresh](../../mozart/fresh/results.json)
rows. CPU Torch 2.6.0, NumPy 2.5.4. Twenty tests passed including
a sparse-pulse case that initially picked a tied higher harmonic.
Reran both sets after correcting the peak tie rule.

One frozen shelf checkpoint, six geometry draws 131–133 and 141–143,
receiver seed plus 1000, density 1, jitter .05. Capture live sender
states four ticks apart after 513 steps. Duplicate one warmed receiver.
Add .25 times the sender's previous final arrow to the receiver's
own returning arrow for the middle 512 ticks of 1536 only. A parallel
twin gets no such input. Offline observers never drive either loop.
The late comparison uses sender phase just before closure as its
reference. Absolute clock phase and external intervention times are
available to measurement. No genome change, learned valve, live body,
density qualification or independent verification.
