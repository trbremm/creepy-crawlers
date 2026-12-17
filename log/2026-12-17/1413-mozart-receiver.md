## 2026-12-17 14:13 — A fourth region listens (#608)

Prediction from 43eacf95. Lookup L237 suggests probing the interior,
L98 giving interactions time. Reuse the three-contact sensation and
Mendel Chorus fixed-gain neighbour equation. No supplied product,
phase, period or timing measure in the receiver. School a single
leaky output from the nonlinear volume with ridge, freeze it, and
read its sign per tick. No Mozart interpretation during operation.

Give each trio a 32-tick silent gap after sensory disconnection.
Then let one scalar per midpoint travel one way through three unit
delays into an initially resting fourth region. Score disconnected
ticks 65–128. Train on even steps and starts 0,1. Hold out odd steps
and starts 2,3. Expect at least 75% mean all-tick sign accuracy in
four of six fresh clouds 171–176. Require loss to 45–55% on average
when cutting any path or shuffling a region. Compare a linear relay
fit and reverse the last contact by eight ticks. Check restart and
a longer equal transport delay. The sweep itself supplies a balanced
relation. This is recognition by an isolated trained receiver, not
evidence of spontaneous encoding or an acting creature.

After 171–173 exceeded 98% through exact relays, before trying
tissue transport, reuse the open Chain geometry with three independent
three-slice CloudStrips of wave_invert_field_s2. Expect distortion.
Keep all frozen weights. Require the same 75% on 4/6 for this stronger
claim. Test each cut at the strip inlet, plus the same frozen receiver
on the other six combinations of unseen starts across the three rings.

After 94.75% through strips, test a timing intervention on that
same set. Insert eight ticks then sixteen ticks of delay after C's
strip only. Predict below 25% then above 75% against original labels
over ticks 81–128. Compare with unchanged paths at identical ticks.

### A fourth region can read the transmitted relation

| Route | Mean tick accuracy |
|---|---:|
| Three equal unit delays | 96.26% |
| Eleven equal delays, aligned for transit | 96.18% |
| Three live open strips | 94.75% |
| Strips, other six start combinations | 94.84% |
| Cut A, B or C at either route's inlet | 50% each |
| Shuffle A, B or C on direct route | 50.01%, 49.67%, 50.66% |
| Linear terminal on delayed inputs | 50% |

All six frozen terminals cleared 75% through strips (80.83–100%).
For pairs differing only by eight ticks at the third sensor, both
answers were correct on 90.40% of paired ticks. Changing only path
C after the strip gave **94.39% → 5.62% → 94.38%** for 0, 8, 16
extra ticks over the same ticks 81–128. All six reversed and recovered.
This is evidence that the relative timing distinguishes the two
histories. It does not show that an intact object moves along one
path. The three signals move separately and meet in the receiver.

### What supplied the answer

Use the [balanced sweep](1406-mozart-chord.md). A live ring writes
to three independent rings for 512 ticks. Disconnect the writer and
let them run alone for 32 ticks. Each midpoint sends only the x
component of its arrow. A valve is a supplied unidirectional join.
The second route uses three separately sampled open strips with one
input field and three learned wave_invert_field_s2 slices each,
then one tick to reach the receiver. No feedback or shared state.
Fan out identical current histories only where the upstream state
is mathematically independent of downstream interventions.

The [receiver](../../volumes/chord_receiver.py) batches the fixed
Chorus neighbour equation, 192 sites at gain .85, fixed random
input projections and zero added noise. One terminal leaks .08
toward its learned weighted sum each tick. The [school](../../pandora/chord_receiver.py)
uses ridge on identically filtered site activity, separately per
cloud. Only these terminal weights and bias learn from class signs.
The frozen terminal runs inside the receiver and its sign is scored
every tick of the window, ties half. No Fourier transform, phase rule,
timing input, label, hive or Mozart import in the running path.
The experimenter sets trial resets and valve opening. This is a
supervised isolated receiver, not autonomous event finding, a learned
sender code or a behaviour claim.

Per seed use all 256 even-step patterns twice for schooling and
256 different odd-step patterns twice for testing. Starts 010 and
101 become 232 and 323. Every proper subset remains balanced.
Other starts use the remaining six combinations of 2 and 3.
Score 64 ticks per trial, averaging seeds equally. Ticks and repeated
local histories are dependent. Geometry seeds s=171–176 for sender
and Chorus, s+1000 through s+6000 by thousands for rings and strips.
Single checkpoint and density 1. No cross-cloud weight transfer.
The exact route restored receiver and transit states at tick 80
and reproduced the remaining terminal outputs exactly.

### Rerun

    python -m pandora.chord_receiver --out fourth
    python -m pandora.chord_transport fourth
    python -m unittest pandora.test_chord_receiver pandora.test_mozart_chord pandora.test_mozart

[Transport](../../pandora/chord_transport.py), [checkpoints and rows](../../mozart/receiver).
CPU Torch 2.6.0 and NumPy 2.5.4. The transport command can also
run directly on a copy of the saved folder. Independent review pending.
