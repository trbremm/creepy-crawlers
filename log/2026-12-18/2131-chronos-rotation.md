# Does Chronos read rotation?

At c1fb88968, lookup for gyroscope found no shelf match. Reuse the
gland replay and L01 matched input control. The hardware host asks
for attitude but omits gyroscope. The integrator reads pitch and roll.
Predict that replacing yaw or supplying rate samples leaves outputs
identical. Removing the two tilt channels should change them.

Run python -B -m pandora.chronos_gland --rotation from the checkout.
On 160 synthetic samples yaw changed 159 times. Flattening yaw or
injecting changing three-axis angular rates changed zero outputs.
Flattening pitch and roll changed 159 outputs, 124 action labels and
36 motor requests. Only heading zero was requested during movement.
Passing local JSONL paths repeats this comparison offline. Both
physical excerpts had the same qualitative pattern and no raw rates.

The perturbations isolate ports. They need not be physically consistent.
No inference about whether onboard stabilization used a gyro or caused
a stop follows. The body-frame integrator combines past and present
increments without transporting the past estimate through a turn.
Test a known quarter turn with no translation against the same turn
with translation, compare signed motion in a common frame and score
against independent tracking. Separate commanded turns from passive
rotations before claiming attribution. No controller or server change.
