# A gland on the acceleration integrator

Prediction from 9ee4271a6. L01 and L32 require the same inputs and a
separate check on speed. The Dec 12 directional progress test warns
about frame alignment. L231 and Kraken's gland test suggest checking a
mean field and exposure. Use Aster's two caps with the phase gate held
steady. Predict a signed reversal should change the next question with
speed history held fixed. A matching constant gain would weaken the
case for gland timing.

Mendel grows eight sites with opposed planar projections and twelve
nearest-neighbor bonds. Raw accelerometer and tilt give an approximate
body-frame projection. Each site adds signed acceleration times elapsed
time, leaks with a 0.85 s time constant and exchanges with neighbors.
The prior gland field sets write gain. Bonds then supply differential
impulse and stored motion to the two caps, whose persistence updates
come from Aster. Missing samples beyond 0.4 s clear the motion estimate.
The supplied backward projection raises the cost of reusing a result
at the existing Voice competition. Speed still controls settling.
This is a hand-specified coupling. There is no learned collision label,
world-frame navigation or double integration to position.

Run python -B -m pandora.chronos_gland from the root. At 10 Hz the
0.35 g launch and 0.85 g opposing sample prompted a second question
on frame 13. Coast, equal braking, lateral motion and an unplugged
readout did not within 45 frames. Tilt, duration, mirror, gap and
checkpoint assertions passed. At 0.01 g resolution the second question
first appeared at 0.41 g opposing with gland and 0.42 g disconnected.
Mean field, frozen adaptation and equal mean gain also gave 0.41 g.
Repeated conditioning shifted one case in 101 even with the gland off.
On the initial two fixed recorded excerpts, matching average gain
reproduced every action. Replay cannot show where the next roll goes.
No evidence yet that adaptive timing improves behavior.

Run python -B -m unittest pandora.test_value sphero.check_hardware
pandora.test_chronos_pair in the BOLT environment. Both simulated
workers ran with and without the gland. The optional server launcher
is documented in sphero/CHRONOS.md. Existing sessions stay unchanged.
Next vary the onset of a disturbance in closed-loop simulation against
a matched gain and evaluate displacement outside the reader.
