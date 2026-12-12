## 2026-12-12 15:33 — The BOLT tap goal and the surface it follows


[Prediction](1529-prediction-for-following-taps-through-a-surface.md) · [Recorder](1529-prediction-for-bolt-surface-listening-without.md) · [Play](https://trbremm.github.io/creepy-crawlers/bolt/taps.html) · [Record a real trial](../../sphero/README.md#hear-taps-through-a-surface)

The owner observed phone vibrations through a table and a couch. We have no measured BOLT tap recordings yet. The recorder worker checked a motor-free stream, the bench worker connected local phone input, and the supervisor tested the combined goal and synthetic movement. Base 057dee8c. Run node sphero/check-taps.cjs and python -B -m unittest sphero.check_hardware.

## Fixed synthetic packets

Subtract the median stationary vector from the first second, take residual magnitude, threshold against quiet noise, merge ringing, wait for a quiet tail and compare peak times. A quick pair requests follow, a spaced pair requests stop. This is a handwritten grammar. A future school should receive timestamped impulses, discriminate the patterns on fresh surfaces and outperform unpaired exposure before claiming learned meaning.

Each fixture used 100 sample offsets, varying the active axis, with 25 ms rectangular pulses over a small sinusoidal background. At 10 Hz only 5 quick pairs and 25 spaced pairs were recognized. At 25 Hz each scored 62. At 50 and 100 Hz both scored 100. No commands on quiet or single-pulse controls. Pulse width, regular sampling and stationary pose are assumptions. This gives no measured range or false-alarm rate for a table or couch. Chrome with injected motion triggered follow then stop, saved a trace and reloaded both events.

## Closed rolling twin

A first synthetic pair sets the goal. The twin makes four cardinal excursions around its best stop and halves the step after an unsuccessful round. The servo uses exact own pose. It initially overshot the second waypoint, so we added speed feedback. At each stop a fresh synthetic trace gives one pulse with identical force at the source. Only the field generator and scorer see the source position. The drawn path joins stops and omits the intervening physics ticks.

On the smooth inverse-distance field the last stop was within 15 cm on 16/16 initial and 24/24 offset bearings. Fresh cases averaged 31 listening stops. Both the flat field and the uneven field with spatially varying gain scored 0/24 fresh. Flat trajectories were identical across sources. The field is a thought experiment, not a model fitted to upholstery or wood. A local maximum can mislead this search even with exact poses. The browser allows a real rhythm to start or pause the animation. All spatial evidence remains simulated.
